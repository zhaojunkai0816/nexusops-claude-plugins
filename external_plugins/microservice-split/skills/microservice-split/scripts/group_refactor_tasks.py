#!/usr/bin/env python3
"""
冲突分组波次脚本 - 为跨服务重构任务生成可安全并行的执行波次。

背景：
  cross-service-refactorer subagent 会编辑目标项目文件；两个任务若触碰同一文件
  （同一调用方源文件 / 同一目标产物文件 / 同一 callee 侧内部控制器），并行执行会
  产生写冲突。本脚本对任务做冲突分析 + 贪心着色，输出波次划分：
  同波次内任务互不冲突（可并行），波次之间必须串行。

用法:
  python group_refactor_tasks.py <taskDir>

输入:
  <taskDir>/task_<i>.json （由 prepare_refactor_tasks.py 生成）

输出:
  - 控制台打印波次划分
  - <taskDir>/../refactor-waves.json （波次明细，含每个波次的 taskIndex 列表）

冲突规则：
  R1 同一调用方文件（caller.filePath 相同）
  R2 同一 (caller 服务, callee 简单类名) —— 目标产物必然同名同址
     （client / dto / common 副本等多种策略均落在相同路径）
  R3 同一 (callee 服务, callee 简单类名) 且类型为 service_interface / mapper_or_repository
     —— callee 侧内部控制器（internal controller）仅有一个
  R4 同一调用服务内的全部 unknown 类型任务两两互斥（保守：策略不确定）
"""

import json
import sys
import hashlib
from collections import defaultdict
from pathlib import Path

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def load_tasks(task_dir: Path) -> dict:
    tasks = {}
    for f in sorted(task_dir.glob("task_*.json")):
        name = f.stem  # task_<i>
        try:
            idx = int(name.split("_")[1])
        except (IndexError, ValueError):
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        caller = d.get("caller", {})
        callee = d.get("callee", {})
        tasks[idx] = {
            "idx": idx,
            "depType": d.get("dependencyType", "unknown"),
            "callerSvc": caller.get("serviceName", "?"),
            "callerFile": caller.get("filePath", ""),
            "calleeSvc": callee.get("serviceName", "?"),
            "calleeSimple": (callee.get("qualifiedName") or "").split(".")[-1],
        }
    return tasks


def normalized_callee_keyword(simple: str) -> str:
    """去掉常见服务/数据访问后缀，得到 InternalController 关键词（如 SysConfigService → SysConfig）。"""
    for suf in ("ServiceImpl", "Service", "Mapper", "Repository", "Dao", "DAO", "Impl"):
        if simple.endswith(suf) and len(simple) > len(suf):
            return simple[: -len(suf)]
    return simple


def task_set_fingerprint(tasks: dict) -> str:
    """任务集指纹：任务集变化即变化，用于识别 waves 是否过期。"""
    rows = sorted(
        f"{i}|{t['callerFile']}|{t['callerSvc']}|{t['calleeSvc']}|{t['calleeSimple']}|{t['depType']}"
        for i, t in tasks.items()
    )
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]


def build_conflicts(tasks: dict) -> dict:
    edges = defaultdict(set)
    ids = sorted(tasks)
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            i, j = ids[a], ids[b]
            ti, tj = tasks[i], tasks[j]
            conflict = False
            if ti["callerFile"] and ti["callerFile"] == tj["callerFile"]:
                conflict = True  # R1
            if (ti["callerSvc"], ti["calleeSimple"]) == (tj["callerSvc"], tj["calleeSimple"]):
                conflict = True  # R2
            # R3 同一 callee 一律互斥（任何策略都可能触及 callee 侧 InternalController）
            if (ti["calleeSvc"], ti["calleeSimple"]) == (tj["calleeSvc"], tj["calleeSimple"]):
                conflict = True
            # R5 同一 callee 服务下、规范化关键词相同（SysConfigService / SysConfigMapper → SysConfig）
            if ti["calleeSvc"] == tj["calleeSvc"] and ti["calleeSimple"] and tj["calleeSimple"] \
                    and normalized_callee_keyword(ti["calleeSimple"]) == normalized_callee_keyword(tj["calleeSimple"]):
                conflict = True
            if ti["callerSvc"] == tj["callerSvc"]:
                i_unknown = ti["depType"] == "unknown"
                j_unknown = tj["depType"] == "unknown"
                if i_unknown and j_unknown:
                    conflict = True  # R4 同一调用服务内的 unknown 任务保守互斥
                elif (i_unknown or j_unknown) and ti["calleeSvc"] == tj["calleeSvc"]:
                    # R4b unknown 任务（localize 可能连带复制其引用的同服务依赖）
                    # 与同 callee 服务的其他任务保守互斥
                    conflict = True
            if conflict:
                edges[i].add(j)
                edges[j].add(i)
    return edges


def color(tasks: dict, edges: dict) -> dict:
    """Greedy graph coloring: same color == same wave == no conflicts inside."""
    order = sorted(tasks, key=lambda i: -len(edges[i]))
    color_of = {}
    for i in order:
        used = {color_of[j] for j in edges[i] if j in color_of}
        c = 0
        while c in used:
            c += 1
        color_of[i] = c
    return color_of


def main():
    if len(sys.argv) != 2:
        print("Usage: python group_refactor_tasks.py <taskDir>")
        sys.exit(2)

    task_dir = Path(sys.argv[1])
    if not task_dir.is_dir():
        print(f"Error: taskDir not found: {task_dir}")
        sys.exit(2)

    tasks = load_tasks(task_dir)
    if not tasks:
        print(f"Error: no task_*.json found in {task_dir}")
        sys.exit(2)

    edges = build_conflicts(tasks)
    color_of = color(tasks, edges)

    waves = defaultdict(list)
    for i, c in color_of.items():
        waves[c].append(i)

    # 自检：波内不得存在冲突
    for c, wave in waves.items():
        for i in wave:
            for j in edges[i]:
                if j in wave:
                    print(f"内部错误: 波次 {c} 内 {i} 与 {j} 冲突")
                    sys.exit(3)

    print("=" * 60)
    fingerprint = task_set_fingerprint(tasks)
    print(f"[waves] 共 {len(tasks)} 个任务，划分 {len(waves)} 个波次"
          f"（同波次可并行，最大并发 {max(len(w) for w in waves.values())}）")
    print(f"[waves] 任务集指纹: {fingerprint}")
    for c in sorted(waves):
        wave = sorted(waves[c])
        desc = [f"#{i}({tasks[i]['calleeSimple']})" for i in wave]
        print(f"  Wave {c}: {' '.join(desc)}")
    print("=" * 60)

    out_path = task_dir.parent / "refactor-waves.json"
    out_path.write_text(json.dumps({
        "totalTasks": len(tasks),
        "waveCount": len(waves),
        "maxParallel": max(len(w) for w in waves.values()),
        "taskFingerprint": fingerprint,
        "waves": [{"wave": c, "tasks": sorted(waves[c])} for c in sorted(waves)],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[waves] 明细已写入: {out_path}")


if __name__ == "__main__":
    main()
