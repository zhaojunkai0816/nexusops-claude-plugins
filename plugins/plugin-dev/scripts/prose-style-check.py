#!/usr/bin/env python3
"""SKILL.md 排版机检（md prose style check）。

判据出处（规范真相源，本脚本只做机械复验）：
  .claude/rules/known-bad-patterns.md 二十「md 排版四律」+ 二十七「AI 读物禁视觉符号」
  skill-design 四（完整判据与官方语料基线）

四律口径：
  1. 正文句中破折号焊接 = 0（ERROR）——拆句/拆 bullet/换冒号句号；标题分隔符、代码块内容除外
  2. 粗体 ≤10 处/百正文行（ERROR）——过饱和即无强调（官方基线：superpowers 9、cip-design 1）
  3. 列表项 ≤120 字（ERROR）——超长拆子项；一行一事（技术句带路径与命令，长度基线高于散文）
  4. 表格单格只装短语（WARN）——单格 >40 字视为塞句子
作用域：本脚本只对新写/大改 SKILL.md 从严；全仓 living 文档由 repo-lint / docs check 以更宽口径
检查（段落 ≥150 字且 ≥3 分号才提示列表化）。两套阈值是分工，不是同一阈值的两个数字。
符号纪律（反模式二十七）：
  5. 正文禁 emoji 与 ✅❌⚠✓✗ 等视觉符号（ERROR）——指令/判定/状态语义一律文字词；
     豁免：代码块内、「」引号内（产出外观指定，如报告模板「⚠ …」）、行内代码字面量
段落枚举与序号纪律（反模式二十「列举 ≥2 项用列表」+ 一行一事）：
  6a. 正文段落含 ≥2 个全角分号（ERROR）——分号串枚举是挤在一段里的列表，改列表形式；
      表格行、代码块、标题不查
  6b. 列表项含全角分号（ERROR，行内代码与「」引号内不计）——一条列表项一件事，
      分号串第二条规则就拆成下一条
  7. 标题序号 〇 / 0（ERROR）——序号从一始；前置内容写「前置：」，不造第 0 节
伪列表对向检测（判据出处 pitfalls 二十「拆完仍是同一决策点就合并」，不单向拆）：
  9. 无序列表疑似装连贯句（WARN，启发式）——同一连续列表段 ≥2 项命中：项尾接续
     标点（，、）收尾或项首顺序连接词（然后 / 其次 / 第 N 步…）开头，疑似连贯句被
     拆成碎条，并回段落或改有序列表。有序列表豁免；单项命中多为巧合不报；
     词表不可穷举故只提醒不拦（反模式九）；判据见 skill-design 四。
checklist 纪律（反模式二十五：收尾闸门挑最易跳环节，不全文复述）：
  10. Checklist 项含节引用「第 X 节 / 条」（ERROR）——勾选项必须自包含，读者不回翻正文
  8. SKILL.md 与 references/*.md 正文含「为什么」或「原因：」（ERROR）——机制解释删掉，
      why 归 git 历史与仓库 ADR，不进插件正文；「写明原因 / 说明原因」类指令不拦
另输出参考信息：正文行数、代码块数（③「命令进代码块」是语义判据，只报计数不做违规）。

用法：python3 plugins/plugin-dev/scripts/prose-style-check.py [SKILL.md ...]
  不传参数：在本仓扫描全部自研插件的 skills/**/SKILL.md（收录插件整目录不检）。
  传文件参数：只查指定文件（消费项目可对任意 SKILL.md 用）。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。存量 skill 按反模式十九口径
「新写/大改顺手收」，不要求一次清零。
"""

import glob
import os
import re
import sys
from typing import List, Optional, Set, Tuple

DASH = "——"
BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*")
LI_RE = re.compile(r"\s*[-*]\s")
TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
# 视觉符号：emoji 平面 + 杂项符号/丁巴特（含 ✅❌⚠✓✗★⚡，不含箭头 2190-21FF）+ 键帽组合符
SYMBOL_RE = re.compile(r"[\U0001F000-\U0001FAFF☀-➿⬀-⯿⃣️]")
QUOTE_SPAN_RE = re.compile(r"「[^」]*」|`[^`\n]*`")


def find_plugins_dir() -> Optional[str]:
    """从脚本位置向上找本仓根（含 plugins/ 子目录）；随插件分发到消费项目时返回 None。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "plugins")):
            return os.path.join(d, "plugins")
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent
    return None


# 四律阈值（与 skill-design 四·排版四律同值；同步面：command-check 常量、skill-design 四、
# known-bad-patterns 二十、plugin-dev README 机检表）
BOLD_PER_100 = 10
LI_MAX_CHARS = 120
CELL_MAX_CHARS = 40
# 伪列表信号（启发式 → WARN）：项尾接续标点疑似句子被斩断（「；」多为独立条目的
# 分隔标点，不查）；项首顺序连接词疑似顺序语义。同一连续列表段 ≥2 项命中才报。
SOUP_TAIL_CHARS = "，、"
SOUP_HEAD_RE = re.compile(
    r"^(然后|接着|随后|继而|而后|此后|首先|其次|最后|否则|并且|而且|写完后|完成后|跑完后|第[一二三四五六七八九十0-9]+步|[且则才])"
)


def parse_sections(text: str) -> dict:
    """把 md 文本拆成正文/标题/代码块行，返回四律统计所需指标。

    只统计实际占上下文的行：代码块内行排除，空行排除；标题行单独存放
    （破折号豁免，但粗体计数包含标题）。
    """
    body = []
    titles = []
    in_fence = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not s:
            continue
        if s.startswith("#"):
            titles.append(line)
        else:
            body.append(line)
    code_blocks = text.count("\n```") + (1 if text.startswith("```") else 0)
    code_blocks = code_blocks // 2
    bold = len(BOLD_RE.findall("\n".join(body + titles)))
    return {
        "body_lines": body,
        "body_count": len(body),
        "dash": sum(line.count(DASH) for line in body),
        "bold": bold,
        "code_blocks": code_blocks,
    }


def semicolon_enum_errors(text: str) -> List[str]:
    """第 6 检：正文段落含 ≥2 个全角分号 = 分号串内联枚举，改列表（反模式二十）。

    段落块 = 连续的正文散文行（空行、标题、列表项、表格行、代码块行断块）；
    列表项的分号不查（一行一事归第 3 检的 120 字上限管）。
    """
    errors: List[str] = []
    block: List[str] = []
    in_fence = False

    def flush() -> None:
        if not block:
            return
        joined = "".join(block)
        count = joined.count("；")
        if count >= 2:
            errors.append(f"段落分号枚举 {count} 处（≥2 即内联枚举，改列表）：{joined[:48]}…")
        block.clear()

    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            flush()
            in_fence = not in_fence
            continue
        if in_fence or not s:
            flush()
            continue
        if s.startswith("#") or LI_RE.match(line) or s.startswith("|"):
            flush()
            continue
        block.append(s)
    flush()
    return errors


def zero_numbering_errors(text: str) -> List[str]:
    """第 7 检：标题用 〇 / 0 当序号（第 0 节）——序号从一始，前置内容写「前置：」。"""
    errors: List[str] = []
    for line in text.split("\n"):
        s = line.strip()
        if re.match(r"^#{1,6}\s+(〇|0)[、.）:：]", s):
            errors.append(f"标题序号 〇/0（前置写「前置:」，序号从一始）：{s[:40]}")
    return errors


WHY_WORD_RE = re.compile(r"为什么|(?<!说明)(?<!写明)(?<!注明)原因：")


def explanation_errors(text: str) -> List[str]:
    """第 8 检：SKILL 与 references 正文含「为什么 / 原因：」= 机制解释，删掉（why 归 git/ADR）。"""
    errors: List[str] = []
    in_fence = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not s:
            continue
        if WHY_WORD_RE.search(line):
            errors.append(f"机制解释删掉（why 归 git/ADR，skill 只留规则与踩坑标签）：{s[:44]}")
    return errors


def plugin_root_of(skill_path: str) -> Optional[str]:
    """SKILL.md 路径 → 插件根（向上找 skills/ 的父目录）。"""
    d = os.path.dirname(os.path.abspath(skill_path))
    for _ in range(4):
        if os.path.basename(d) == "skills":
            plugin = os.path.dirname(d)
            return plugin
        d = os.path.dirname(d)
    return None


def list_item_semicolon_errors(text: str) -> List[str]:
    """第 6b 检：列表项含全角分号 = 一条串两件事，拆成多条（行内代码与「」引号内不计）。"""
    errors: List[str] = []
    in_fence = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not LI_RE.match(line):
            continue
        bare = QUOTE_SPAN_RE.sub("", line)
        if "；" in bare:
            errors.append(f"列表项分号串联（一行一事，拆成多条）：{s[:48]}")
    return errors


def pseudo_list_warnings(text: str) -> List[str]:
    """第 9 检（WARN）：伪列表对向检测——连贯句疑似被拆成列表碎条（启发式不拦）。

    判定需语义理解、信号词表不可穷举，强拦必误报，故只提醒（反模式九）。
    只查无序列表（有序列表的顺序词冗余但语义自洽）；项尾口径 = 条目可读文本
    末字符（「」引号内与行内代码不计）。同一连续列表段 ≥2 项命中才报：
    单项命中多为巧合（如字段名「最后更新时间」）。
    """
    warnings: List[str] = []
    run_hits: List[str] = []
    in_fence = False

    def flush() -> None:
        if len(run_hits) >= 2:
            warnings.append(f"疑似伪列表 {len(run_hits)} 项（首处 {run_hits[0]}；连贯句并回段落或改有序列表）")
        run_hits.clear()

    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            flush()
            in_fence = not in_fence
            continue
        if in_fence or not LI_RE.match(line):
            flush()
            continue
        body = QUOTE_SPAN_RE.sub("", line)
        body = body.replace("**", "")
        body = re.sub(r"^\s*[-*]\s+", "", body).strip()
        if not body:
            continue
        if body[-1] in SOUP_TAIL_CHARS:
            run_hits.append("项尾接续标点")
        elif SOUP_HEAD_RE.match(body):
            run_hits.append("项首顺序连接词")
    flush()
    return warnings


def checklist_ref_errors(text: str) -> List[str]:
    """第 10 检：Checklist 项含「第 X 节 / 条」引用——勾选项必须自包含。"""
    errors: List[str] = []
    in_fence = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not s.startswith("- [ ]"):
            continue
        if re.search(r"第[一二三四五六七八九十0-9]+[节条章]", s):
            errors.append(f"Checklist 项禁节引用（自包含断言）：{s[:44]}")
    return errors


def check_file(path: str) -> Tuple[List[str], List[str]]:
    """检查单个 md 文件，返回 (errors, warnings)——ERROR 决定退出码，WARN 只报。"""
    rel = os.path.relpath(path) if os.path.exists(path) else path
    with open(path, encoding="utf-8", errors="ignore") as f:
        text = f.read()
    m = parse_sections(text)
    errors = []
    warnings = []

    if m["dash"]:
        errors.append(f"破折号焊接 {m['dash']} 处（标题分隔符除外，正文应为 0）")
    errors.extend(semicolon_enum_errors(text))
    errors.extend(list_item_semicolon_errors(text))
    errors.extend(zero_numbering_errors(text))
    errors.extend(explanation_errors(text))
    errors.extend(checklist_ref_errors(text))
    warnings.extend(pseudo_list_warnings(text))
    n = m["body_count"]
    if n and m["bold"] / (n / 100) > BOLD_PER_100:
        errors.append(f"粗体 {m['bold']} 处 / {n} 正文行（>{BOLD_PER_100}/百行，过饱和）")
    for i, line in enumerate(m["body_lines"], 1):
        if LI_RE.match(line) and len(line) > LI_MAX_CHARS:
            errors.append(f"列表项 {len(line)} 字（>{LI_MAX_CHARS}）：{line[:60]}…")
        if line.strip().startswith("|") and not TABLE_SEP_RE.match(line):
            for cell in line.strip().strip("|").split("|"):
                if len(cell.strip()) > CELL_MAX_CHARS:
                    warnings.append(f"表格单格 {len(cell.strip())} 字：{cell.strip()[:30]}…")
                    break
        bare = QUOTE_SPAN_RE.sub("", line)
        sym = SYMBOL_RE.search(bare)
        if sym:
            errors.append(f"视觉符号「{sym.group(0)}」（第 {i} 行，反模式二十七）：{line.strip()[:44]}")
    info = f"正文 {n} 行 · 代码块 {m['code_blocks']} · 粗体 {m['bold']}"
    if errors or warnings:
        print(f"{'❌' if errors else '⚠️'} {rel}（{info}）")
        for e in errors:
            print(f"    ERROR {e}")
        for w in warnings:
            print(f"    WARN  {w}")
    else:
        print(f"✅ {rel}（{info}）")
    return errors, warnings


def resolve_targets(args: List[str], plugins_dir: Optional[str]) -> List[str]:
    """把命令行参数解析为 SKILL.md 列表；无参数时回全量。

    参数可以是 SKILL.md 文件或目录（递归收集其下 SKILL.md）。
    """
    if args:
        files = []
        for a in args:
            p = os.path.abspath(a)
            if os.path.isfile(p) and p.endswith("SKILL.md"):
                files.append(p)
            elif os.path.isdir(p):
                found = glob.glob(os.path.join(p, "skills", "**", "SKILL.md"), recursive=True)
                if not found:
                    found = glob.glob(os.path.join(p, "**", "SKILL.md"), recursive=True)
                files.extend(sorted(found))
            else:
                print(f"跳过（非 SKILL.md/目录）：{a}")
        return list(dict.fromkeys(files))
    if not plugins_dir:
        return []
    targets = []
    for d in sorted(os.listdir(plugins_dir)):
        if os.path.isfile(os.path.join(plugins_dir, d, "upstream.json")):
            continue
        targets.extend(sorted(glob.glob(os.path.join(plugins_dir, d, "skills", "**", "SKILL.md"), recursive=True)))
    return targets


def main() -> int:
    """跑四律 + 符号纪律检查；返回 0（无 ERROR）/ 1（有 ERROR）。"""
    plugins_dir = find_plugins_dir()
    targets = resolve_targets(sys.argv[1:], plugins_dir)
    if not targets:
        print("未找到待检 SKILL.md（本仓外使用请传文件参数）")
        return 1
    total_err = 0
    total_warn = 0
    flagged_files = 0
    seen_plugins: Set[str] = set()
    for t in targets:
        errs, warns = check_file(t)
        if errs or warns:
            flagged_files += 1
        total_err += len(errs)
        total_warn += len(warns)
        plugin = plugin_root_of(t)
        if not plugin or plugin in seen_plugins:
            continue
        seen_plugins.add(plugin)
        for ref in sorted(glob.glob(os.path.join(plugin, "skills", "*", "references", "*.md"))):
            with open(ref, encoding="utf-8", errors="ignore") as f:
                ref_errs = explanation_errors(f.read())
            if ref_errs:
                flagged_files += 1
            for e in ref_errs:
                total_err += 1
                print(f"❌ {os.path.relpath(ref)}")
                print(f"    ERROR {e}")
    if total_err:
        summary = f"{flagged_files} 个文件命中，{total_err} 处 ERROR / {total_warn} 处 WARN"
        print(f"\n❌ {summary}（判据见 known-bad-patterns 二十/二十七）")
        return 1
    print(f"\n✅ 排版达标（{len(targets)} 个 SKILL.md / {len(seen_plugins)} 个插件，{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
