#!/usr/bin/env python3
"""Compare two k6 --summary-export JSON files and fail on regression.

Usage:
    python3 compare_baseline.py BASELINE.json CURRENT.json [--max-regression 10]

Default metrics:
    http_req_duration p(95)   lower-is-better
    http_req_duration p(99)   lower-is-better
    http_req_failed   rate    lower-is-better
    http_reqs         rate    higher-is-better

Exit codes:
    0  no regression beyond threshold
    1  at least one metric regressed beyond threshold
    2  bad input (file unreadable / metrics missing)
"""

import argparse
import json
import sys

DEFAULT_METRICS = [
    ("http_req_duration", "p(95)", "lower"),
    ("http_req_duration", "p(99)", "lower"),
    ("http_req_failed", "rate", "lower"),
    ("http_reqs", "rate", "higher"),
]


def load_metrics(path):
    """读取 k6 summary JSON 的 metrics 对象；文件/结构异常抛 ValueError。"""
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc

    metrics = data.get("metrics") if isinstance(data, dict) else None
    if not isinstance(metrics, dict):
        raise ValueError(f"{path}: missing 'metrics' object (not a k6 summary export?)")
    return metrics


def read_value(metrics, name, stat):
    """取某指标某统计量的数值；缺失或非数值返回 None。"""
    metric = metrics.get(name)
    if not isinstance(metric, dict):
        return None
    values = metric.get("values")
    if not isinstance(values, dict):
        return None
    value = values.get(stat)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def regression_pct(baseline, current, direction):
    """Return positive percentage when current is worse than baseline."""
    if baseline == 0:
        return None
    if direction == "lower":
        return (current - baseline) / baseline * 100.0
    return (baseline - current) / baseline * 100.0


def main(argv=None):
    """比对 baseline / current 两份 k6 summary；超阈回归返回 1，否则 0。"""
    parser = argparse.ArgumentParser(description="Compare k6 summary exports for regressions.")
    parser.add_argument("baseline", help="baseline summary JSON")
    parser.add_argument("current", help="current summary JSON")
    parser.add_argument(
        "--max-regression",
        type=float,
        default=10.0,
        help="allowed regression percentage before failing (default: 10)",
    )
    args = parser.parse_args(argv)

    try:
        baseline_metrics = load_metrics(args.baseline)
        current_metrics = load_metrics(args.current)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    rows = []
    failures = 0
    missing = 0

    for name, stat, direction in DEFAULT_METRICS:
        baseline = read_value(baseline_metrics, name, stat)
        current = read_value(current_metrics, name, stat)
        label = f"{name}.{stat}"

        if baseline is None or current is None:
            missing += 1
            rows.append((label, baseline, current, "n/a", "SKIP (missing)"))
            continue

        change = regression_pct(baseline, current, direction)
        if change is None:
            rows.append((label, baseline, current, "n/a", "SKIP (baseline=0)"))
            continue

        if change > args.max_regression:
            failures += 1
            verdict = f"FAIL (>{args.max_regression:g}%)"
        else:
            verdict = "pass"
        rows.append((label, baseline, current, f"{change:+.1f}%", verdict))

    print(f"{'metric':<32} {'baseline':>12} {'current':>12} {'change':>9}  verdict")
    print("-" * 82)
    for label, baseline, current, change, verdict in rows:
        base_text = "-" if baseline is None else f"{baseline:.3f}"
        cur_text = "-" if current is None else f"{current:.3f}"
        print(f"{label:<32} {base_text:>12} {cur_text:>12} {change:>9}  {verdict}")

    if missing:
        print(f"\nWARNING: {missing} metric(s) missing from one of the files.", file=sys.stderr)
    if failures:
        print(f"\nRESULT: {failures} metric(s) regressed beyond {args.max_regression:g}%.")
        return 1
    print("\nRESULT: no regression beyond threshold.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
