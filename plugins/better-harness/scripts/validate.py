#!/usr/bin/env python3
"""检查插件内 Markdown 的本地引用是否存在，且留在插件根目录内。

只查本地资源路径与 Markdown 链接；围栏代码块和行内代码里的示例不参与检查。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

RESOURCE = re.compile(r"`((?:\.\.?/)?(?:references|scripts|assets)/[A-Za-z0-9_./% -]+)`")
# 避免从更长的相对链接路径中截取 references/ 或 scripts/ 的尾部。
BARE_RESOURCE = re.compile(r"(?<![A-Za-z0-9_./-])((?:references|scripts|assets)/[A-Za-z0-9_./%-]*\.[A-Za-z0-9]+)")
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))")
REFERENCE_LINK = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?")
FENCED_BLOCK = re.compile(r"(?ms)^ {0,3}(`{3}|~~~).*?^ {0,3}\1[ \t]*$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")


def _local_targets(markdown: str):
    """提取 Markdown 链接和明确声明的本地资源路径；围栏代码块与行内代码里的示例不参与检查。"""
    prose = FENCED_BLOCK.sub("", markdown)
    code_prose = INLINE_CODE.sub("", prose)
    targets = [match.strip() for match in RESOURCE.findall(prose)]
    targets.extend(match.rstrip(".,;:!?)]}") for match in BARE_RESOURCE.findall(code_prose))
    for match in INLINE_LINK.finditer(code_prose):
        targets.append((match.group(1) or match.group(2) or "").strip())
    for match in REFERENCE_LINK.finditer(code_prose):
        targets.append(match.group(1).strip())
    seen: set[str] = set()
    for target in targets:
        if target not in seen:
            seen.add(target)
            yield target


def _validate_local_target(
    raw_target: str,
    source: Path,
    root: Path,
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
    if not _is_relative_to(candidate, root):
        errors.append(f"{rel}：本地引用超出插件根目录：{raw_target}")
        return
    if not (candidate.is_file() or candidate.is_dir()):
        errors.append(f"{rel}：本地引用不存在：{raw_target}")


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def validate(root: Path) -> list[str]:
    """校验插件根下所有 Markdown 的本地引用，返回错误列表。"""
    errors: list[str] = []
    root = root.resolve()
    for path in sorted(root.rglob("*.md")):
        if not path.is_file():
            continue
        raw = path.read_text(encoding="utf-8")
        rel = path.relative_to(root)
        for target in _local_targets(raw):
            _validate_local_target(target, path, root, rel, errors)
    return errors


def main() -> int:
    """运行本地引用检查并返回退出码。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = validate(args.root)
    if errors:
        print("\n".join("错误： " + error for error in errors), file=sys.stderr)
        return 1
    print("通过：插件内全部 Markdown 本地引用均存在且未越出插件根目录")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
