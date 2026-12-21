#!/usr/bin/env python3
"""Inventory plugin components and supporting files as JSON."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def inventory(root: Path) -> dict:
    skills = sorted(p.parent.relative_to(root).as_posix() for p in (root / "skills").glob("*/SKILL.md")) if (root / "skills").exists() else []
    agents = sorted(p.relative_to(root).as_posix() for p in (root / "agents").rglob("*.md")) if (root / "agents").exists() else []
    hooks = sorted(p.relative_to(root).as_posix() for p in (root / "hooks").rglob("hooks.json")) if (root / "hooks").exists() else []
    scripts = sorted(p.relative_to(root).as_posix() for p in (root / "scripts").rglob("*") if p.is_file()) if (root / "scripts").exists() else []
    return {"plugin_root": str(root.resolve()), "manifest": (root / ".claude-plugin/plugin.json").is_file(),
            "skills": skills, "agents": agents, "hooks": hooks, "scripts": scripts,
            "counts": {"skills": len(skills), "agents": len(agents), "hooks": len(hooks), "scripts": len(scripts)}}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(inventory(args.root.resolve()), ensure_ascii=False, indent=2) + "\n"
    if args.output: args.output.write_text(data, encoding="utf-8")
    else: print(data, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
