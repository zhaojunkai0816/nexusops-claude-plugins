#!/usr/bin/env python3
"""以 JSON 盘点项目/插件 Harness；清单是证据，不是审计结论。"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

def inventory(root: Path) -> dict:
    def files(pattern: str):
        return sorted(p.relative_to(root).as_posix() for p in root.glob(pattern) if p.is_file())
    skills = sorted(p.parent.relative_to(root).as_posix() for p in (root/"skills").glob("*/SKILL.md")) if (root/"skills").exists() else []
    commands = files("commands/**/*.md")
    agents = files("agents/**/*.md")
    hooks = files("hooks/**/hooks.json")
    scripts = files("scripts/**/*")
    rules = files(".claude/rules/**/*.md")
    context = [p for p in files("**/CLAUDE.md") + files("**/AGENTS.md") if not any(x in p.split("/") for x in (".git","node_modules",".venv"))]
    return {"root":str(root.resolve()),"commands":commands,"skills":skills,"agents":agents,"hook_configs":hooks,
            "scripts":scripts,"rules":rules,"context_files":sorted(set(context)),
            "counts":{"commands":len(commands),"skills":len(skills),"agents":len(agents),"hook_configs":len(hooks),
                      "scripts":len(scripts),"rules":len(rules),"context_files":len(set(context))},
            "limitations":["资产盘点不能证明宿主发现、加载、调用或语义质量。",
                           "当前模式覆盖常见 Claude Code/项目路径；仓库存在专属约定时应扩展。"]}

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
