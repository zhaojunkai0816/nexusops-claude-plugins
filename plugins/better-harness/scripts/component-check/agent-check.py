#!/usr/bin/env python3
"""子代理（agent）frontmatter 与结构事实机检。

只判事实：字段存在性、字段解析、字段面与取值合法性、工具面、绝对路径与跨插件引用可解析。
写法与措辞（description 措辞、正文体量、语汇、角色表述）不机检，交方法论与组件评审。

frontmatter：
  - 缺 name / description、name 不合规（kebab-case、3-50 字符、不含冒号）→ ERROR
  - description >1024 字符 → WARN（agent 无官方硬限，取 skill 同口径做团队提醒）
  - 插件子代理忽略 permissionMode / hooks / mcpServers → ERROR
    （写进插件 agents/ 不生效且不报错；非插件路径降为 WARN）
  - initialPrompt 仅对主会话 agent（--agent）有效，插件子代理忽略 → WARN
    （官方 claude-security 用它跑主会话；脚本不区分上下文，只提醒核对用途）
  - 未知字段 → WARN（Claude Code 静默忽略）
  - tools 与 disallowedTools 重复条目 → WARN（重复条目会被移除）
  - tools 为空、model / memory / omitClaudeMd 取值异常 → ERROR

正文：
  - 硬编码绝对路径 → WARN

跨插件引用（解析逻辑在 xref.py，本仓外使用时跳过）：
  - `插件:skill` 在本仓找不到对应 skill / agent / command → ERROR
  - 同行 `插件:skill` 后跟的 reference 文件在本仓不存在 → ERROR；只在别的插件下有 → WARN
  - 同行文件或 skill 之后出现 §N → WARN（跨文件节号脆引用，反模式二十二）

用法：python3 plugins/better-harness/scripts/component-check/agent-check.py [agent.md 或目录 ...]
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
ABS_PATH_RE = re.compile(r"(?<![\w.])/(?:Users|home|tmp|var|opt)/|(?<![\w])[A-Za-z]:[\\/]")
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
    """判断 agent 文件是否位于某个插件根 agents/ 目录（不把 skills/*/agents 当插件代理）。"""
    p = os.path.abspath(path)
    if os.path.basename(os.path.dirname(p)) != "agents":
        return False
    current = os.path.dirname(os.path.dirname(p))
    for _ in range(8):
        if os.path.isfile(os.path.join(current, ".claude-plugin", "plugin.json")):
            return True
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    normalized = p.replace(os.sep, "/")
    return bool(re.search(r"/(?:plugins|external_plugins)/[^/]+/agents/[^/]+\.md$", normalized))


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
    elif len(desc) > DESC_MAX:
        warnings.append(f"description {len(desc)} 字符（团队提醒上限 {DESC_MAX}）")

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
        if key not in data:
            continue
        if key == "initialPrompt":
            warnings.append("字段「initialPrompt」仅对主会话 agent（--agent）有效，插件子代理忽略；按用途核对")
            continue
        message = f"字段「{key}」对插件子代理忽略，写了也不生效"
        if is_plugin_agent(path):
            errors.append(message)
        else:
            warnings.append(message)

    for key in sorted(set(data) - OFFICIAL_KEYS):
        warnings.append(f"未知字段「{key}」会被静默忽略")


def check_tools(data: Dict[str, object], body: str, errors: List[str], warnings: List[str]) -> None:
    """检查工具面：空允许列表、重复条目。"""
    tools = as_list(data, "tools")
    disallowed = as_list(data, "disallowedTools")
    if "tools" in data and not tools:
        errors.append("tools 为空列表，子代理会因零工具启动失败")
    overlap = sorted(set(tools) & set(disallowed))
    if overlap:
        warnings.append(f"tools 与 disallowedTools 重复条目 {', '.join(overlap)}（重复条目会被移除）")


def check_body(body: str, errors: List[str], warnings: List[str]) -> None:
    """检查正文结构事实：硬编码绝对路径。"""
    if ABS_PATH_RE.search(body):
        warnings.append("正文含硬编码绝对路径，改用相对路径或运行时取证")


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
            found = sorted(glob.glob(os.path.join(path, "**", "agents", "*.md"), recursive=True))
            if not found and os.path.basename(path.rstrip(os.sep)) == "agents":
                found = sorted(glob.glob(os.path.join(path, "*.md")))
            if not found and os.path.isdir(os.path.join(path, "agents")):
                found = sorted(glob.glob(os.path.join(path, "agents", "*.md")))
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
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return 0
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
