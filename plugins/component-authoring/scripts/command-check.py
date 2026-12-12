#!/usr/bin/env python3
"""command（手动入口）frontmatter 与正文机检。

判据出处（规范真相源，本脚本只做机械复验）：
  plugins/component-authoring/skills/command-design/references/interaction-and-gates.md
  .claude/rules/plugin-authoring.md command 型节
  .claude/rules/known-bad-patterns.md 反模式八 / 十八 / 二十 / 二十七
  排版四律口径与 plugins/component-authoring/scripts/prose-style-check.py 对齐

frontmatter：
  - 缺 description → ERROR；description 含否定边界词 / 归属路由 → ERROR；步骤字样或箭头串起多步 → WARN
    （箭头流程串是启发式：存量命令普遍这么写，先提醒，清零后升 ERROR）
  - argument-hint 含 --flag 开关语法 → ERROR；缺失 → WARN（可选字段，建议给）
  - allowed-tools 缺失或为空 → WARN
  - 正文要改既有文件（回写 / 补进 / 增量段）但 allowed-tools 未预批 Edit → WARN（官方语义是免确认预批，不是限定可用）
  - 带 `disable-model-invocation: true` → ERROR（实测该键连用户 `/` 菜单一并藏掉，手动命令加了用户就调不了）
  - command 写 name 字段 → ERROR（文件名即命令名，该字段不生效）
  - 未知字段 → WARN（宿主静默忽略）

正文（排版四律 ERROR，结构启发式 WARN）：
  - 文件名非 kebab-case → ERROR；commands/ 子目录文件 → ERROR（会解析成命名空间命令）
  - 正文句中破折号「——」焊接分句（标题分隔符、代码块内容除外）→ ERROR
  - 视觉符号当逻辑指令（emoji 与对错勾叉，代码块与「」内豁免）→ ERROR
  - 讨论语汇（暂缓 / 待定 / 预研等）→ ERROR
  - 二级标题编号重复 → ERROR（小节骨架连续编号）；标题跳级 → WARN
  - 粗体 > 10 处/百正文行 → ERROR；表格单格 > 40 字 → WARN
  - 伪列表对向：同一连续列表段 ≥2 项疑似连贯句碎片（项尾接续标点或项首顺序连接词）
    → WARN，启发式（并回段落或改有序列表；有序列表豁免；判据见 writing-style:operational-writing 的「列表的拆和并」）
  - 墓碑句（已退役 / 已迁移式变更史注记）→ WARN（机器判别是启发式）
  - 编排体量（正文 > 120 行）缺 TodoWrite 进度跟踪或缺「下一步」收尾 → WARN
  - 正文 > 300 行、硬编码绝对路径 → WARN
  - 列表项长度、分号串联等语感判据不机检（拆结构才合规的标准不硬拦，
    ADR-20261206-style-check-boundary；判据归 writing-style:operational-writing 的「列表的拆和并」）
  - 跨入口边界矩阵、全角分号、段落体量等启发式规则归 repo-lint（repo-command-boundary-matrix 等），本脚本不重复实现

跨插件引用（解析逻辑在 xref.py，本仓外使用时跳过）：
  - `插件:skill` 在本仓找不到对应 skill / agent / command → ERROR
  - 同行 `插件:skill` 后跟的 reference 文件在本仓不存在 → ERROR；只在别的插件下有 → WARN
  - 同行文件或 skill 之后出现 §N → WARN（跨文件节号脆引用，反模式二十二）

用法：python3 plugins/component-authoring/scripts/command-check.py [command.md 或目录 ...]
  不传参数：在本仓扫全部自研插件的 commands/*.md（收录插件跳过）。
  传参数：只查指定 command 文件或目录。
  存量口径：不要求一次清零，按「新写 / 大改顺手收」对目标文件跑。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。
"""

import glob
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xref  # noqa: E402

NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
DESC_MAX = 1024
NEGATIVE_WORDS = [
    "不用于",
    "不要用于",
    "禁止用于",
    "不适用于",
    "不要在",
    "不要用来",
    "严禁用于",
]
ROUTE_RES = [re.compile(r"归\s*\S{1,16}管"), re.compile(r"由\s*\S{1,16}负责")]
WORKFLOW_RE = re.compile(r"第[一二三四五六七八九十1-9]步|Step\s*[1-9]", re.IGNORECASE)
# description 里的箭头流程串：两处及以上箭头多半在用步骤串总结工作流（启发式 → WARN）。
ARROW_CHAIN_MIN = 2
ABS_PATH_RE = re.compile(r"(?<![\w.])/(?:Users|home|tmp|var|opt)/|(?<![\w])[A-Za-z]:[\\/]")
KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$")
KNOWN_KEYS = {"description", "argument-hint", "allowed-tools", "model", "disable-model-invocation"}
TOMBSTONE_RE = re.compile(r"已(退役|删除|迁移|并入|下线|废弃)")
DISCUSSION_WORDS = ["暂缓", "待定", "待实测", "预研", "待讨论", "TBD"]
ENTRY_RE = re.compile(r"/[a-z][a-z0-9-]*:[a-z][a-z0-9-]+")
REQUIRED_REF_RE = re.compile(r"(必读|必须读|动刀前读|先读).{0,60}(references/|\.md)")
DASH = "——"
# 视觉符号：U+2600-27BF（对错勾叉与警示符）与 U+1F300-1FAFF emoji 区段。
SYMBOL_RE = re.compile("[☀-➿\U0001f300-\U0001faff]")
LIST_RE = re.compile(r"^([-*]|\d+[.])\s")
HEADING_RE = re.compile(r"^#{1,6}\s")
ORCHESTRATE_LINES = 120
BODY_MAX_LINES = 300
BOLD_PER_100 = 10
TABLE_CELL_MAX = 40
# 伪列表信号（启发式 → WARN）：项尾接续标点疑似句子被斩断（「；」多为独立条目的
# 分隔标点，不查）；项首顺序连接词疑似顺序语义。同一连续列表段 ≥2 项命中才报。
SOUP_TAIL_CHARS = "，、"
SOUP_HEAD_RE = re.compile(
    r"^(然后|接着|随后|继而|而后|此后|首先|其次|最后|否则|并且|而且|写完后|完成后|跑完后|第[一二三四五六七八九十0-9]+步|[且则才])"
)

FENCE_RE = re.compile(r"^(```|~~~)")
QUOTE_SPAN_RE = re.compile(r"「[^」]*」")
# 正文出现这些动作说明命令要改既有文件，allowed-tools 应预批 Edit
EDIT_NEED_RE = re.compile(r"回写|补进|增量段|改 `INTENT|更新既有|修改既有|改写既有")


def find_plugins_dir() -> Optional[str]:
    """从脚本位置向上找本仓根（含 plugins/ 子目录）；本仓外使用返回 None。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "plugins")):
            return os.path.join(d, "plugins")
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent
    return None


def split_frontmatter(text: str) -> Tuple[str, str]:
    """按首尾 `---` 切出 frontmatter 与正文；无 frontmatter 时返回空串与原正文。"""
    text = text.lstrip("﻿")
    if not text.startswith("---"):
        return "", text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return "", text
    return parts[1], parts[2]


def strip_quotes(value: str) -> str:
    """去掉 YAML 单双引号包裹。"""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_scalar(value: str):
    """把单行 YAML 标量解析为字符串或列表（兼容内联数组与逗号串）。"""
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [strip_quotes(x) for x in inner.split(",") if x.strip()]
    return strip_quotes(value)


def parse_frontmatter(frontmatter: str) -> Dict[str, object]:
    """轻量解析顶层 YAML 键；只支持标量、内联数组、短横线列表与折叠块。"""
    data: Dict[str, object] = {}
    current: Optional[str] = None
    fold = False
    for raw in frontmatter.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        stripped = raw.lstrip()
        indented = len(stripped) != len(raw)
        if not indented:
            match = KEY_RE.match(stripped)
            if match:
                current = match.group(1)
                value = match.group(2).strip()
                if value in {">", "|", ">-", "|-"}:
                    data[current] = ""
                    fold = True
                else:
                    data[current] = [] if not value else parse_scalar(value)
                    fold = False
                continue
        if current and fold and indented:
            data[current] = f"{data.get(current, '')} {stripped}".strip()
            continue
        if current and stripped.startswith("- "):
            if not isinstance(data.get(current), list):
                data[current] = []
            data[current].append(strip_quotes(stripped[2:]))
    return data


def as_list(data: Dict[str, object], key: str) -> List[str]:
    """取字段为字符串列表；逗号分隔字符串与内联数组都归一为列表。"""
    value = data.get(key)
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]
    return []


def prose_lines_with_lineno(body: str, start_lineno: int) -> List[Tuple[int, str]]:
    """返回（文件行号, 行文本）列表；剔掉围栏代码块，保留标题行。"""
    pairs: List[Tuple[int, str]] = []
    in_fence = False
    for offset, line in enumerate(body.splitlines(), start_lineno):
        if re.match(r"^(```|~~~)", line.strip()):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        pairs.append((offset, line))
    return pairs


def check_frontmatter(data: Dict[str, object], errors: List[str], warnings: List[str]) -> None:
    """检查 frontmatter 三字段口径与无效字段。"""
    desc = str(data.get("description", "")).strip()
    if not desc:
        errors.append("缺少 description")
    else:
        if len(desc) > DESC_MAX:
            warnings.append(f"description {len(desc)} 字符（团队提醒上限 {DESC_MAX}）")
        for word in NEGATIVE_WORDS:
            if word in desc:
                errors.append(f"description 含否定边界词「{word}」")
        for route in ROUTE_RES:
            match = route.search(desc)
            if match:
                errors.append(f"description 疑似归属路由「{match.group(0)}」")
        if WORKFLOW_RE.search(desc):
            warnings.append("description 疑似写了工作流步骤（用户读菜单只需要能力与场景）")
        if desc.count("→") + desc.count("->") + desc.count("=>") >= ARROW_CHAIN_MIN:
            warnings.append("description 疑似流程总结（用箭头串起多步；只写能力与场景词，反模式十九）")

    hint = str(data.get("argument-hint", "")).strip()
    if not hint:
        warnings.append("缺 argument-hint（可选字段，建议给人话示例）")
    elif re.search(r"(?<!\S)--[a-zA-Z]", hint):
        errors.append("argument-hint 含开关语法（调用形态是命令 + 一段描述，禁 --flag）")

    tools = as_list(data, "allowed-tools")
    if not tools:
        warnings.append("allowed-tools 缺失或为空（建议按最小权限显式声明）")

    dmi = data.get("disable-model-invocation")
    if dmi is True or str(dmi).lower() == "true":
        errors.append("禁带 disable-model-invocation（实测该键连用户 / 菜单一并藏掉，手动命令加了用户就调不了）")

    if "name" in data:
        errors.append("command 写了 name 字段（文件名即命令名，该字段不生效）")
    for key in data:
        if key not in KNOWN_KEYS:
            warnings.append(f"未知字段「{key}」（宿主静默忽略）")


def check_body(path: str, body: str, start_lineno: int, errors: List[str], warnings: List[str]) -> None:
    """检查正文：命名、目录、排版四律、语汇、编号、编排件与体量。"""
    stem = os.path.splitext(os.path.basename(path))[0]
    if not NAME_RE.match(stem):
        errors.append(f"文件名「{stem}」非 kebab-case")
    normalized = path.replace(os.sep, "/")
    if re.search(r"/commands/.+/.+\.md$", normalized):
        errors.append("commands/ 子目录会被解析成命名空间命令；参考文档放 references/，产出资产放 assets/")

    pairs = prose_lines_with_lineno(body, start_lineno)
    n_lines = len([line for _, line in pairs if line.strip()])

    for lineno, line in pairs:
        stripped = QUOTE_SPAN_RE.sub("", line)
        if HEADING_RE.match(line.strip()):
            continue
        if DASH in stripped:
            errors.append(f"{lineno} 行正文用破折号焊接分句（拆句或改冒号句号）")
        hit = SYMBOL_RE.search(stripped)
        if hit:
            errors.append(f"{lineno} 行正文用视觉符号当逻辑指令（改文字词）")
    for word in DISCUSSION_WORDS:
        if word in body:
            errors.append(f"正文含讨论语汇「{word}」（只写执行事实）")
    if TOMBSTONE_RE.search(body):
        warnings.append("正文疑似墓碑句（已退役 / 已迁移式变更史注记；现状文档删句，演进归 git 与 ADR）")
    for lineno, line in pairs:
        stripped = QUOTE_SPAN_RE.sub("", line)
        if REQUIRED_REF_RE.search(stripped):
            warnings.append(f"{lineno} 行必读内容指向 reference（必读判据留正文，条件细节才进 reference）")
        entry = ENTRY_RE.search(stripped)
        if entry:
            warnings.append(f"{lineno} 行正文出现其他入口名「{entry.group(0)}」（command 只写本命令）")

    numbers: List[int] = []
    prev_level = 0
    for lineno, line in pairs:
        stripped = line.strip()
        if not HEADING_RE.match(stripped):
            continue
        level = len(stripped) - len(stripped.lstrip("#"))
        if level > prev_level + 1:
            warnings.append(f"{lineno} 行标题跳级（H{prev_level} 到 H{level}）")
        prev_level = level
        if level != 2:
            continue
        num_match = re.match(r"^(\d+)[.、]", stripped.lstrip("#").strip())
        if num_match:
            num = int(num_match.group(1))
            if num in numbers:
                errors.append(f"{lineno} 行二级标题编号 {num} 重复（小节骨架连续编号）")
            numbers.append(num)

    if n_lines > ORCHESTRATE_LINES:
        if "TodoWrite" not in body:
            warnings.append("编排体量正文未提 TodoWrite 进度跟踪（多阶段开工按阶段建清单）")
        if "下一步" not in body:
            warnings.append("编排体量正文未提「下一步」收尾（给可粘贴的精确命令 + 一行理由）")
    if n_lines > BODY_MAX_LINES:
        warnings.append(f"正文 {n_lines} 行（超 {BODY_MAX_LINES}，先看能否拆 skill 或收 references）")

    pseudo_list_warnings(pairs, warnings)

    bold_count = sum(len(re.findall(r"\*\*[^*]+\*\*", line)) for _, line in pairs)
    if n_lines and bold_count * 100 > BOLD_PER_100 * n_lines:
        errors.append(f"粗体 {bold_count} 处 / {n_lines} 行（超 {BOLD_PER_100} 处/百行，到处加粗等于没加粗）")

    for lineno, line in pairs:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            for cell in stripped.strip("|").split("|"):
                if len(cell.strip()) > TABLE_CELL_MAX:
                    warnings.append(f"{lineno} 行表格单格超 {TABLE_CELL_MAX} 字（只装短语）")
                    break

    for lineno, line in pairs:
        if ABS_PATH_RE.search(line):
            warnings.append(f"{lineno} 行疑似硬编码绝对路径")
            break


def pseudo_list_warnings(pairs: List[Tuple[int, str]], warnings: List[str]) -> None:
    """伪列表对向检测（WARN）：连贯句疑似被拆成列表碎条（启发式不拦）。

    判定需语义理解、信号词表不可穷举，强拦必误报，故只提醒（反模式九）。
    只查无序列表（有序列表的顺序词冗余但语义自洽）；项尾口径 = 条目可读文本
    末字符（「」引号内与行内代码不计）。同一连续列表段 ≥2 项命中才报：
    单项命中多为巧合（如字段名「最后更新时间」）。
    """
    hits: List[Tuple[int, str]] = []

    def flush() -> None:
        if len(hits) >= 2:
            warnings.append(f"伪列表 {len(hits)} 项（首处 {hits[0][0]} 行 {hits[0][1]}；连贯句并回段落或改有序列表）")
        hits.clear()

    for lineno, line in pairs:
        text = line.strip()
        if not text.startswith(("-", "*")):
            flush()
            continue
        body = QUOTE_SPAN_RE.sub("", text).replace("**", "")
        body = re.sub(r"`[^`\n]*`", "", body)
        body = re.sub(r"^[-*]\s+", "", body).strip()
        if not body:
            continue
        if body[-1] in SOUP_TAIL_CHARS:
            hits.append((lineno, "项尾接续标点"))
        elif SOUP_HEAD_RE.match(body):
            hits.append((lineno, "项首顺序连接词"))
    flush()


def check_command(path: str) -> Tuple[List[str], List[str]]:
    """检查单个 command 文件，返回（ERROR 列表, WARN 列表）。"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    frontmatter, body = split_frontmatter(text)
    errors: List[str] = []
    warnings: List[str] = []
    if not frontmatter:
        errors.append("缺 frontmatter（--- 包裹的 description 等字段）")
    else:
        data = parse_frontmatter(frontmatter)
        check_frontmatter(data, errors, warnings)
        if EDIT_NEED_RE.search(body) and "Edit" not in as_list(data, "allowed-tools"):
            warnings.append("正文要改既有文件，allowed-tools 未预批 Edit（官方语义是免确认预批，不是限定可用）")
    # 正文首字符所在文件行号：数正文前的换行再补一（split 后正文从第二个 --- 行中间开始）。
    start_lineno = text[: len(text) - len(body)].count("\n") + 1
    check_body(path, body, start_lineno, errors, warnings)
    xref.check_xref(path, body, errors, warnings)
    return errors, warnings


def is_external_plugin(path: str) -> bool:
    """收录插件整目录不检。"""
    normalized = path.replace(os.sep, "/")
    return "/external_plugins/" in normalized


def collect_targets(args: List[str], plugins_dir: Optional[str]) -> List[str]:
    """收集待检文件：无参数扫本仓自研插件 commands/*.md；有参数按文件或目录收集。"""
    if not args:
        if not plugins_dir:
            return []
        targets = []
        for plugin_dir in sorted(glob.glob(os.path.join(plugins_dir, "*"))):
            if is_external_plugin(plugin_dir) or os.path.isfile(plugin_dir):
                continue
            targets.extend(sorted(glob.glob(os.path.join(plugin_dir, "commands", "*.md"))))
        return targets

    targets = []
    for arg in args:
        path = os.path.abspath(arg)
        if os.path.isfile(path) and path.endswith(".md"):
            targets.append(path)
        elif os.path.isdir(path):
            found = sorted(glob.glob(os.path.join(path, "commands", "*.md")))
            if not found:
                found = sorted(glob.glob(os.path.join(path, "**", "commands", "*.md"), recursive=True))
            if not found and os.path.basename(path.rstrip(os.sep)) == "commands":
                found = sorted(glob.glob(os.path.join(path, "*.md")))
            if found:
                targets.extend(found)
            else:
                print(f"跳过（目录下无 commands/*.md）：{arg}")
        else:
            print(f"跳过（非 command 文件或目录）：{arg}")
    return list(dict.fromkeys(targets))


def report(path: str, errors: List[str], warnings: List[str]) -> None:
    """输出单文件检查结果。"""
    rel = os.path.relpath(path)
    if errors:
        print(f"[FAIL] {rel}")
    elif warnings:
        print(f"[WARN] {rel}")
    else:
        print(f"[PASS] {rel}")
    for error in errors:
        print(f"    ERROR {error}")
    for warning in warnings:
        print(f"    WARN  {warning}")


def main() -> int:
    """跑 command 机检；返回 0（无 ERROR）/ 1（有 ERROR）。"""
    plugins_dir = find_plugins_dir()
    targets = [t for t in collect_targets(sys.argv[1:], plugins_dir) if not is_external_plugin(t)]
    if not targets:
        print("未找到待检 command（本仓外使用请传 command 文件或目录）")
        return 1
    total_err = 0
    total_warn = 0
    for path in targets:
        errors, warnings = check_command(path)
        report(path, errors, warnings)
        total_err += len(errors)
        total_warn += len(warnings)
    if total_err:
        print(f"\n[FAIL] {len(targets)} 个 command：{total_err} ERROR / {total_warn} WARN")
        return 1
    print(f"\n[PASS] {len(targets)} 个 command 无 ERROR（{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
