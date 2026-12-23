#!/usr/bin/env python3
"""检查 Agent Markdown frontmatter，并输出结构化配置特征。"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)


def candidates(target: Path):
    """枚举待检查的 Agent Markdown 文件。"""
    if target.is_file():
        yield target
    elif target.is_dir():
        yield from sorted(target.rglob("*.md"))


def parse_frontmatter(text: str) -> tuple[dict, list[str]]:
    """解析 Agent 文件的 YAML frontmatter，返回字段与错误。"""
    match = FRONTMATTER.match(text)
    if not match:
        return {}, ["缺少 frontmatter"]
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
            errors.append(f"frontmatter 第 {number} 行：语法不受支持")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key in fields:
            errors.append(f"frontmatter 第 {number} 行：字段重复 {key}")
        if not value:
            fields[key] = []
            current_list = key
        else:
            fields[key] = value.strip('"').strip("'")
    return fields, errors


def inspect(path: Path) -> dict:
    """提取单个 Agent 文件的静态配置特征。"""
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
        "body_chars": len(raw[FRONTMATTER.match(raw).end() :]) if FRONTMATTER.match(raw) else len(raw),
        "frontmatter_errors": errors,
        "signals": {
            "claims_read_only": bool(re.search(r"read[- ]only|只读", raw, re.I)),
            "declares_write_tools": bool(re.search(r"\b(Edit|Write|NotebookEdit)\b", str(fields.get("tools", [])))),
            "declares_shell_tool": bool(re.search(r"\b(Bash|PowerShell)\b", str(fields.get("tools", [])))),
        },
    }


def main() -> int:
    """检查 Agent 文件并输出 JSON 结果。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Agent Markdown 文件或目录")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    paths = list(candidates(args.target))
    result = {
        "files": [inspect(p) for p in paths],
        "count": len(paths),
        "limitations": ["仅进行静态检查；不能证明宿主发现、有效权限、Skill 预加载或运行时行为。"],
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
