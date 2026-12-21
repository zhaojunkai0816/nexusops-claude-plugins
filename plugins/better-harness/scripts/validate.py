#!/usr/bin/env python3
"""Validate plugin JSON, required frontmatter, and local Markdown references."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--marketplace-root", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    root, market = args.root.resolve(), args.marketplace_root.resolve()
    errors: list[str] = []

    def read_json(path: Path):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            errors.append(f"{path}: missing")
        except json.JSONDecodeError as exc:
            errors.append(f"{path}: invalid JSON line {exc.lineno}: {exc.msg}")
        return {}

    manifest = read_json(root / ".claude-plugin/plugin.json")
    catalog = read_json(market / ".claude-plugin/marketplace.json")
    name = manifest.get("name")
    if not isinstance(name, str) or not name: errors.append("plugin.json: name is required")
    if not isinstance(manifest.get("version"), str): errors.append("plugin.json: version is required")
    if not isinstance(manifest.get("description"), str) or not manifest.get("description"): errors.append("plugin.json: description is required")
    if not isinstance(catalog.get("owner"), dict) or not catalog["owner"].get("name"): errors.append("marketplace.json: owner.name is required")
    entries = catalog.get("plugins", [])
    matches = [x for x in entries if isinstance(x, dict) and x.get("name") == name]
    if len(matches) != 1: errors.append(f"marketplace.json: expected exactly one entry for {name!r}")
    elif matches[0].get("source") != "./plugins/better-harness": errors.append("marketplace source must be ./plugins/better-harness")

    md_files = sorted(root.glob("skills/*/SKILL.md")) + sorted((root / "agents").glob("*.md"))
    for path in md_files:
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
        rel = path.relative_to(root)
        if not match:
            errors.append(f"{rel}: missing YAML frontmatter")
            continue
        keys = set(re.findall(r"^([A-Za-z][A-Za-z0-9_-]*):", match.group(1), re.M))
        for key in ("name", "description"):
            if key not in keys: errors.append(f"{rel}: missing frontmatter key {key}")

    for path in sorted(root.glob("skills/**/*.md")) + sorted((root / "agents").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        refs = set(re.findall(r"`(references/[A-Za-z0-9_./-]+)`", text))
        for ref in refs:
            target = (path.parent / ref).resolve()
            try: target.relative_to(root)
            except ValueError:
                errors.append(f"{path.relative_to(root)}: reference escapes plugin root: {ref}")
                continue
            if not target.is_file(): errors.append(f"{path.relative_to(root)}: missing reference {ref}")

    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors), file=sys.stderr)
        return 1
    print(f"OK: manifest, marketplace entry, frontmatter, and references ({len(md_files)} component files)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
