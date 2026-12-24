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
    """盘点项目级 Harness 资产并返回结构化清单。"""
    skill_files = _files(root, ("skills/**/SKILL.md", ".claude/skills/**/SKILL.md"))
    skills = sorted(str(Path(path).parent) for path in skill_files)
    commands = _files(root, ("commands/**/*.md", ".claude/commands/**/*.md"))
    agents = _files(root, ("agents/**/*.md", ".claude/agents/**/*.md"))
    hook_files = _files(root, ("hooks/**/hooks.json", ".claude/hooks/hooks.json"))
    settings_files = _files(root, (".claude/settings.json", ".claude/settings.local.json"))
    for relative in settings_files:
        try:
            settings = json.loads((root / relative).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(settings, dict) and "hooks" in settings:
            hook_files.append(relative)
    hooks = sorted(set(hook_files))
    scripts = _files(root, ("scripts/**/*", ".claude/scripts/**/*"))
    rules = _files(root, (".claude/rules/**/*.md",))
    context = _files(root, ("**/CLAUDE.md", "**/AGENTS.md"))
    return {
        "root": str(root.resolve()),
        "commands": commands,
        "skills": skills,
        "agents": agents,
        "hook_configs": hooks,
        "settings_files": settings_files,
        "scripts": scripts,
        "rules": rules,
        "context_files": context,
        "counts": {
            "commands": len(commands),
            "skills": len(skills),
            "agents": len(agents),
            "hook_configs": len(hooks),
            "settings_files": len(settings_files),
            "scripts": len(scripts),
            "rules": len(rules),
            "context_files": len(context),
        },
        "limitations": [
            "资产盘点不能证明宿主发现、加载、调用或语义质量。",
            "同时覆盖 Claude Code 常见的 .claude/ 路径和历史根目录布局；项目存在自定义目录时应显式扩展。",
            "项目 settings.json 仅在实际包含 hooks 字段时计入 Hook 配置；其他设置文件单独列出。",
        ],
    }


def main() -> int:
    """盘点项目资产并输出 JSON 结果。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.project_root.is_dir():
        print(f"错误：项目根目录不存在：{args.project_root}")
        return 1
    payload = json.dumps(inventory(args.project_root.resolve()), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
