#!/usr/bin/env python3
"""SKILL.md 排版机检（md prose style check）。

判据出处（规范真相源，本脚本只做机械复验）：
  .claude/rules/known-bad-patterns.md 九 / 二十 / 二十七
  writing-style:operational-writing（结构与层级、加粗与符号、链接与引用）

机检边界（ADR-20261206-style-check-boundary：语感标准不机检硬拦）：
  本脚本只拦事实：标题序号、Checklist 自包含这类结构判定。粗体、emoji、
  破折号、表格单格、标题字数、正文块长都是语感判断，只报计数，不判违规，
  由 writing-style:operational-writing 与组件评审承载。官方语料是文风基线。

保留条款：
  1. 标题序号 〇 / 0（ERROR）——序号从一始；前置内容写「前置：」，不造第 0 节
  2. Checklist 项含节引用「第 X 节 / 条」（ERROR）——勾选项必须自包含，读者不回翻正文
  3. 无序列表疑似装连贯句（WARN，启发式）——同一连续列表段 ≥2 项命中：项尾接续
     标点（，、）收尾或项首顺序连接词（然后 / 其次 / 第 N 步…）开头，疑似连贯句被
     拆成碎条，并回段落或改有序列表。有序列表豁免；单项命中多为巧合不报；
     词表不可穷举故只提醒不拦（反模式九）
另输出参考信息：正文行数、代码块数；计数只供定位，不做违规判定。

范围口径：references 的排版检查只覆盖目标所在的范围。目标是插件里的 skill 时查该插件全部
  skill 的 references；目标是项目级 skill（skills/ 的父目录不是插件根）时只查它自己的 references，
  同项目其他 skill 的问题不带入。

用法：python3 plugins/component-authoring/scripts/prose-style-check.py [SKILL.md 或 references/*.md ...]
  不传参数：在本仓扫描全部自研插件的 skills/**/SKILL.md（收录插件整目录不检）。
  传文件参数：只查指定文件；显式传入 references 下的 md 时同样查排版。日常用总入口 check.py。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。存量 skill 按反模式十九口径
「新写/大改顺手收」，不要求一次清零。
"""

import glob
import os
import re
import sys
from typing import List, Optional, Set, Tuple

LI_RE = re.compile(r"\s*[-*]\s")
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


# 伪列表信号（启发式 → WARN）：项尾接续标点疑似句子被斩断（「；」多为独立条目的
# 分隔标点，不查）；项首顺序连接词疑似顺序语义。同一连续列表段 ≥2 项命中才报。
SOUP_TAIL_CHARS = "，、"
SOUP_HEAD_RE = re.compile(
    r"^(然后|接着|随后|继而|而后|此后|首先|其次|最后|否则|并且|而且|写完后|完成后|跑完后|第[一二三四五六七八九十0-9]+步|[且则才])"
)


def parse_sections(text: str) -> dict:
    """把 md 文本拆成正文行与代码块行，返回计数所需指标。

    只统计实际占上下文的行：代码块内行排除，空行排除，标题行排除。
    """
    body = []
    in_fence = False
    for lineno, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not s or s.startswith("#"):
            continue
        body.append((lineno, line))
    code_blocks = text.count("\n```") + (1 if text.startswith("```") else 0)
    code_blocks = code_blocks // 2
    return {
        "body_lines": body,  # (文件行号, 行文本)，报错要给真实行号
        "body_count": len(body),
        "code_blocks": code_blocks,
    }


def zero_numbering_errors(text: str) -> List[str]:
    """第 1 检：标题用 〇 / 0 当序号（第 0 节）——标题不写序号；0 是更明确的错误。"""
    errors: List[str] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if re.match(r"^#{1,6}\s+(〇|0)[、.）:：]", s):
            errors.append(f"第 {lineno} 行标题序号 〇/0（前置写「前置:」，序号从一始）：{s[:40]}")
    return errors


def ordinal_heading_warnings(text: str) -> List[str]:
    """标题带中文序号（一、二、三）——改用无序号名词短语；有序步骤放列表。"""
    warnings: List[str] = []
    in_fence = False
    for lineno, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        s = line.strip()
        if re.match(r"^#{1,6}\s+[一二三四五六七八九十]+[、.．]", s):
            warnings.append(f"第 {lineno} 行标题带中文序号（改无序号名词短语）：{s[:40]}")
    return warnings


def plugin_root_of(skill_path: str) -> Optional[str]:
    """SKILL.md 路径 → 插件根（向上找 skills/ 的父目录）。"""
    d = os.path.dirname(os.path.abspath(skill_path))
    for _ in range(4):
        if os.path.basename(d) == "skills":
            plugin = os.path.dirname(d)
            return plugin
        d = os.path.dirname(d)
    return None


def is_plugin_root(path: str) -> bool:
    """判断目录是不是插件根：带 .claude-plugin/plugin.json，或直接位于 plugins/、external_plugins/ 下。"""
    if os.path.isfile(os.path.join(path, ".claude-plugin", "plugin.json")):
        return True
    return os.path.basename(os.path.dirname(path)) in ("plugins", "external_plugins")


def reference_scope(skill_path: str) -> Optional[Tuple[str, List[str]]]:
    """给出 references 排版检查的范围，返回 (去重键, 文件列表)；没有目录时返回 None。

    插件里的 skill 查该插件全部 skill 的 references。项目级 skill 向上找到的 skills/ 父目录是
    <项目>/.claude，不是插件根，只查目标 skill 自己的 references，同项目其他 skill 不带入。
    """
    plugin = plugin_root_of(skill_path)
    if plugin and is_plugin_root(plugin):
        return plugin, sorted(
            glob.glob(os.path.join(plugin, "skills", "*", "references", "**", "*.md"), recursive=True)
        )
    skill_dir = os.path.dirname(os.path.abspath(skill_path))
    if not os.path.isdir(skill_dir):
        return None
    return skill_dir, sorted(glob.glob(os.path.join(skill_dir, "references", "**", "*.md"), recursive=True))


def pseudo_list_warnings(text: str) -> List[str]:
    """第 6 检（WARN）：伪列表对向检测——连贯句疑似被拆成列表碎条（启发式不拦）。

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
    """第 7 检：Checklist 项含「第 X 节 / 条」引用——勾选项必须自包含。"""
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

    errors.extend(zero_numbering_errors(text))
    errors.extend(checklist_ref_errors(text))
    warnings.extend(pseudo_list_warnings(text))
    warnings.extend(ordinal_heading_warnings(text))
    n = m["body_count"]
    info = f"正文 {n} 行 · 代码块 {m['code_blocks']}"
    if errors or warnings:
        print(f"{'[FAIL]' if errors else '[WARN]'} {rel}（{info}）")
        for e in errors:
            print(f"    ERROR {e}")
        for w in warnings:
            print(f"    WARN  {w}")
    else:
        print(f"[PASS] {rel}（{info}）")
    return errors, warnings


def resolve_targets(args: List[str], plugins_dir: Optional[str]) -> List[str]:
    """把命令行参数解析为 SKILL.md 列表；无参数时回全量。

    参数可以是 SKILL.md 文件或目录（递归收集其下 SKILL.md）。
    """
    if args:
        files = []
        for a in args:
            p = os.path.abspath(a)
            if os.path.isfile(p) and p.endswith(".md"):
                files.append(p)
            elif os.path.isdir(p):
                found = glob.glob(os.path.join(p, "skills", "**", "SKILL.md"), recursive=True)
                if not found:
                    found = glob.glob(os.path.join(p, "**", "SKILL.md"), recursive=True)
                files.extend(sorted(found))
            else:
                print(f"跳过（非 md 文件/目录）：{a}")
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
    seen_roots: Set[str] = set()
    target_set = {os.path.abspath(t) for t in targets}
    for t in targets:
        errs, warns = check_file(t)
        if errs or warns:
            flagged_files += 1
        total_err += len(errs)
        total_warn += len(warns)
        scope = reference_scope(t)
        if not scope or scope[0] in seen_roots:
            continue
        seen_roots.add(scope[0])
        for ref in scope[1]:
            if os.path.abspath(ref) in target_set:
                continue
            ref_errs, ref_warns = check_file(ref)
            if ref_errs or ref_warns:
                flagged_files += 1
            total_err += len(ref_errs)
            total_warn += len(ref_warns)
    if total_err:
        summary = f"{flagged_files} 个文件命中，{total_err} 处 ERROR / {total_warn} 处 WARN"
        print(f"\n[FAIL] {summary}（判据见 known-bad-patterns 二十/二十七）")
        return 1
    print(f"\n[PASS] 排版达标（{len(targets)} 个文件 / {len(seen_roots)} 个范围，{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
