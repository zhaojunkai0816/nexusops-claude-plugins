#!/usr/bin/env python3
"""memory-write-check —— memory 写入前的确定性近重复检查（difflib，fail-open）。

为什么存在：memory 是一条一事实的本地记忆（追加无去重），近重复条目落盘即噪声——
索引膨胀、recall 信噪比下降。本脚本在写入路径上做零 LLM 的确定性检查：新条目正文与
既有条目逐一比相似度（difflib SequenceMatcher），≥阈值即提示近重复与处置建议。

边界（与确认闸门的分工）：
  - 本检查防「灌爆」（写入即检、零成本、fail-open——超限警告放行不硬拒）；
    语义闸门（该不该沉淀）在 self-improving §3 沉淀判据，两者互补不互替。
  - 相似度是字符级近似：结构相似但语义不同会误报，命中后由模型/人判合并还是放行。

处置建议（命中时）：合并改写进旧条目（一条一事实），或确属推翻旧知识时旧条目标
`superseded_by: <新条目名>` 后重写——不追加平行副本。

用法:
  python3 memory-write-check.py --root <项目根> --text "<新条目正文>"
                                [--name <新条目名>] [--threshold 0.85] [--format text|json]

退出码：0 正常（含命中——fail-open 放行）；2 参数缺失 / 根目录不存在（如实报）。
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

FRONTMATTER_BLOCK_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
THRESHOLD_DEFAULT = 0.85


def parse_args() -> argparse.Namespace:
    """解析参数（项目根 / 新条目正文 / 阈值 / 输出格式）。"""
    ap = argparse.ArgumentParser(description="memory 写入前近重复检查（difflib，fail-open）")
    ap.add_argument("--root", default=".", help="项目根（默认当前目录）")
    ap.add_argument("--text", required=True, help="新条目正文（不含 frontmatter）")
    ap.add_argument("--name", default=None, help="新条目名（提示文案用）")
    ap.add_argument("--threshold", type=float, default=THRESHOLD_DEFAULT, help="近重复阈值（默认 0.85）")
    ap.add_argument("--format", choices=("text", "json"), default="text", help="输出格式")
    return ap.parse_args()


def normalize(text: str) -> str:
    """比较前的归一：去 frontmatter、压空白——结构噪音不参与相似度。"""
    body = FRONTMATTER_BLOCK_RE.sub("", text)
    return " ".join(body.split())


def check(root: Path, new_text: str, threshold: float) -> list[dict]:
    """与 .claude/memory/*.md 逐一比相似度，返回按相似度降序的命中清单（仅 ≥阈值）。"""
    mem = root / ".claude" / "memory"
    if not mem.is_dir():
        return []
    new_norm = normalize(new_text)
    if not new_norm:
        return []
    hits: list[dict] = []
    for path in sorted(mem.glob("*.md")):
        try:
            old_norm = normalize(path.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if not old_norm:
            continue
        ratio = difflib.SequenceMatcher(None, new_norm, old_norm).ratio()
        if ratio >= threshold:
            hits.append({"name": path.stem, "path": path.relative_to(root).as_posix(), "similarity": round(ratio, 3)})
    hits.sort(key=lambda h: -h["similarity"])
    return hits


def main() -> int:
    """入口：检查 + 报告（命中不阻塞——fail-open 放行）。"""
    args = parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print("[错误] 根目录不存在：%s" % root, file=sys.stderr)
        return 2
    hits = check(root, args.text, args.threshold)
    label = args.name or "新条目"
    if args.format == "json":
        print(
            json.dumps(
                {"target": label, "threshold": args.threshold, "hits": hits, "action": "warn-only"}, ensure_ascii=False
            )
        )
        return 0
    if not hits:
        print("写入检查：%s 与既有条目无近重复（阈值 %.2f）——放行。" % (label, args.threshold))
        return 0
    print(
        "写入检查：%s 与 %d 个既有条目近重复（阈值 %.2f）——不追加平行副本：合并改写进旧条目，"
        "或推翻旧知识时旧条目标 superseded_by 后重写。" % (label, len(hits), args.threshold)
    )
    for h in hits[:10]:
        print("- 近重复：`%s`（相似度 %.2f）" % (h["name"], h["similarity"]))
    print("（fail-open：本检查只警告不硬拒，处置由写入方判断）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
