#!/usr/bin/env python3
"""验证插件清单、组件 frontmatter 和本地引用。"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

FM = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
RESOURCE = re.compile(r"\x60((?:\.\.?/)?(?:references|scripts|assets)/[A-Za-z0-9_./% -]+)\x60")
BARE_RESOURCE = re.compile(r"(?<![A-Za-z0-9_.-])((?:references|scripts|assets)/[A-Za-z0-9_./%-]+)")
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))")
REFERENCE_LINK = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?")
FENCED_BLOCK = re.compile(r"(?ms)^ {0,3}(\x60{3}|~~~).*?^ {0,3}\1[ \t]*$")


def read_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path}: missing")
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: invalid JSON line {exc.lineno}: {exc.msg}")
    return {}


def _local_targets(markdown: str):
    """Yield local resource paths from code, inline code, and Markdown links."""
    for match in RESOURCE.findall(markdown):
        yield match.strip()
    for match in BARE_RESOURCE.findall(markdown):
        yield match.rstrip(".,;:!?)]}")
    prose = FENCED_BLOCK.sub("", markdown)
    for match in INLINE_LINK.finditer(prose):
        yield (match.group(1) or match.group(2) or "").strip()
    for match in REFERENCE_LINK.finditer(prose):
        yield match.group(1).strip()


def _validate_local_target(raw_target: str, source: Path, root: Path, rel: Path, errors: list[str]):
    target = raw_target.strip().strip("<>")
    if not target or target.startswith("#"):
        return
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return
    path_part = unquote(parsed.path)
    if not path_part:
        return
    candidate = (source.parent / path_part).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        errors.append(f"{rel}: local reference escapes plugin root: {raw_target}")
        return
    if not candidate.is_file():
        errors.append(f"{rel}: missing local reference {raw_target}")


def validate(root: Path, market: Path) -> list[str]:
    errors = []
    manifest = read_json(root / ".claude-plugin/plugin.json", errors)
    catalog = read_json(market / ".claude-plugin/marketplace.json", errors)
    if not isinstance(manifest, dict):
        errors.append("plugin.json：顶层值必须是对象")
        manifest = {}
    if not isinstance(catalog, dict):
        errors.append("marketplace.json：顶层值必须是对象")
        catalog = {}

    name = manifest.get("name")
    for key in ("name", "version", "description"):
        if not isinstance(manifest.get(key), str) or not manifest.get(key):
            errors.append(f"plugin.json：必须提供 {key}")

    owner = catalog.get("owner")
    if not isinstance(owner, dict) or not owner.get("name"):
        errors.append("marketplace.json：必须提供 owner.name")
    entries = catalog.get("plugins")
    if not isinstance(entries, list):
        errors.append("marketplace.json：plugins 必须是数组")
        entries = []
    matching = [item for item in entries if isinstance(item, dict) and item.get("name") == name]
    if len(matching) != 1:
        errors.append(f"marketplace.json：应当且只能有一个名称为 {name!r} 的插件条目")
    else:
        source_dir = matching[0].get("source")
        if source_dir != "./plugins/better-harness":
            errors.append("Marketplace source 必须为 ./plugins/better-harness")
        elif not (market / source_dir).is_dir():
            errors.append(f"Marketplace source 目录不存在：{source_dir}")

    components = []
    for base in (root / "skills", root / "agents"):
        if base.exists():
            pattern = "SKILL.md" if base.name == "skills" else "*.md"
            components.extend(sorted(base.rglob(pattern)))

    resolved_root = root.resolve()
    for path in components:
        raw = path.read_text(encoding="utf-8")
        rel = path.relative_to(root)
        match = FM.match(raw)
        if not match:
            errors.append(f"{rel}: missing YAML frontmatter")
            continue
        keys = re.findall(r"^([A-Za-z][A-Za-z0-9_-]*):", match.group(1), re.M)
        for key in ("name", "description"):
            if key not in keys:
                errors.append(f"{rel}: missing frontmatter key {key}")
        duplicates = sorted({key for key in keys if keys.count(key) > 1})
        for key in duplicates:
            errors.append(f"{rel}: duplicate frontmatter key {key}")

        for target in set(_local_targets(raw)):
            _validate_local_target(target, path, resolved_root, rel, errors)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--marketplace-root", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    errors = validate(args.root.resolve(), args.marketplace_root.resolve())
    if errors:
        print("\n".join("错误： " + error for error in errors), file=sys.stderr)
        return 1
    print("通过：插件清单、Marketplace 条目、组件 frontmatter 和本地引用均通过检查")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
