#!/usr/bin/env python3
"""生成选族目录表 skills/style-families/references/family-catalog.md。

数据源：presets/<族名>/manifest.json（名称/类别/描述）+ 同目录的 design-tokens.json /
tokens.css / USAGE.md / 组件预览。上游包不保证含 DESIGN.md，目录表以 manifest 为准。

上游同步（scripts/upstream.py update ui-style-families）后必跑本脚本刷新目录表；
本文件是生成物，勿手改。

用法：python3 external_plugins/ui-style-families/scripts/gen_catalog.py
"""

import json
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
PRESETS_DIR = PLUGIN_ROOT / "presets"
OUT_FILE = PLUGIN_ROOT / "skills" / "style-families" / "references" / "family-catalog.md"

SUMMARY_LIMIT = 60


def parse_manifest(path: Path):
    """取族名、类别与描述；缺失或解析失败返回空值。"""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None, None, None
    return data.get("name"), data.get("category"), data.get("description")


def parse_usage(path: Path):
    """从 USAGE.md 提取视觉风格与色彩立场，生成比 manifest 模板描述更有区分度的摘要。"""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    visual = stance = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("- Visual style:"):
            visual = line.split(":", 1)[1].strip()
        elif line.startswith("- Color stance:"):
            stance = line.split(":", 1)[1].strip()
    parts = [part for part in (visual, stance) if part]
    return "；".join(parts) or None


def summarize(text: str | None) -> str:
    """摘要取首句，超长截断；竖线转义防破坏表格。"""
    if not text:
        return "（缺摘要，读族包）"
    first = text.split(". ")[0].strip()
    if not first.endswith("."):
        first += "."
    if len(first) > SUMMARY_LIMIT:
        first = first[: SUMMARY_LIMIT - 1].rstrip() + "…"
    return first.replace("|", "\\|")


def main():
    """扫描族包 manifest 与 USAGE，写出选族目录表。"""
    if not PRESETS_DIR.is_dir():
        sys.exit(f"错误：缺 {PRESETS_DIR}，先跑 python3 scripts/upstream.py update ui-style-families")
    rows = []
    for manifest in sorted(PRESETS_DIR.glob("*/manifest.json")):
        family = manifest.parent.name
        name, category, description = parse_manifest(manifest)
        summary = parse_usage(manifest.parent / "USAGE.md") or description
        rows.append((family, name or family, category or "—", summarize(summary)))

    lines = [
        "# 风格族目录",
        "",
        "> 生成物，勿手改；由 `external_plugins/ui-style-families/scripts/gen_catalog.py` "
        "从 `presets/*/manifest.json` 生成；",
        "> 上游同步后重跑刷新。选族命中后读该族包的 USAGE.md、design-tokens.json 与 tokens.css。",
        "",
        "| 族名（presets/<名>/） | 名称 | 类别 | 气质摘要 |",
        "| --- | --- | --- | --- |",
    ]
    lines += [f"| `{family}` | {name} | {category} | {summary} |" for family, name, category, summary in rows]
    lines.append("")
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print(f"✓ {OUT_FILE.relative_to(PLUGIN_ROOT)}（{len(rows)} 行）")


if __name__ == "__main__":
    main()
