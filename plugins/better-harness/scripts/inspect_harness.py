#!/usr/bin/env python3
"""盘点插件资产和静态关系线索；绝不据此推断运行时接线。"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

EXCLUDED_DIRS = {".git", "node_modules", ".venv", "__pycache__"}
BACKTICK = chr(96)
FM = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
REF = re.compile(BACKTICK + r"(references/[A-Za-z0-9_./-]+)" + BACKTICK)
SKILL_MENTION = re.compile(
    BACKTICK + r"([a-z][a-z0-9-]*:[a-z][a-z0-9-]*)" + BACKTICK + "|" + BACKTICK + r"(better-[a-z-]+)" + BACKTICK
)


def _source_file(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    return path.is_file() and path.suffix != ".pyc" and not any(part in EXCLUDED_DIRS for part in relative.parts)


def _files_under(root: Path, directory: str, pattern: str = "*") -> list[str]:
    base = root / directory
    if not base.exists():
        return []
    return sorted(path.relative_to(root).as_posix() for path in base.rglob(pattern) if _source_file(path, root))


def component(path: Path, root: Path, kind: str) -> dict:
    """提取单个插件组件的静态元数据与引用线索。"""
    raw = path.read_text(encoding="utf-8")
    match = FM.match(raw)
    front = match.group(1) if match else ""

    def field(name):
        found = re.search(rf"^{re.escape(name)}:\s*(.*)$", front, re.M)
        return found.group(1).strip().strip('"').strip("'") if found else None

    refs = sorted(set(REF.findall(raw)))
    return {
        "path": path.relative_to(root).as_posix(),
        "type": kind,
        "name": field("name") or (path.stem if kind == "command" else None),
        "description": field("description"),
        "references": refs,
        "skill_mentions": sorted({a or b for a, b in SKILL_MENTION.findall(raw)}),
    }


def inventory(root: Path) -> dict:
    """盘点插件根目录下的组件、资源与集成配置。"""
    skills = (
        [component(p, root, "skill") for p in sorted((root / "skills").glob("*/SKILL.md"))]
        if (root / "skills").exists()
        else []
    )
    agents = (
        [component(p, root, "agent") for p in sorted((root / "agents").rglob("*.md"))]
        if (root / "agents").exists()
        else []
    )
    commands = (
        [component(p, root, "command") for p in sorted((root / "commands").rglob("*.md"))]
        if (root / "commands").exists()
        else []
    )
    hooks = (
        sorted(p.relative_to(root).as_posix() for p in (root / "hooks").rglob("hooks.json"))
        if (root / "hooks").exists()
        else []
    )
    scripts = _files_under(root, "scripts")
    references = (
        sorted(p.relative_to(root).as_posix() for p in (root / "skills").rglob("references/*.md"))
        if (root / "skills").exists()
        else []
    )
    docs = _files_under(root, "docs", "*.md")
    tests = set(_files_under(root, "tests"))
    scripts_dir = root / "scripts"
    if scripts_dir.exists():
        tests.update(p.relative_to(root).as_posix() for p in scripts_dir.rglob("test_*.py") if _source_file(p, root))
    tests = sorted(tests)
    integration_configs = sorted(
        p.relative_to(root).as_posix()
        for pattern in (".mcp.json", ".lsp.json", "mcp.json", "lsp.json")
        for p in root.rglob(pattern)
        if _source_file(p, root)
    )
    return {
        "plugin_root": str(root.resolve()),
        "manifest_exists": (root / ".claude-plugin/plugin.json").is_file(),
        "commands": commands,
        "skills": skills,
        "agents": agents,
        "hook_configs": hooks,
        "scripts": scripts,
        "references": references,
        "docs": docs,
        "tests": tests,
        "integration_configs": integration_configs,
        "counts": {
            "commands": len(commands),
            "skills": len(skills),
            "agents": len(agents),
            "hook_configs": len(hooks),
            "scripts": len(scripts),
            "references": len(references),
            "docs": len(docs),
            "tests": len(tests),
            "integration_configs": len(integration_configs),
        },
        "relationship_candidates": {
            "skill_mentions_are_text_only": True,
            "note": "文字提及和 Markdown 引用不能证明调用、预加载、注册或运行时加载。",
        },
        "limitations": [
            "资产盘点不能证明宿主发现、加载、调用或语义质量。",
            "只统计插件根 skills、agents、commands、docs 与 skills 下的 references。",
        ],
    }


def main() -> int:
    """盘点插件资产并输出 JSON 结果。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin_root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.plugin_root.is_dir():
        print(f"错误：插件根目录不存在：{args.plugin_root}")
        return 1
    payload = json.dumps(inventory(args.plugin_root.resolve()), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
