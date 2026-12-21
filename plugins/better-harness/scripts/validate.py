#!/usr/bin/env python3
"""Validate plugin manifests, component frontmatter, and local references."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

FM=re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)",re.S)
REF=re.compile(r"`(references/[A-Za-z0-9_./-]+)`")

def read_json(path:Path,errors:list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path}: missing")
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: invalid JSON line {exc.lineno}: {exc.msg}")
    return {}

def validate(root:Path,market:Path)->list[str]:
    errors=[]
    manifest=read_json(root/".claude-plugin/plugin.json",errors)
    catalog=read_json(market/".claude-plugin/marketplace.json",errors)
    if not isinstance(manifest,dict):
        errors.append("plugin.json: top-level value must be an object")
        manifest={}
    if not isinstance(catalog,dict):
        errors.append("marketplace.json: top-level value must be an object")
        catalog={}
    name=manifest.get("name")
    for key in ("name","version","description"):
        if not isinstance(manifest.get(key),str) or not manifest.get(key):
            errors.append(f"plugin.json: {key} is required")
    owner=catalog.get("owner")
    if not isinstance(owner,dict) or not owner.get("name"):
        errors.append("marketplace.json: owner.name is required")
    entries=catalog.get("plugins")
    if not isinstance(entries,list):
        errors.append("marketplace.json: plugins must be an array")
        entries=[]
    matching=[x for x in entries if isinstance(x,dict) and x.get("name")==name]
    if len(matching)!=1:
        errors.append(f"marketplace.json: expected exactly one entry for {name!r}")
    else:
        source=matching[0].get("source")
        if source!="./plugins/better-harness":
            errors.append("marketplace source must be ./plugins/better-harness")
        elif not (market/source).is_dir():
            errors.append(f"marketplace source directory does not exist: {source}")

    components=[]
    for base in (root/"skills",root/"agents"):
        if base.exists():
            components.extend(sorted(base.rglob("SKILL.md" if base.name=="skills" else "*.md")))
    for path in components:
        raw=path.read_text(encoding="utf-8")
        match=FM.match(raw)
        rel=path.relative_to(root)
        if not match:
            errors.append(f"{rel}: missing YAML frontmatter")
            continue
        keys=re.findall(r"^([A-Za-z][A-Za-z0-9_-]*):",match.group(1),re.M)
        for key in ("name","description"):
            if key not in keys:
                errors.append(f"{rel}: missing frontmatter key {key}")
        duplicates=sorted({key for key in keys if keys.count(key)>1})
        for key in duplicates:
            errors.append(f"{rel}: duplicate frontmatter key {key}")
        for ref in set(REF.findall(raw)):
            target=(path.parent/ref).resolve()
            try:
                target.relative_to(root)
            except ValueError:
                errors.append(f"{rel}: reference escapes plugin root: {ref}")
                continue
            if not target.is_file():
                errors.append(f"{rel}: missing reference {ref}")
    return errors

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--marketplace-root",type=Path,default=Path(__file__).resolve().parents[3])
    args=parser.parse_args()
    errors=validate(args.root.resolve(),args.marketplace_root.resolve())
    if errors:
        print("\n".join("ERROR: "+error for error in errors),file=sys.stderr)
        return 1
    print("OK: plugin manifest, marketplace entry, component frontmatter, and local references")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
