#!/usr/bin/env python3
"""生成选卡目录表 skills/style-presets/references/preset-catalog.md。

数据源：presets/*.md（平铺预设卡，文件名即预设名）的 frontmatter（name / description，均为单行）。
在线预览链接按上游规律确定性生成：https://getdesign.md/<预设名>/design-md（对应上游被 exclude
剔除的占位桩 README 里的外链，不改动收录内容本身）。
上游同步（scripts/sync-external-plugins.py update ui-style-presets）后必跑本脚本刷新目录表；
本文件是生成物，勿手改。

用法：python3 external_plugins/ui-style-presets/scripts/gen_catalog.py
"""

import re
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
PRESETS_DIR = PLUGIN_ROOT / "presets"
OUT_FILE = PLUGIN_ROOT / "skills" / "style-presets" / "references" / "preset-catalog.md"

SUMMARY_LIMIT = 60


def parse_frontmatter(path: Path):
    """取预设卡 frontmatter 里单行的 name / description（原样，不修上游内容）。"""
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None, None
    name = desc = None
    for line in m.group(1).splitlines():
        if name is None and line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip('"').strip("'")
        elif desc is None and line.startswith("description:"):
            desc = line.split(":", 1)[1].strip().strip('"').strip("'")
        if name and desc:
            break
    return name, desc


def brand_label(name: str | None, preset: str) -> str:
    """Frontmatter name 去掉上游后缀模式（-design-analysis 等）；失败回退预设名。"""
    if not name:
        return preset
    label = re.sub(r"(-Inspired)?-design-(analysis|system|language).*$", "", name, flags=re.IGNORECASE)
    label = re.sub(r"\s+Analysis$", "", label, flags=re.IGNORECASE)
    return label.strip() or preset


def summarize(desc: str | None) -> str:
    """Description 取首句，超长截断；竖线转义防破坏表格。"""
    if not desc:
        return "（卡缺 description，读卡本体）"
    first = desc.split(". ")[0].strip()
    if not first.endswith("."):
        first += "."
    if len(first) > SUMMARY_LIMIT:
        first = first[: SUMMARY_LIMIT - 1].rstrip() + "…"
    return first.replace("|", "\\|")


def main():
    """生成预设卡目录。"""
    if not PRESETS_DIR.is_dir():
        sys.exit(f"错误：缺 {PRESETS_DIR}，先跑 python3 scripts/sync-external-plugins.py update ui-style-presets")
    rows = []
    for card in sorted(PRESETS_DIR.glob("*.md")):
        name, desc = parse_frontmatter(card)
        preset = card.stem
        rows.append((preset, brand_label(name, preset), summarize(desc),
                     f"https://getdesign.md/{preset}/design-md"))

    lines = [
        f"# 预设卡目录（{len(rows)} 品牌）",
        "",
        "> 生成物，勿手改；由 `external_plugins/ui-style-presets/scripts/gen_catalog.py` "
        "从 `presets/*.md` frontmatter 生成；",
        "> 上游同步后重跑刷新。摘要为 description 首句（截断），选卡命中后读对应卡的完整文件；",
        "> 在线预览为上游 getdesign.md 的规律链接（收录侧已剔除其占位桩），仅人看参考用。",
        "",
        "| 预设名（presets/<名>.md） | 品牌 | 气质摘要 | 在线预览 |",
        "| --- | --- | --- | --- |",
    ]
    lines += [f"| `{p}` | {b} | {s} | [预览]({u}) |" for p, b, s, u in rows]
    lines.append("")
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print(f"✓ {OUT_FILE.relative_to(PLUGIN_ROOT)}（{len(rows)} 行）")


if __name__ == "__main__":
    main()
