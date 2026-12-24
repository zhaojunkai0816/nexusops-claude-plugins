#!/usr/bin/env python3
"""command（手动入口）frontmatter 与结构事实机检。

只判事实：字段存在性、字段解析、字段面合法性、目录约定、绝对路径与跨插件引用可解析。
写法与措辞（description 措辞、正文排版、语汇、体量）不机检，交方法论与组件评审。

frontmatter：
  - 缺 description → ERROR
  - description >1024 字符 → WARN（团队提醒上限）
  - argument-hint 缺失 → WARN；含 --flag 开关语法 → WARN（调用形态优先命令 + 一段自由描述）
  - allowed-tools 缺失或为空 → WARN
  - 带 `disable-model-invocation: true` → ERROR（实测该键连用户 `/` 菜单一并藏掉，手动命令加了用户就调不了）
  - command 写 name 字段 → ERROR（文件名即命令名，该字段不生效）
  - 未知字段 → WARN（宿主静默忽略）

正文：
  - 文件名非 kebab-case → WARN（命名约定，不阻塞）；commands/ 子目录文件 → ERROR（会解析成命名空间命令）
  - 正文出现其他入口名 → WARN（command 只写本命令）
  - 硬编码绝对路径 → WARN

跨插件引用（解析逻辑在 xref.py，本仓外使用时跳过）：
  - `插件:skill` 在本仓找不到对应 skill / agent / command → ERROR
  - 同行 `插件:skill` 后跟的 reference 文件在本仓不存在 → ERROR；只在别的插件下有 → WARN
  - 同行文件或 skill 之后出现 §N → WARN（跨文件节号脆引用，反模式二十二）

用法：python3 plugins/better-harness/scripts/component-check/command-check.py [command.md 或目录 ...]
  不传参数：在本仓扫全部自研插件的 commands/*.md（收录插件跳过）。
  传参数：只查指定 command 文件或目录。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。
"""

import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xref  # noqa: E402

NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
DESC_MAX = 1024
ABS_PATH_RE = re.compile(r"(?<![\w.])/(?:Users|home|tmp|var|opt)/|(?<![\w])[A-Za-z]:[\\/]")
KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$")
KNOWN_KEYS = {
    "description",
    "argument-hint",
    "allowed-tools",
    "model",
    "disable-model-invocation",
    "arguments",
    "hide-from-slash-command-tool",
}
ENTRY_RE = re.compile(r"/[a-z][a-z0-9-]*:[a-z][a-z0-9-]+")
FENCE_RE = re.compile(r"^(```|~~~)")
QUOTE_SPAN_RE = re.compile(r"「[^」]*」")


def find_plugins_dir() -> str | None:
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


def split_frontmatter(text: str) -> tuple[str, str]:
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


def parse_frontmatter(frontmatter: str) -> dict[str, object]:
    """轻量解析顶层 YAML 键；只支持标量、内联数组、短横线列表与折叠块。"""
    data: dict[str, object] = {}
    current: str | None = None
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


def as_list(data: dict[str, object], key: str) -> list[str]:
    """取字段为字符串列表；逗号分隔字符串与内联数组都归一为列表。"""
    value = data.get(key)
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]
    return []


def prose_lines_with_lineno(body: str, start_lineno: int) -> list[tuple[int, str]]:
    """返回（文件行号, 行文本）列表；剔掉围栏代码块，保留标题行。"""
    pairs: list[tuple[int, str]] = []
    in_fence = False
    for offset, line in enumerate(body.splitlines(), start_lineno):
        if re.match(r"^(```|~~~)", line.strip()):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        pairs.append((offset, line))
    return pairs


def check_frontmatter(data: dict[str, object], errors: list[str], warnings: list[str]) -> None:
    """检查 frontmatter 字段存在性与合法取值。"""
    desc = str(data.get("description", "")).strip()
    if not desc:
        errors.append("缺少 description")
    elif len(desc) > DESC_MAX:
        warnings.append(f"description {len(desc)} 字符（团队提醒上限 {DESC_MAX}）")

    hint = str(data.get("argument-hint", "")).strip()
    if not hint:
        warnings.append("缺 argument-hint（可选字段，建议给人话示例）")
    elif re.search(r"(?<!\S)--[a-zA-Z]", hint):
        warnings.append("argument-hint 含开关语法（调用形态优先命令 + 一段自由描述；官方命令也接受 --flag）")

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


def check_body(path: str, body: str, start_lineno: int, errors: list[str], warnings: list[str]) -> None:
    """检查正文结构事实：命名、目录、其他入口名与绝对路径。"""
    stem = os.path.splitext(os.path.basename(path))[0]
    if not NAME_RE.match(stem):
        warnings.append(f"文件名「{stem}」非 kebab-case（命名约定，不阻塞）")
    normalized = path.replace(os.sep, "/")
    if re.search(r"/commands/.+/.+\.md$", normalized):
        errors.append("commands/ 子目录会被解析成命名空间命令；参考文档放 references/，产出资产放 assets/")

    pairs = prose_lines_with_lineno(body, start_lineno)
    for lineno, line in pairs:
        stripped = QUOTE_SPAN_RE.sub("", line)
        if any(marker in line for marker in ("下一步", "→", "重定向")):
            continue
        entry = ENTRY_RE.search(stripped)
        if entry:
            warnings.append(f"{lineno} 行正文出现其他入口名「{entry.group(0)}」（command 只写本命令）")

    for lineno, line in pairs:
        if ABS_PATH_RE.search(line):
            warnings.append(f"{lineno} 行疑似硬编码绝对路径")
            break


def check_command(path: str) -> tuple[list[str], list[str]]:
    """检查单个 command 文件，返回（ERROR 列表, WARN 列表）。"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    frontmatter, body = split_frontmatter(text)
    errors: list[str] = []
    warnings: list[str] = []
    if not frontmatter:
        errors.append("缺 frontmatter（--- 包裹的 description 等字段）")
    else:
        data = parse_frontmatter(frontmatter)
        check_frontmatter(data, errors, warnings)
    # 正文首字符所在文件行号：数正文前的换行再补一（split 后正文从第二个 --- 行中间开始）。
    start_lineno = text[: len(text) - len(body)].count("\n") + 1
    check_body(path, body, start_lineno, errors, warnings)
    xref.check_xref(path, body, errors, warnings)
    return errors, warnings


def is_external_plugin(path: str) -> bool:
    """收录插件整目录不检。"""
    normalized = path.replace(os.sep, "/")
    return "/external_plugins/" in normalized


def collect_targets(args: list[str], plugins_dir: str | None) -> list[str]:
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
                found = sorted(glob.glob(os.path.join(path, "**", "commands", "**", "*.md"), recursive=True))
            if not found and os.path.basename(path.rstrip(os.sep)) == "commands":
                found = sorted(glob.glob(os.path.join(path, "**", "*.md"), recursive=True))
            if found:
                targets.extend(found)
            else:
                print(f"跳过（目录下无 commands/*.md）：{arg}")
        else:
            print(f"跳过（非 command 文件或目录）：{arg}")
    return list(dict.fromkeys(targets))


def report(path: str, errors: list[str], warnings: list[str]) -> None:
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
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return 0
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
