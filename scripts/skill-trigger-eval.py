#!/usr/bin/env python3
r"""skill 触发 A/B 评测：同一个插件的多份 description 变体，跑同一组查询，看实际选中哪个 skill。

用官方 `claude -p` 的触发路径（Skill 工具调用检测），不依赖 `claude plugin eval` 的版本门槛。
每个 arm 是一份独立的插件目录；查询集是 JSON 数组 [{query, kind, expected}]。

用法：
  python3 scripts/skill-trigger-eval.py \\
      --eval-set eval.json --workdir /tmp/work \\
      --arm A=/tmp/armA --arm B=/tmp/armB \\
      --runs 3 --out /tmp/results.jsonl
退出码：0 跑完；1 参数错误或有运行错误。

背景与实测数据见 docs/topics/skill-description-trigger-eval.md。
"""

import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from shutil import which


def find_cli() -> str:
    """定位 claude CLI：PATH 优先，其次 VS Code 扩展内置二进制。"""
    exe = which("claude")
    if exe:
        return exe
    home = Path.home()
    for pattern in (".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude",):
        hits = sorted(home.glob(pattern))
        if hits:
            return str(hits[-1])
    raise SystemExit("claude CLI 未找到：装 Claude Code 或把 claude 放进 PATH")


def load_eval_set(path: Path) -> list[dict]:
    """读取查询集：每项含 query / kind / expected。"""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise SystemExit(f"{path} 必须是非空 JSON 数组")
    for i, item in enumerate(data):
        if "query" not in item or "kind" not in item:
            raise SystemExit(f"{path} 第 {i + 1} 项缺 query 或 kind")
    return data


def parse_arms(values: list[str]) -> dict[str, Path]:
    """解析 --arm NAME=DIR。"""
    arms = {}
    for v in values:
        name, _, d = v.partition("=")
        if not name or not d:
            raise SystemExit(f"--arm 需要 NAME=DIR，收到 {v!r}")
        p = Path(d).expanduser().resolve()
        if not (p / ".claude-plugin" / "plugin.json").is_file():
            raise SystemExit(f"{p} 不是插件目录（缺 .claude-plugin/plugin.json）")
        arms[name] = p
    if len(arms) < 2:
        raise SystemExit("至少需要两个 --arm 才能对比")
    return arms


def run_one(
    cli: str,
    arm: str,
    plugin_dir: Path,
    item: dict,
    run_idx: int,
    workdir: Path,
    timeout: int,
    model: str | None,
) -> dict:
    """跑一次 claude -p，返回实际调用的 skill 列表与成本。"""
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    cmd = [
        cli,
        "-p",
        item["query"],
        "--plugin-dir",
        str(plugin_dir),
        "--strict-mcp-config",
        "--mcp-config",
        '{"mcpServers":{}}',
        "--output-format",
        "stream-json",
        "--verbose",
    ]
    if model:
        cmd.extend(["--model", model])
    invoked, cost, err = [], None, None
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, cwd=workdir, env=env, capture_output=True, text=True, timeout=timeout)
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "assistant":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "tool_use" and block.get("name") == "Skill":
                        skill = block.get("input", {}).get("skill")
                        if skill:
                            invoked.append(skill)
            elif event.get("type") == "result":
                cost = event.get("total_cost_usd")
                if event.get("is_error"):
                    err = event.get("subtype", "error")
        if proc.returncode != 0 and not invoked:
            err = err or f"rc={proc.returncode}"
    except subprocess.TimeoutExpired:
        err = "timeout"
    return {
        "arm": arm,
        "query": item["query"],
        "kind": item["kind"],
        "expected": item.get("expected"),
        "run": run_idx,
        "invoked": invoked,
        "first": invoked[0] if invoked else None,
        "cost": cost,
        "secs": round(time.time() - t0, 1),
        "error": err,
    }


def summarize(rows: list[dict]) -> None:
    """打印按 arm × kind 的命中率与含糊查询的路由分布。"""
    arms = sorted({r["arm"] for r in rows})
    kinds = [k for k in dict.fromkeys(r["kind"] for r in rows) if k != "ambiguous"]
    print("\n=== 命中率 ===")
    print(f"{'arm':6}" + "".join(f"{k:>20}" for k in kinds))
    for arm in arms:
        cells = []
        for kind in kinds:
            rs = [r for r in rows if r["arm"] == arm and r["kind"] == kind]
            ok = sum(1 for r in rs if r["first"] == r["expected"])
            cells.append(f"{ok}/{len(rs)}")
        print(f"{arm:6}" + "".join(f"{c:>20}" for c in cells))

    ambiguous = [r for r in rows if r["kind"] == "ambiguous"]
    if ambiguous:
        print("\n=== 含糊查询路由分布 ===")
        for q in dict.fromkeys(r["query"] for r in ambiguous):
            dist = {
                arm: dict(Counter(r["first"] for r in ambiguous if r["arm"] == arm and r["query"] == q)) for arm in arms
            }
            same = "IDENTICAL" if len({tuple(sorted(d.items())) for d in dist.values()}) == 1 else "DIFFERS"
            print(f"  [{same}] {q}")
            for arm in arms:
                print(f"      {arm}: {dist[arm]}")


def main() -> int:
    """跑完所有 arm × 查询 × 重复，写 JSONL 并打印汇总；返回退出码。"""
    ap = argparse.ArgumentParser(description="skill 触发 A/B 评测")
    ap.add_argument("--eval-set", required=True, type=Path)
    ap.add_argument("--arm", action="append", required=True, metavar="NAME=DIR")
    ap.add_argument("--workdir", required=True, type=Path, help="claude -p 的工作目录（决定 paths 匹配）")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--timeout", type=int, default=150)
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", type=Path, default=Path("results.jsonl"))
    args = ap.parse_args()

    cli = find_cli()
    arms = parse_arms(args.arm)
    eval_set = load_eval_set(args.eval_set)
    workdir = args.workdir.expanduser().resolve()
    workdir.mkdir(parents=True, exist_ok=True)

    out = args.out.expanduser().resolve()
    done = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                done.add((r["arm"], r["query"], r["run"]))
            except (json.JSONDecodeError, KeyError):
                pass

    jobs = [
        (arm, plugin_dir, item, i)
        for arm, plugin_dir in arms.items()
        for item in eval_set
        for i in range(args.runs)
        if (arm, item["query"], i) not in done
    ]
    rows = []
    with out.open("a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(run_one, cli, a, d, item, i, workdir, args.timeout, args.model): (a, item, i)
            for a, d, item, i in jobs
        }
        for n, fut in enumerate(as_completed(futs), 1):
            row = fut.result()
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            rows.append(row)
            print(
                f"[{n}/{len(jobs)}] {row['arm']} -> {row['first']} "
                f"${row['cost'] or 0:.2f} {row['secs']}s {row['query'][:30]}",
                file=sys.stderr,
            )

    if out.exists():
        rows = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines() if x.strip()]
    summarize(rows)
    errors = [r for r in rows if r["error"]]
    print(f"\nruns={len(rows)} cost=${sum(r['cost'] or 0 for r in rows):.2f} errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
