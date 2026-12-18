#!/usr/bin/env python3
"""
汇总跨服务重构结果。读取 taskDir 下所有 task_*.result.json，输出统计摘要。

用法:
  python summarize_refactor_results.py <taskDir>
"""

import json, sys, glob
from pathlib import Path
from collections import defaultdict

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

def main():
    task_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    results = []
    for f in sorted(task_dir.glob("task_*.result.json")):
        try:
            with f.open("r", encoding="utf-8") as fh:
                results.append(json.load(fh))
        except: pass

    ok = sum(1 for r in results if r.get("status") == "success")
    partial = sum(1 for r in results if r.get("status") == "partial_success")
    fail = sum(1 for r in results if r.get("status") == "failed")
    types = defaultdict(int)
    strategies = defaultdict(int)
    manual = []
    for r in results:
        types[r.get("dependencyType", "unknown")] += 1
        strategies[r.get("selectedStrategy", "unknown")] += 1
        for item in r.get("manualReviewItems", []):
            manual.append({"taskIndex": r.get("taskIndex"), "item": item})

    summary = {
        "status": "success" if fail == 0 else ("partial_success" if ok > 0 else "failed"),
        "total": len(results),
        "succeeded": ok,
        "partialSuccess": partial,
        "failed": fail,
        "dependencyTypes": dict(types),
        "strategies": dict(strategies),
        "manualReviewItems": manual[:20]
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
