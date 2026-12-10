#!/usr/bin/env python3
"""子代理（agent）frontmatter 与正文机检。

判据出处（规范真相源，本脚本只做机械复验）：
  plugins/component-craft/skills/component-design/references/agent.md
  .claude/rules/known-bad-patterns.md 反模式八 / 十九 / 二十四

frontmatter：
  - 缺 name / description、name 不合规（kebab-case、3-50 字符、不含冒号）→ ERROR
  - description 含否定边界词 / 归属路由 → ERROR；出现步骤字样 → WARN
  - description 用箭头串起多步 → WARN（流程总结；存量普遍这么写，先提醒，清零后升 ERROR）
  - description >1024 字符 → WARN（agent 无官方硬限，取 skill 同口径做团队提醒）
  - 插件子代理忽略 permissionMode / hooks / mcpServers / initialPrompt → ERROR
    （写进插件 agents/ 不生效且不报错；非插件路径降为 WARN）
  - 未知字段 → WARN（Claude Code 静默忽略）
  - tools 与 disallowedTools 重复条目 → WARN（重复条目会被移除）
  - tools 为空、model / memory / omitClaudeMd 取值异常 → ERROR
  - memory 自动启用 Read/Write/Edit，正文声称只读时 → WARN
  - 正文声称只读但 disallowedTools 未禁 Agent → WARN（审查者可经子代理改文件；tools 白名单已不含 Agent 时不报）

正文：
  - 缺职责 / 流程 / 输出 / 边界类文字 → WARN（system prompt 结构三件套）
  - 缺「质量标准 / 自查门」一节 → WARN（官方结构的一节；写法是语感判断，只认节名）
  - 正文提到机检脚本名却没给隔离上下文能定位的路径 → WARN（委派信息自包含；路径写法不止一种，只提醒）
  - 正文 <500 或 >3000 字符 → WARN（复杂角色可超，先看是否该拆）
  - 正文声称只读 / 不落码但未声明 tools 或 disallowedTools → WARN
  - 硬编码绝对路径 → WARN
  - 配置取值指引句（「看/读/速查 … project.yaml〈键〉」）→ ERROR
    （角色 agent 不携带配置载体取值说明：取值真相源在项目 AGENTS.md / project.yaml，
     agent 正文只写动作纪律；owner 插件与 harness 生成端文档不受此限——本检查只扫 agents/）

跨插件引用（解析逻辑在 xref.py，本仓外使用时跳过）：
  - `插件:skill` 在本仓找不到对应 skill / agent / command → ERROR
  - 同行 `插件:skill` 后跟的 reference 文件在本仓不存在 → ERROR；只在别的插件下有 → WARN
  - 同行文件或 skill 之后出现 §N → WARN（跨文件节号脆引用，反模式二十二）

用法：python3 plugins/component-craft/scripts/agent-check.py [agent.md 或目录 ...]
  不传参数：在本仓扫全部自研插件的 agents/*.md（收录插件跳过）。
  传参数：只查指定 agent 文件或目录。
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
READONLY_CLAIM = re.compile("不落码|只返回内容|只返回文本|交调用方落盘|不落任何码|不修改任何文件")
# description 里的箭头流程串：两处及以上箭头多半在用步骤串总结工作流（启发式 → WARN）。
ARROW_CHAIN_MIN = 2
SCRIPT_NAME_RE = re.compile(
    r"prose-style-check|skill-dup-check|skill-vocab-check|command-check|agent-check|\bcheck\.py"
)
QUALITY_SECTION_RE = re.compile(r"质量标准|自查门|自检|自查")
ABS_PATH_RE = re.compile(r"(?<![\w.])/(?:Users|home|tmp|var|opt)/|(?<![\w])[A-Za-z]:[\\/]")
# 配置取值指引句：取值动词（看/读/速查）+ 近邻 project(.local).yaml 载体名。
# agent 不携带配置取值说明——真相源在项目 AGENTS.md / project.yaml（本仓 2026-12 收敛裁定）。
CONFIG_POINTER_RE = re.compile(r"(?:看|读|速查)(?:项目)?[^。\n]{0,8}project(?:\.local)?\.yaml")
KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_]*):\s*(.*)$")
FM_RE = re.compile(r"^---\s*$")

# 插件子代理支持的字段（官方 sub-agents 文档 + plugins/components 文档）。
SUPPORTED_KEYS = {
    "name",
    "description",
    "tools",
    "disallowedTools",
    "model",
    "maxTurns",
    "autoCompactWindow",
    "skills",
    "memory",
    "background",
    "omitClaudeMd",
    "effort",
    "isolation",
    "color",
    "experimental",
}
# 普通子代理支持、但插件子代理忽略的字段。
PLUGIN_IGNORED_KEYS = {"permissionMode", "hooks", "mcpServers", "initialPrompt"}
OFFICIAL_KEYS = SUPPORTED_KEYS | PLUGIN_IGNORED_KEYS
MODEL_ALIASES = {"inherit", "sonnet", "opus", "haiku", "fable"}
MEMORY_SCOPES = {"user", "project", "local"}
EFFORT_LEVELS = {"low", "medium", "high", "xhigh", "max"}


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
    """把单行 YAML 标量解析为字符串或列表（兼容内联数组）。"""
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


def is_plugin_agent(path: str) -> bool:
    """判断 agent 文件是否位于插件 agents/ 目录。"""
    normalized = path.replace(os.sep, "/")
    return "/agents/" in normalized and ("/plugins/" in normalized or "/external_plugins/" in normalized)


def check_frontmatter(data: Dict[str, object], path: str, errors: List[str], warnings: List[str]) -> None:
    """检查 frontmatter 必填、命名、描述与字段面。"""
    name = str(data.get("name", "")).strip()
    if not name:
        errors.append("缺少 name")
    else:
        if not NAME_RE.match(name):
            errors.append(f"name「{name}」不是 kebab-case（小写字母开头，字母数字连字符）")
        if not 3 <= len(name) <= 50:
            errors.append(f"name 长度 {len(name)}（团队口径 3-50 字符）")
        if ":" in name:
            errors.append(f"name「{name}」含冒号（插件作用域保留）")
        stem = os.path.splitext(os.path.basename(path))[0]
        if stem != name:
            warnings.append(f"文件名「{stem}.md」与 name「{name}」不一致")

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
            warnings.append("description 疑似工作流总结（出现步骤字样）")
        if desc.count("→") + desc.count("->") + desc.count("=>") >= ARROW_CHAIN_MIN:
            warnings.append("description 疑似流程总结（用箭头串起多步；只写能力与场景词，反模式十九）")

    model = str(data.get("model", "")).strip()
    if model and model not in MODEL_ALIASES and not model.startswith("claude-"):
        warnings.append(f"model「{model}」不是已知别名或完整模型 ID")

    memory = str(data.get("memory", "")).strip()
    if memory and memory not in MEMORY_SCOPES:
        errors.append(f"memory「{memory}」取值非法（user / project / local）")

    effort = str(data.get("effort", "")).strip()
    if effort and effort not in EFFORT_LEVELS:
        errors.append(f"effort「{effort}」取值非法（low / medium / high / xhigh / max）")

    omit = str(data.get("omitClaudeMd", "")).strip().lower()
    if omit and omit not in {"true", "false"}:
        errors.append(f"omitClaudeMd「{omit}」不是布尔值")

    skills = as_list(data, "skills")
    if len(skills) > 32:
        warnings.append(f"skills 预加载 {len(skills)} 个（上限 32）")

    for key in sorted(PLUGIN_IGNORED_KEYS):
        if key in data:
            message = f"字段「{key}」对插件子代理忽略，写了也不生效"
            if is_plugin_agent(path):
                errors.append(message)
            else:
                warnings.append(message)

    for key in sorted(set(data) - OFFICIAL_KEYS):
        warnings.append(f"未知字段「{key}」会被静默忽略")


def check_tools(data: Dict[str, object], body: str, errors: List[str], warnings: List[str]) -> None:
    """检查工具面：空允许列表、重复条目、只读声明未落工具层。"""
    tools = as_list(data, "tools")
    disallowed = as_list(data, "disallowedTools")
    if "tools" in data and not tools:
        errors.append("tools 为空列表，子代理会因零工具启动失败")
    overlap = sorted(set(tools) & set(disallowed))
    if overlap:
        warnings.append(f"tools 与 disallowedTools 重复条目 {', '.join(overlap)}（重复条目会被移除）")

    claim_lines = [line for line in body.splitlines() if READONLY_CLAIM.search(line) and not re.search(r"归\s*`", line)]
    if claim_lines and "tools" not in data and "disallowedTools" not in data:
        warnings.append("正文声称只读 / 不落码但未声明 tools 或 disallowedTools（只读约束疑似未落工具层）")
    if claim_lines and disallowed and not any(tool.split("(")[0].strip() == "Agent" for tool in disallowed):
        # tools 白名单里没有 Agent（也没给通配）时，子代理本来就派不了子代理，不算漏洞。
        agent_reachable = "tools" not in data or any(t.split("(")[0].strip() in ("Agent", "*") for t in tools)
        if agent_reachable:
            warnings.append("正文声称只读但 disallowedTools 未禁 Agent（审查者可经子代理改文件）")
    if claim_lines and str(data.get("memory", "")).strip():
        warnings.append("正文声称只读但启用了 memory（memory 会自动启用 Read/Write/Edit 管记忆文件）")


def check_body(body: str, errors: List[str], warnings: List[str]) -> None:
    """检查 system prompt 结构关键词、体量、硬编码路径与配置取值指引句。"""
    length = len(body)
    if length < 500:
        warnings.append(f"正文 {length} 字符（目标 500-3000，可能缺少流程或输出契约）")
    elif length > 3000:
        warnings.append(f"正文 {length} 字符（目标 500-3000，复杂角色可超，先看是否该拆角色或移条件性知识进 skill）")
    checks = [
        ("职责", ("职责", "角色", "定位")),
        ("流程", ("流程", "步骤", "工作方式", "执行纪律", "执行")),
        ("输出", ("输出", "返回")),
        ("边界或失败", ("边界", "失败", "禁止", "约束", "红线", "纪律", "范围")),
    ]
    for label, words in checks:
        if not any(word in body for word in words):
            warnings.append(f"正文未见「{label}」类结构，核对 system prompt 是否完整")
    if not QUALITY_SECTION_RE.search(body):
        warnings.append("正文没有「质量标准」或「自查门」一节（官方 agent 结构的一节：产出前逐项自查）")
    if SCRIPT_NAME_RE.search(body) and "${CLAUDE_PLUGIN_ROOT}" not in body and "Glob" not in body:
        warnings.append(
            "正文提到机检脚本名，但没给隔离上下文能定位的路径（用 ${CLAUDE_PLUGIN_ROOT}/scripts/ 或写明用 Glob 定位）"
        )
    if ABS_PATH_RE.search(body):
        warnings.append("正文含硬编码绝对路径，改用相对路径或运行时取证")
    match = CONFIG_POINTER_RE.search(body)
    if match:
        errors.append(
            f"配置取值指引句「…{match.group(0)}…」（取值真相源在项目 AGENTS.md / project.yaml，agent 只写动作纪律）"
        )


def check_agent(path: str) -> Tuple[List[str], List[str]]:
    """检查单个 agent 文件，返回 (errors, warnings)。"""
    with open(path, encoding="utf-8", errors="ignore") as handle:
        text = handle.read()
    frontmatter, body = split_frontmatter(text)
    errors: List[str] = []
    warnings: List[str] = []
    if not frontmatter:
        errors.append("缺少 YAML frontmatter")
        return errors, warnings
    data = parse_frontmatter(frontmatter)
    check_frontmatter(data, path, errors, warnings)
    check_tools(data, body, errors, warnings)
    if not body.strip():
        errors.append("正文为空，缺少 system prompt")
    else:
        check_body(body, errors, warnings)
        xref.check_xref(path, body, errors, warnings)
    return errors, warnings


def collect_targets(args: List[str], plugins_dir: Optional[str]) -> List[str]:
    """解析命令行参数为 agent 文件列表；无参数时回收全量自研插件 agent。"""
    if not args:
        if not plugins_dir:
            return []
        targets = []
        for plugin in sorted(os.listdir(plugins_dir)):
            plugin_root = os.path.join(plugins_dir, plugin)
            if os.path.isfile(os.path.join(plugin_root, "upstream.json")):
                continue
            targets.extend(sorted(glob.glob(os.path.join(plugin_root, "agents", "*.md"))))
        return targets

    targets = []
    for arg in args:
        path = os.path.abspath(arg)
        if os.path.isfile(path) and path.endswith(".md"):
            targets.append(path)
        elif os.path.isdir(path):
            found = sorted(glob.glob(os.path.join(path, "agents", "*.md")))
            if not found:
                found = sorted(glob.glob(os.path.join(path, "**", "agents", "*.md"), recursive=True))
            if not found and os.path.basename(path.rstrip(os.sep)) == "agents":
                found = sorted(glob.glob(os.path.join(path, "*.md")))
            if found:
                targets.extend(found)
            else:
                print(f"跳过（目录下无 agents/*.md）：{arg}")
        else:
            print(f"跳过（非 agent 文件或目录）：{arg}")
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
    """跑 agent 机检；返回 0（无 ERROR）/ 1（有 ERROR）。"""
    plugins_dir = find_plugins_dir()
    targets = collect_targets(sys.argv[1:], plugins_dir)
    if not targets:
        print("未找到待检 agent（本仓外使用请传 agent 文件或目录）")
        return 1
    total_err = 0
    total_warn = 0
    for path in targets:
        errors, warnings = check_agent(path)
        report(path, errors, warnings)
        total_err += len(errors)
        total_warn += len(warnings)
    if total_err:
        print(f"\n[FAIL] {len(targets)} 个 agent：{total_err} ERROR / {total_warn} WARN")
        return 1
    print(f"\n[PASS] {len(targets)} 个 agent 无 ERROR（{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
