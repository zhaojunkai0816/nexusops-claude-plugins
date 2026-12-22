#!/usr/bin/env python3
"""验证插件清单、组件 frontmatter 和插件内 Markdown 本地引用。

Marketplace 条目按 --root 相对 --marketplace-root 推导 source，并校验 name / version /
description 与 plugin.json 逐字一致。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

FM = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
RESOURCE = re.compile(r"`((?:\.\.?/)?(?:references|scripts|assets)/[A-Za-z0-9_./% -]+)`")
# 避免从更长的相对链接路径中截取 references/ 或 scripts/ 的尾部。
BARE_RESOURCE = re.compile(r"(?<![A-Za-z0-9_./-])((?:references|scripts|assets)/[A-Za-z0-9_./%-]*\.[A-Za-z0-9]+)")
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))")
REFERENCE_LINK = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?")
FENCED_BLOCK = re.compile(r"(?ms)^ {0,3}(`{3}|~~~).*?^ {0,3}\1[ \t]*$")


def read_json(path: Path, errors: list[str]):
    """读取 JSON 文件并把解析错误写入 errors。"""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path}：文件不存在")
    except json.JSONDecodeError as exc:
        errors.append(f"{path}：JSON 无效，位于第 {exc.lineno} 行：{exc.msg}")
    return {}


def _local_targets(markdown: str):
    """提取 Markdown 链接和明确声明的本地资源路径。"""
    for match in RESOURCE.findall(markdown):
        yield match.strip()
    for match in BARE_RESOURCE.findall(markdown):
        yield match.rstrip(".,;:!?)]}")
    prose = FENCED_BLOCK.sub("", markdown)
    for match in INLINE_LINK.finditer(prose):
        yield (match.group(1) or match.group(2) or "").strip()
    for match in REFERENCE_LINK.finditer(prose):
        yield match.group(1).strip()


def _validate_local_target(
    raw_target: str,
    source: Path,
    allowed_roots: tuple[Path, ...],
    rel: Path,
    errors: list[str],
):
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
    if not any(_is_relative_to(candidate, allowed) for allowed in allowed_roots):
        errors.append(f"{rel}：本地引用超出允许的根目录：{raw_target}")
        return
    if not (candidate.is_file() or candidate.is_dir()):
        errors.append(f"{rel}：本地引用不存在：{raw_target}")


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def validate(root: Path, market: Path) -> list[str]:
    """校验插件清单、Marketplace 条目、组件 frontmatter 与 Markdown 本地引用。"""
    errors = []
    root = root.resolve()
    market = market.resolve()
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
        entry = matching[0]
        source_dir = entry.get("source")
        try:
            expected_source = "./" + root.relative_to(market).as_posix()
        except ValueError:
            expected_source = source_dir
        if source_dir != expected_source:
            errors.append(f"Marketplace source 必须为 {expected_source}")
        elif not (market / source_dir).is_dir():
            errors.append(f"Marketplace source 目录不存在：{source_dir}")
        for field in ("version", "description"):
            if entry.get(field) != manifest.get(field):
                errors.append(f"marketplace.json：插件条目 {field} 与 plugin.json 不一致")

    components: list[tuple[Path, str]] = []
    for base in (root / "skills", root / "agents", root / "commands"):
        if not base.exists():
            continue
        if base.name == "skills":
            components.extend((p, "skill") for p in sorted(base.rglob("SKILL.md")))
        elif base.name == "agents":
            components.extend((p, "agent") for p in sorted(base.rglob("*.md")))
        else:
            components.extend((p, "command") for p in sorted(base.rglob("*.md")))

    for path, kind in components:
        raw = path.read_text(encoding="utf-8")
        rel = path.relative_to(root)
        match = FM.match(raw)
        if not match:
            errors.append(f"{rel}：缺少 YAML frontmatter")
            continue
        keys = re.findall(r"^([A-Za-z][A-Za-z0-9_-]*):", match.group(1), re.M)
        required = ("description",) if kind == "command" else ("name", "description")
        for key in required:
            if key not in keys:
                errors.append(f"{rel}：frontmatter 缺少字段 {key}")
        duplicates = sorted({key for key in keys if keys.count(key) > 1})
        for key in duplicates:
            errors.append(f"{rel}：frontmatter 字段重复：{key}")

    # References、docs、README 同样属于插件交付内容，所有本地引用都必须留在插件根目录内。
    for path in sorted(root.rglob("*.md")):
        if not path.is_file():
            continue
        raw = path.read_text(encoding="utf-8")
        rel = path.relative_to(root)
        allowed_roots = (root,)
        for target in set(_local_targets(raw)):
            _validate_local_target(target, path, allowed_roots, rel, errors)

    return errors


def main() -> int:
    """运行插件校验并返回退出码。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--marketplace-root",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help="仓库根（含 .claude-plugin/marketplace.json）",
    )
    args = parser.parse_args()
    errors = validate(args.root, args.marketplace_root)
    if errors:
        print("\n".join("错误： " + error for error in errors), file=sys.stderr)
        return 1
    print("通过：插件清单、Marketplace 条目、组件 frontmatter 和全部 Markdown 本地引用均通过检查")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
