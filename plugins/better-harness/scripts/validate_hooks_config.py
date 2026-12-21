#!/usr/bin/env python3
"""Conservative structural checks for Claude Code hooks JSON; does not validate host semantics."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

def validate(path: Path) -> list[str]:
    errors=[]
    try:
        data=json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"{path}: file not found"]
    except json.JSONDecodeError as exc:
        return [f"{path}: invalid JSON at line {exc.lineno}: {exc.msg}"]
    hooks=data.get("hooks") if isinstance(data,dict) else None
    if not isinstance(hooks,dict):
        return [f"{path}: top-level hooks must be an object"]
    for event, groups in hooks.items():
        if not isinstance(event,str) or not event:
            errors.append(f"{path}: event names must be non-empty strings")
        if not isinstance(groups,list):
            errors.append(f"{path}: {event}: event value must be an array")
            continue
        for gi,group in enumerate(groups):
            label=f"{event}[{gi}]"
            if not isinstance(group,dict):
                errors.append(f"{path}: {label}: matcher group must be an object"); continue
            if "matcher" in group and not isinstance(group["matcher"],str):
                errors.append(f"{path}: {label}: matcher must be a string")
            handlers=group.get("hooks")
            if not isinstance(handlers,list) or not handlers:
                errors.append(f"{path}: {label}: hooks must be a non-empty array"); continue
            for hi,handler in enumerate(handlers):
                hlabel=f"{label}.hooks[{hi}]"
                if not isinstance(handler,dict):
                    errors.append(f"{path}: {hlabel}: handler must be an object"); continue
                if handler.get("type") not in {"command","prompt","agent","http","mcp_tool"}:
                    errors.append(f"{path}: {hlabel}: unsupported or missing handler type")
                if "timeout" in handler and (not isinstance(handler["timeout"],int) or handler["timeout"]<=0):
                    errors.append(f"{path}: {hlabel}: timeout must be a positive integer")
                for field in ("command","prompt","url","tool_name"):
                    if field in handler and not isinstance(handler[field],str):
                        errors.append(f"{path}: {hlabel}: {field} must be a string")
    return errors

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path)
    args=parser.parse_args()
    errors=validate(args.config)
    if errors:
        print("\n".join("ERROR: "+e for e in errors),file=sys.stderr)
        return 1
    print(f"OK: {args.config} has a structurally plausible hooks object; event and runtime semantics remain unverified")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
