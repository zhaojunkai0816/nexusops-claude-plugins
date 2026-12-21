#!/usr/bin/env python3
"""Inventory a project/plugin harness as JSON; inventory is evidence, not an audit conclusion."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

def inventory(root: Path) -> dict:
    def files(pattern: str):
        return sorted(p.relative_to(root).as_posix() for p in root.glob(pattern) if p.is_file())
    skills = sorted(p.parent.relative_to(root).as_posix() for p in (root/"skills").glob("*/SKILL.md")) if (root/"skills").exists() else []
    agents = files("agents/**/*.md")
    hooks = files("hooks/**/hooks.json")
    scripts = files("scripts/**/*")
    rules = files(".claude/rules/**/*.md")
    context = [p for p in files("**/CLAUDE.md") + files("**/AGENTS.md") if not any(x in p.split("/") for x in (".git","node_modules",".venv"))]
    return {"root":str(root.resolve()),"skills":skills,"agents":agents,"hook_configs":hooks,
            "scripts":scripts,"rules":rules,"context_files":sorted(set(context)),
            "counts":{"skills":len(skills),"agents":len(agents),"hook_configs":len(hooks),
                      "scripts":len(scripts),"rules":len(rules),"context_files":len(set(context))},
            "limitations":["Inventory does not prove host discovery, loading, invocation, or semantic quality.",
                           "Patterns are scoped to common Claude Code/project locations; extend for repository-specific conventions."]}

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root",nargs="?",type=Path,default=Path.cwd())
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    payload=json.dumps(inventory(args.project_root.resolve()),ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.write_text(payload,encoding="utf-8")
    else: print(payload,end="")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
