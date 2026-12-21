#!/usr/bin/env python3
"""盘点插件资产和静态关系线索；绝不据此推断运行时接线。"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

FM = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
REF = re.compile(r"`(references/[A-Za-z0-9_./-]+)`")
SKILL_MENTION = re.compile(r"`([a-z][a-z0-9-]*:[a-z][a-z0-9-]*)`|`(better-[a-z-]+)`")

def component(path: Path, root: Path, kind: str) -> dict:
    raw = path.read_text(encoding="utf-8")
    match = FM.match(raw)
    front = match.group(1) if match else ""
    def field(name):
        m = re.search(rf"^{re.escape(name)}:\s*(.*)$", front, re.M)
        return m.group(1).strip().strip('"').strip("'") if m else None
    refs = sorted(set(REF.findall(raw)))
    return {"path": path.relative_to(root).as_posix(), "type": kind,
            "name": field("name") or (path.stem if kind == "command" else None),
            "description": field("description"),
            "references": refs, "skill_mentions": sorted({a or b for a,b in SKILL_MENTION.findall(raw)})}

def inventory(root: Path) -> dict:
    skills = [component(p, root, "skill") for p in sorted((root/"skills").glob("*/SKILL.md"))] if (root/"skills").exists() else []
    agents = [component(p, root, "agent") for p in sorted((root/"agents").rglob("*.md"))] if (root/"agents").exists() else []
    commands = [component(p, root, "command") for p in sorted((root/"commands").rglob("*.md"))] if (root/"commands").exists() else []
    hooks = sorted(p.relative_to(root).as_posix() for p in (root/"hooks").rglob("hooks.json")) if (root/"hooks").exists() else []
    scripts = sorted(p.relative_to(root).as_posix() for p in (root/"scripts").rglob("*.py")) if (root/"scripts").exists() else []
    references = sorted(p.relative_to(root).as_posix() for p in (root/"skills").rglob("references/*.md")) if (root/"skills").exists() else []
    return {"plugin_root": str(root.resolve()), "manifest_exists": (root/".claude-plugin/plugin.json").is_file(),
            "commands": commands, "skills": skills, "agents": agents, "hook_configs": hooks, "scripts": scripts,
            "references": references,
            "counts": {"commands":len(commands),"skills":len(skills),"agents":len(agents),
                       "hook_configs":len(hooks),"scripts":len(scripts),"references":len(references)},
            "relationship_candidates": {"skill_mentions_are_text_only": True,
              "note":"文字提及和 Markdown 引用不能证明调用、预加载、注册或运行时加载。"}}

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin_root",nargs="?",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    payload=json.dumps(inventory(args.plugin_root.resolve()),ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.write_text(payload,encoding="utf-8")
    else: print(payload,end="")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
