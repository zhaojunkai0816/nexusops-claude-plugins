#!/usr/bin/env python3
"""skill 跨文件重复机检（SKILL.md ↔ references 大段复制检测）。

判据出处（规范真相源，本脚本只做机械复验）：
  .claude/rules/known-bad-patterns.md 二十五「上下文载体卫生」——同一事实在同一加载域
  只留一份；reference 是 SKILL.md 决策点的条件加载扩展，不是正文的复制品。

口径：
  - 连续 ≥3 行逐字重复（规范化后）→ ERROR：reference 大段搬运正文，删 reference 侧副本
  - 单 skill 内散点重复行 ≥8 → WARN：疑似换词复述，人工判定
  规范化：去行首尾空白、压连续空白、剥列表标记；<15 字的行不参与（太短易误报）。

用法：python3 plugins/better-harness/scripts/component-check/skill-dup-check.py [SKILL.md 或 skill 目录 ...]
  不传参数：在本仓扫全部自研插件 skills/*（收录插件整目录跳过）。
  传参数：只查指定 skill（SKILL.md 路径或 skill 目录均可）。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。
"""

import glob
import os
import re
import sys
from typing import List, Optional, Tuple

MIN_CHARS = 15
RUN_ERROR = 3
SCATTER_WARN = 8
LIST_MARK_RE = re.compile(r"^\s*(?:[-*+]|\d+[.、)])\s+")
WS_RE = re.compile(r"\s+")


def find_plugins_dir() -> Optional[str]:
    """从脚本位置向上找本仓根（含 plugins/ 子目录）；随插件分发到消费项目时返回 None。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "plugins")):
            return os.path.join(d, "plugins")
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent
    return None


def norm_lines(path: str) -> List[Tuple[int, str]]:
    """读 md 文件，返回 (行号, 规范化文本) 列表；排除代码块、空行、标题、表格行。"""
    out = []
    in_fence = False
    with open(path, encoding="utf-8", errors="ignore") as f:
        for i, raw in enumerate(f, 1):
            s = raw.strip()
            if s.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not s or s.startswith("#") or s.startswith("|"):
                continue
            s = LIST_MARK_RE.sub("", s)
            n = WS_RE.sub("", s)
            if len(n) >= MIN_CHARS:
                out.append((i, n))
    return out


def check_skill(skill_dir: str, skill_name: str) -> Tuple[List[str], List[str]]:
    """检查单个 skill 的 references 与 SKILL.md 重复，返回 (errors, warnings)。"""
    skill_md = os.path.join(skill_dir, "SKILL.md")
    refs = sorted(glob.glob(os.path.join(skill_dir, "references", "**", "*.md"), recursive=True))
    if not refs:
        return [], []
    main_map = {}
    for ln, n in norm_lines(skill_md):
        main_map.setdefault(n, ln)
    errors = []
    warnings = []
    dup_total = 0
    for ref in refs:
        rel = os.path.relpath(ref, skill_dir)
        run = []
        runs = []
        dup_lines = 0
        last_main_ln = None
        for ln, n in norm_lines(ref):
            main_ln = main_map.get(n)
            contiguous = main_ln is not None and (last_main_ln is None or main_ln == last_main_ln + 1)
            if main_ln is not None and contiguous:
                run.append((ln, n))
                dup_lines += 1
                last_main_ln = main_ln
            else:
                if len(run) >= RUN_ERROR:
                    runs.append(run)
                if main_ln is not None:
                    run = [(ln, n)]
                    dup_lines += 1
                    last_main_ln = main_ln
                else:
                    run = []
                    last_main_ln = None
        if len(run) >= RUN_ERROR:
            runs.append(run)
        dup_total += dup_lines
        for r in runs:
            head = r[0][1]
            errors.append(f"与 SKILL.md 连续 {len(r)} 行逐字重复（{rel}:{r[0][0]} 起）：{head[:40]}…")
    if not errors and dup_total >= SCATTER_WARN:
        warnings.append(f"散点重复 {dup_total} 行（疑似换词复述，人工判定）")
    if errors or warnings:
        print(f"{'[FAIL]' if errors else '[WARN]'} {skill_name}")
        for e in errors:
            print(f"    ERROR {e}")
        for w in warnings:
            print(f"    WARN  {w}")
    else:
        print(f"[PASS] {skill_name}")
    return errors, warnings


def collect_skill_dirs(plugins_dir: str) -> List[str]:
    """收集全部自研插件 skill 目录（有 SKILL.md 的目录；收录插件跳过）。"""
    dirs = []
    for d in sorted(os.listdir(plugins_dir)):
        if os.path.isfile(os.path.join(plugins_dir, d, "upstream.json")):
            continue
        dirs.extend(sorted(glob.glob(os.path.join(plugins_dir, d, "skills", "*"))))
    return [x for x in dirs if os.path.isfile(os.path.join(x, "SKILL.md"))]


def resolve_targets(args: List[str], plugins_dir: Optional[str]) -> List[str]:
    """把命令行参数解析为 skill 目录列表；无参数时回全量。

    参数可以是 SKILL.md 文件、skill 目录（直含 SKILL.md）或其父目录（递归收集）。
    """
    if not args:
        if not plugins_dir:
            return []
        return collect_skill_dirs(plugins_dir)
    dirs = []
    for a in args:
        p = os.path.abspath(a)
        if os.path.isfile(p) and a.endswith("SKILL.md"):
            dirs.append(os.path.dirname(p))
        elif os.path.isfile(os.path.join(p, "SKILL.md")):
            dirs.append(p)
        elif os.path.isdir(p):
            found = [
                os.path.join(r, d)
                for r, ds, _ in os.walk(p)
                for d in ds
                if os.path.isfile(os.path.join(r, d, "SKILL.md"))
            ]
            if found:
                dirs.extend(sorted(set(found)))
            else:
                print(f"跳过（目录下无 SKILL.md）：{a}")
        else:
            print(f"跳过（非 skill 目录/SKILL.md）：{a}")
    return list(dict.fromkeys(dirs))


def main() -> int:
    """跑跨文件重复检查；返回 0（无 ERROR）/ 1（有 ERROR）。"""
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return 0
    plugins_dir = find_plugins_dir()
    targets = resolve_targets(sys.argv[1:], plugins_dir)
    if not targets:
        print("未找到待检 skill（本仓外使用请传 SKILL.md 路径或 skill 目录）")
        return 1
    total_err = 0
    total_warn = 0
    for t in targets:
        errs, warns = check_skill(t, os.path.basename(t.rstrip("/")))
        total_err += len(errs)
        total_warn += len(warns)
    if total_err:
        print(f"\n[FAIL] {len(targets)} skill：{total_err} ERROR / {total_warn} WARN")
        print("    判据见 known-bad-patterns 二十五")
        return 1
    print(f"\n[PASS] {len(targets)} 个 skill 无跨文件大段重复（{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
