#!/usr/bin/env python3
"""盘点项目级 Harness 资产；清单是证据，不是审计结论。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

EXCLUDED_DIRS = {".git", "node_modules", ".venv", "__pycache__"}


def _included(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    return not any(part in EXCLUDED_DIRS for part in relative.parts) and path.suffix != ".pyc"


def _files(root: Path, patterns: tuple[str, ...]) -> list[str]:
    found = set()
    for pattern in patterns:
        for path in root.glob(pattern):
            if path.is_file() and _included(path, root):
                found.add(path.relative_to(root).as_posix())
    return sorted(found)


def inventory(root: Path) -> dict:
    skill_files = _files(root, ("skills/**/SKILL.md", ".claude/skills/**/SKILL.md"))
    skills = sorted(str(Path(path).parent) for path in skill_files)
    commands = _files(root, ("commands/**/*.md", ".claude/commands/**/*.md"))
    agents = _files(root, ("agents/**/*.md", ".claude/agents/**/*.md"))
    hooks = _files(root, (
        "hooks/**/hooks.json",
        ".claude/hooks/hooks.json",
        ".claude/settings.json",
        ".claude/settings.local.json",
    ))
    scripts = _files(root, ("scripts/**/*", ".claude/scripts/**/*"))
    rules = _files(root, (".claude/rules/**/*.md",))
    context = _files(root, ("**/CLAUDE.md", "**/AGENTS.md"))
    return {
        "root": str(root.resolve()),
        "commands": commands,
        "skills": skills,
        "agents": agents,
        "hook_configs": hooks,
        "scripts": scripts,
        "rules": rules,
        "context_files": context,
        "counts": {
            "commands": len(commands),
            "skills": len(skills),
            "agents": len(agents),
            "hook_configs": len(hooks),
            "scripts": len(scripts),
            "rules": len(rules),
            "context_files": len(context),
        },
        "limitations": [
            "资产盘点不能证明宿主发现、加载、调用或语义质量。",
            "同时覆盖 Claude Code 常见的 .claude/ 路径和历史根目录布局；项目存在自定义目录时应显式扩展。",
            "settings.json 只作为 Hook 配置候选记录；仍需检查其中是否包含 hooks 配置。",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = json.dumps(inventory(args.project_root.resolve()), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
