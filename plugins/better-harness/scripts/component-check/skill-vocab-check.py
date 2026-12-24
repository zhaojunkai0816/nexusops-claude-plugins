#!/usr/bin/env python3
"""skill description 硬限与跨 skill 引用机检。

只判事实：
  - description >1024 字符 → ERROR（agentskills.io 官方硬限）；>150 字符 → WARN（团队提醒上限）
  - 正文（代码块外）出现其他 command 入口或跨 skill 引用 → WARN（结构依赖方向，非语感）
  - 同插件内部引用与本插件 plugin.json 声明依赖的引用不报 WARN（合法装配）

写法质量（description 措辞、正文语汇、排版与文风）不机检，交方法论与组件评审。

用法：python3 plugins/better-harness/scripts/component-check/skill-vocab-check.py [SKILL.md 或 skill 目录 ...]
  不传参数：在本仓扫全部自研插件 skills/*（收录插件整目录跳过）。
  传参数：只查指定 skill。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。
"""

import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DESC_MAX = 1024
DESC_WARN = 150

DESC_RE = re.compile(r"^description:\s*(.*)$")
QUOTE_RE = re.compile(r"「[^」]*」|《[^》]*》|\"[^\"]*\"|“[^”]*”|‘[^’]*’")


def declared_deps(own_plugin: str | None) -> set[str]:
    """读被检插件 plugin.json 的 dependencies 插件名集合；读不到返回空集。"""
    if not own_plugin:
        return set()
    plugins_dir = find_plugins_dir()
    if not plugins_dir:
        return set()
    manifest = os.path.join(plugins_dir, own_plugin, ".claude-plugin", "plugin.json")
    try:
        import json  # noqa: PLC0415

        with open(manifest, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return set()
    deps = set()
    for item in data.get("dependencies", []) or []:
        if isinstance(item, str):
            deps.add(item.split("@", 1)[0])
        elif isinstance(item, dict) and item.get("name"):
            deps.add(str(item["name"]))
    return deps


def find_plugins_dir() -> str | None:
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


def _frontmatter_lines(path: str) -> list[str] | None:
    """只取文件开头的 frontmatter 块；不存在返回 None。"""
    try:
        with open(path, encoding="utf-8", errors="ignore") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return None
    if not lines or lines[0].strip() != "---":
        return None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return lines[1:idx]
    return None


def extract_description(path: str) -> str | None:
    """读 frontmatter 的 description 值（支持单行与折叠块）；缺失返回 None。"""
    fm = _frontmatter_lines(path)
    if fm is None:
        return None
    for idx, line in enumerate(fm):
        match = DESC_RE.match(line)
        if not match:
            continue
        value = match.group(1).strip()
        if value in {">", "|", ">-", "|-"}:
            parts = []
            j = idx + 1
            while j < len(fm) and (fm[j].startswith((" ", "\t")) or not fm[j].strip()):
                if fm[j].strip():
                    parts.append(fm[j].strip())
                j += 1
            value = " ".join(parts)
        return value.strip("\"'").strip() or None
    return None


ENTRY_RE = re.compile(r"(?<![\w/])/[a-z][a-z0-9-]*:[a-z][a-z0-9-]+(?![\w-])")
CROSS_RE = re.compile(r"(?<![\w/:-])([a-z][a-z0-9-]+):([a-z][a-z0-9-]+)(?![\w-])")


def plugin_names() -> set[str]:
    """本仓 plugins/ 下的插件名集合；本仓外返回空集。"""
    plugins_dir = find_plugins_dir()
    if not plugins_dir:
        return set()
    return {os.path.basename(path) for path in glob.glob(os.path.join(plugins_dir, "*")) if os.path.isdir(path)}


def component_index() -> tuple[set[str], set[str]]:
    """返回本仓插件名与 `插件:组件` 集合；本仓外返回空集。"""
    plugins_dir = find_plugins_dir()
    if not plugins_dir:
        return set(), set()
    root = os.path.dirname(plugins_dir)
    try:
        import xref  # noqa: PLC0415

        index = xref.build_index(root)
        return set(index["plugins"]), set(index["components"])
    except Exception:  # noqa: BLE001 - 索引失败按无索引处理，不误报
        return plugin_names(), set()


def self_plugin_name(path: str) -> str | None:
    """被检文件所属插件名；不在 plugins/ 或 external_plugins/ 下返回 None。"""
    parts = os.path.abspath(path).split(os.sep)
    for idx, part in enumerate(parts):
        if part in ("plugins", "external_plugins") and idx + 1 < len(parts):
            return parts[idx + 1]
    return None


def reference_hits(
    path: str,
    names: set[str],
    components: set[str],
    own_plugin: str | None,
    own_skill: str,
    deps: set[str] | None = None,
) -> list[tuple[int, str, str]]:
    """扫正文（代码块外）命令入口与跨 skill 引用，返回 (行号, 类型, token)。"""
    deps = deps or set()
    hits = []
    in_fence = False
    try:
        with open(path, encoding="utf-8", errors="ignore") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return []
    in_fm = bool(lines and lines[0].strip() == "---")
    for i, raw in enumerate(lines, 1):
        s = raw.strip()
        if in_fm:
            if i > 1 and s == "---":
                in_fm = False
            continue
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not s:
            continue
        s = QUOTE_RE.sub("", s)
        for m in ENTRY_RE.finditer(s):
            plugin, component = m.group(0)[1:].split(":", 1)
            if plugin not in names:
                continue
            key = f"{plugin}:{component}"
            if key not in components:
                hits.append((i, "missing-command", m.group(0)))
            elif plugin != own_plugin:
                hits.append((i, "command-entry", m.group(0)))
        for m in CROSS_RE.finditer(s):
            plugin, component = m.group(1), m.group(2)
            if plugin not in names:
                continue
            key = f"{plugin}:{component}"
            if plugin == own_plugin and component == own_skill:
                continue
            if key not in components:
                hits.append((i, "missing-skill", key))
            elif plugin != own_plugin and plugin not in deps:
                hits.append((i, "cross-skill", key))
    return hits


def check_skill(skill_dir: str, skill_name: str) -> tuple[list[str], list[str]]:
    """检查单个 skill 的 description 硬限与跨 skill 引用，返回 (errors, warnings)。"""
    skill_md = os.path.join(skill_dir, "SKILL.md")
    errors = []
    warnings = []
    desc = extract_description(skill_md)
    if desc is None:
        errors.append("缺少 description")
    elif len(desc) > DESC_MAX:
        errors.append(f"description {len(desc)} 字符（>官方硬限 {DESC_MAX}）")
    elif len(desc) > DESC_WARN:
        warnings.append(f"description {len(desc)} 字符（>团队提醒上限 {DESC_WARN}）")
    refs = sorted(glob.glob(os.path.join(skill_dir, "references", "**", "*.md"), recursive=True))
    names, components = component_index()
    own_plugin = self_plugin_name(skill_md)
    deps = declared_deps(own_plugin)
    if names:
        for md in [skill_md] + refs:
            for ln, kind, token in reference_hits(md, names, components, own_plugin, skill_name, deps):
                label = f"（{os.path.relpath(md)}:{ln}）"
                if kind == "missing-skill":
                    errors.append(f"跨 skill 引用「{token}」在本仓找不到对应组件{label}")
                elif kind == "missing-command":
                    errors.append(f"command 入口引用「{token}」在本仓找不到对应命令{label}")
                elif kind == "command-entry":
                    warnings.append(f"command 入口引用「{token}」{label}")
                else:
                    warnings.append(f"跨 skill 引用「{token}」{label}")
    if errors or warnings:
        print(f"{'[FAIL]' if errors else '[WARN]'} {skill_name}")
        for e in errors:
            print(f"    ERROR {e}")
        for w in warnings:
            print(f"    WARN  {w}")
    else:
        print(f"[PASS] {skill_name}")
    return errors, warnings


def collect_skill_dirs(plugins_dir: str) -> list[str]:
    """收集全部自研插件 skill 目录（有 SKILL.md 的目录；收录插件跳过）。"""
    dirs = []
    for d in sorted(os.listdir(plugins_dir)):
        if os.path.isfile(os.path.join(plugins_dir, d, "upstream.json")):
            continue
        dirs.extend(sorted(glob.glob(os.path.join(plugins_dir, d, "skills", "*"))))
    return [x for x in dirs if os.path.isfile(os.path.join(x, "SKILL.md"))]


def resolve_targets(args: list[str], plugins_dir: str | None) -> list[str]:
    """把命令行参数解析为 skill 目录列表；无参数时回全量。

    参数可以是 SKILL.md 文件、skill 目录（直含 SKILL.md）或其父目录（递归收集）。
    """
    if not args:
        if not plugins_dir:
            return []
        return collect_skill_dirs(plugins_dir)
    dirs = []
    for a in args:
        p = os.path.abspath(a)
        if os.path.isfile(p) and a.endswith("SKILL.md"):
            dirs.append(os.path.dirname(p))
        elif os.path.isfile(os.path.join(p, "SKILL.md")):
            dirs.append(p)
        elif os.path.isdir(p):
            found = [
                os.path.join(r, d)
                for r, ds, _ in os.walk(p)
                for d in ds
                if os.path.isfile(os.path.join(r, d, "SKILL.md"))
            ]
            if found:
                dirs.extend(sorted(set(found)))
            else:
                print(f"跳过（目录下无 SKILL.md）：{a}")
        else:
            print(f"跳过（非 skill 目录/SKILL.md）：{a}")
    return list(dict.fromkeys(dirs))


def main() -> int:
    """跑 description 硬限与跨 skill 引用检查；返回 0（无 ERROR）/ 1（有 ERROR）。"""
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return 0
    plugins_dir = find_plugins_dir()
    targets = resolve_targets(sys.argv[1:], plugins_dir)
    if not targets:
        print("未找到待检 skill（本仓外使用请传 SKILL.md 路径或 skill 目录）")
        return 1
    total_err = 0
    total_warn = 0
    for t in targets:
        errs, warns = check_skill(t, os.path.basename(t.rstrip("/")))
        total_err += len(errs)
        total_warn += len(warns)
    if total_err:
        print(f"\n[FAIL] {len(targets)} skill：{total_err} ERROR / {total_warn} WARN")
        return 1
    print(f"\n[PASS] {len(targets)} 个 skill 无 ERROR（{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
