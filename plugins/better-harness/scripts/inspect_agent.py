#!/usr/bin/env python3
"""Inspect Agent markdown frontmatter and report configuration signals as JSON."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)

def candidates(target: Path):
    if target.is_file():
        yield target
    elif target.is_dir():
        yield from sorted(target.rglob("*.md"))

def parse_frontmatter(text: str) -> tuple[dict, list[str]]:
    match = FRONTMATTER.match(text)
    if not match:
        return {}, ["missing frontmatter"]
    fields: dict[str, object] = {}
    errors: list[str] = []
    current_list: str | None = None
    for number, line in enumerate(match.group(1).splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")) and current_list:
            item = line.strip()
            if item.startswith("- "):
                fields.setdefault(current_list, [])
                if isinstance(fields[current_list], list):
                    fields[current_list].append(item[2:].strip().strip('"').strip("'"))
            continue
        current_list = None
        if ":" not in line:
            errors.append(f"frontmatter line {number}: unsupported syntax")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key in fields:
            errors.append(f"frontmatter line {number}: duplicate key {key}")
        if not value:
            fields[key] = []
            current_list = key
        else:
            fields[key] = value.strip('"').strip("'")
    return fields, errors

def inspect(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    fields, errors = parse_frontmatter(raw)
    return {
        "path": str(path),
        "name": fields.get("name"),
        "description": fields.get("description"),
        "tools": fields.get("tools", []),
        "disallowedTools": fields.get("disallowedTools", []),
        "skills": fields.get("skills", []),
        "model": fields.get("model"),
        "maxTurns": fields.get("maxTurns"),
        "body_chars": len(raw[FRONTMATTER.match(raw).end():]) if FRONTMATTER.match(raw) else len(raw),
        "frontmatter_errors": errors,
        "signals": {
            "claims_read_only": bool(re.search(r"read[- ]only|只读", raw, re.I)),
            "declares_write_tools": bool(re.search(r"\b(Edit|Write|NotebookEdit)\b", str(fields.get("tools", [])))),
            "declares_shell_tool": bool(re.search(r"\b(Bash|PowerShell)\b", str(fields.get("tools", [])))),
        },
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Agent .md file or directory")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    paths = list(candidates(args.target))
    result = {"files": [inspect(p) for p in paths], "count": len(paths),
              "limitations": ["Static inspection only; does not prove host discovery, effective permissions, Skill preload, or runtime behavior."]}
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
