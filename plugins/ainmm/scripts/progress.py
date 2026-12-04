#!/usr/bin/env python3
"""progress —— 跑批可续跑进度（阶段 / 逐项状态 / 失败记录，重放跳过已完成）。

为什么存在：知识库全库整理（/ainmm:knowledge-organize）与 /ainmm:ainmm-eval 两臂跑批是多阶段
长任务（子代理批次 / eval 子进程），中断后从头重跑既烧钱又可能重复写盘。本脚本把任务进度收敛到
单文件：阶段、基线 commit、逐项状态机（pending → in_progress → done/failed/skipped，
failed 可重试）、失败记录——重放只做未完成项，单项失败不中断其余（失败记原因继续）。
进度文件只存状态与指针，不复制内容副本；真源仍是各文档与报告（防「第二个编排器」）。

状态机：
  pending     待执行
  in_progress start 时置入（attempts +1）；中断残留的 in_progress 视同可续跑
  done        完成（终态）
  failed      失败（带原因；可再次 start 重试，attempts 累加）
  skipped     跳过（带原因；终态）

用法:
  python3 progress.py init --file <path> --id <taskId> [--kind K] [--baseline HEAD-sha] [--phase P] [--item ID ...]
  python3 progress.py phase --file <path> <phase>
  python3 progress.py start --file <path> <itemId>
  python3 progress.py complete --file <path> <itemId>
  python3 progress.py fail --file <path> <itemId> --reason R
  python3 progress.py skip --file <path> <itemId> --reason R
  python3 progress.py pending --file <path> [--format text|json]
  python3 progress.py summary --file <path> [--format text|json]

退出码：0 正常；2 进度文件不存在 / JSON 损坏 / 项不存在（工具脚本如实报，不静默）。
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

PROGRESS_VERSION = 1
TERMINAL = ("done", "skipped")


def _now() -> str:
    """当前时间 ISO8601（本地时区）。"""
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def load_progress(path: str) -> dict:
    """读进度文件；不存在 / JSON 损坏如实报错退 2（不静默、不重建）。"""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("[错误] 进度文件不存在：%s（先 init）" % path, file=sys.stderr)
        raise SystemExit(2)
    except json.JSONDecodeError as e:
        print("[错误] 进度文件 JSON 损坏：%s（%s）" % (path, e), file=sys.stderr)
        raise SystemExit(2)
    if not isinstance(data, dict) or data.get("version") != PROGRESS_VERSION:
        print("[错误] 进度文件版本不识别：%s" % path, file=sys.stderr)
        raise SystemExit(2)
    return data


def save_progress(path: str, data: dict) -> None:
    """原子写回（tmp + replace，防中断写半行）；目录不存在则建。"""
    data["updated_at"] = _now()
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def cmd_init(args: argparse.Namespace) -> int:
    """建进度（已存在则如实报错不覆盖——防重置丢进度）。"""
    if os.path.exists(args.file):
        print("[错误] 进度文件已存在：%s（续跑用 pending/summary 查看，不重建）" % args.file, file=sys.stderr)
        return 2
    now = _now()
    items = {i: {"status": "pending", "attempts": 0, "reason": None, "updated_at": None} for i in (args.item or [])}
    data = {
        "version": PROGRESS_VERSION,
        "id": args.id,
        "kind": args.kind,
        "baseline_head": args.baseline,
        "phase": args.phase,
        "created_at": now,
        "updated_at": now,
        "items": items,
        "failures": [],
    }
    save_progress(args.file, data)
    print("进度已建：%s（%d 项待执行）" % (args.file, len(args.item or [])))
    return 0


def cmd_phase(args: argparse.Namespace) -> int:
    """推进任务阶段。"""
    data = load_progress(args.file)
    data["phase"] = args.name
    save_progress(args.file, data)
    print("阶段 → %s" % args.name)
    return 0


def cmd_start(args: argparse.Namespace) -> int:
    """开始一项（置 in_progress，attempts +1）；已是终态则幂等跳过（重放安全）。"""
    data = load_progress(args.file)
    items = data.setdefault("items", {})
    cur = items.get(args.item)
    if cur and cur["status"] in TERMINAL:
        print("跳过：%s 已是终态 %s（重放幂等）" % (args.item, cur["status"]))
        return 0
    row = cur or {"status": "pending", "attempts": 0, "reason": None, "updated_at": None}
    row["status"] = "in_progress"
    row["attempts"] = int(row.get("attempts") or 0) + 1
    row["updated_at"] = _now()
    items[args.item] = row
    save_progress(args.file, data)
    print("开始：%s（第 %d 次）" % (args.item, row["attempts"]))
    return 0


def _finish(args: argparse.Namespace, status: str) -> int:
    """落终态（complete / fail / skip 共用）；失败追加失败记录。"""
    data = load_progress(args.file)
    items = data.setdefault("items", {})
    if args.item not in items:
        print("[错误] 项不存在：%s（先 start 或 init 时带 --item）" % args.item, file=sys.stderr)
        return 2
    row = items[args.item]
    row["status"] = status
    row["reason"] = getattr(args, "reason", None)
    row["updated_at"] = _now()
    if status == "failed":
        data.setdefault("failures", []).append({"ts": _now(), "item": args.item, "reason": args.reason or "-"})
    save_progress(args.file, data)
    print("%s：%s" % (status, args.item))
    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    """完成一项（终态 done）。"""
    return _finish(args, "done")


def cmd_fail(args: argparse.Namespace) -> int:
    """失败一项（可再次 start 重试，attempts 累加）。"""
    return _finish(args, "failed")


def cmd_skip(args: argparse.Namespace) -> int:
    """跳过一项（终态 skipped，带原因）。"""
    return _finish(args, "skipped")


def cmd_pending(args: argparse.Namespace) -> int:
    """列未完成项（pending / in_progress / failed）——续跑入口，重放只做这些。"""
    data = load_progress(args.file)
    rows = [(k, v) for k, v in sorted(data.get("items", {}).items()) if v["status"] not in TERMINAL]
    if args.format == "json":
        print(json.dumps({"phase": data.get("phase"), "pending": rows}, ensure_ascii=False))
        return 0
    if not rows:
        print("（无未完成项——任务已完成或未登记条目）")
        return 0
    print("phase=%s，未完成 %d 项：" % (data.get("phase"), len(rows)))
    for k, v in rows:
        suffix = "（%s）" % v["reason"] if v.get("reason") else ""
        print("- %s [%s] attempts=%d%s" % (k, v["status"], v.get("attempts") or 0, suffix))
    return 0


def cmd_summary(args: argparse.Namespace) -> int:
    """按状态计数汇总 + 失败记录（报告收尾引用）。"""
    data = load_progress(args.file)
    counts = {"pending": 0, "in_progress": 0, "done": 0, "failed": 0, "skipped": 0}
    for v in data.get("items", {}).values():
        counts[v["status"]] = counts.get(v["status"], 0) + 1
    if args.format == "json":
        payload = {"summary": counts, "phase": data.get("phase"), "failures": data.get("failures", [])}
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    print(
        "进度 %s（phase=%s）：done %d / failed %d / skipped %d / pending %d / in_progress %d"
        % (
            data.get("id"),
            data.get("phase"),
            counts["done"],
            counts["failed"],
            counts["skipped"],
            counts["pending"],
            counts["in_progress"],
        )
    )
    for d in data.get("failures", []):
        print("- 失败记录：%s · %s（%s）" % (d.get("ts"), d.get("item"), d.get("reason")))
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """解析子命令（init / phase / start / complete / fail / skip / pending / summary）。"""
    ap = argparse.ArgumentParser(description="跑批可续跑进度（阶段 / 逐项状态 / 失败记录）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="建进度（已存在报错不覆盖）")
    p.add_argument("--file", required=True, help="进度 JSON 路径")
    p.add_argument("--id", required=True, help="任务 ID")
    p.add_argument("--kind", default="generic", help="任务类型（knowledge-refactor / eval-run / ...）")
    p.add_argument("--baseline", default=None, help="基线 git 短 sha（产出区间对账用）")
    p.add_argument("--phase", default="started", help="初始阶段")
    p.add_argument("--item", action="append", help="登记待办项（可重复）")
    p.set_defaults(fn=cmd_init)

    p = sub.add_parser("phase", help="推进任务阶段")
    p.add_argument("--file", required=True)
    p.add_argument("name", help="目标阶段名")
    p.set_defaults(fn=cmd_phase)

    for verb, fn, help_text in (
        ("start", cmd_start, "开始一项（attempts +1；终态幂等跳过）"),
        ("complete", cmd_complete, "完成一项"),
        ("fail", cmd_fail, "失败一项（可重试）"),
        ("skip", cmd_skip, "跳过一项（带原因）"),
    ):
        p = sub.add_parser(verb, help=help_text)
        p.add_argument("--file", required=True)
        p.add_argument("item", help="项 ID")
        if verb in ("fail", "skip"):
            p.add_argument("--reason", default=None, help="原因")
        p.set_defaults(fn=fn)

    p = sub.add_parser("pending", help="列未完成项（续跑入口）")
    p.add_argument("--file", required=True)
    p.add_argument("--format", choices=("text", "json"), default="text")
    p.set_defaults(fn=cmd_pending)

    p = sub.add_parser("summary", help="状态计数汇总 + 失败记录")
    p.add_argument("--file", required=True)
    p.add_argument("--format", choices=("text", "json"), default="text")
    p.set_defaults(fn=cmd_summary)

    return ap.parse_args(argv)


def main() -> int:
    """子命令分发。"""
    args = parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
