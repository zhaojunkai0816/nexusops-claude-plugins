#!/usr/bin/env python3
"""机检总入口：按路径判组件类型，调用对应机检，只统计目标范围内的命中。

designer、reviewer 与两个入口命令都只记这一条命令，不在正文里铺五个脚本名。

类型判定（按路径）：
  - 文件名是 SKILL.md，或目录直含 SKILL.md → skill
  - 位于 commands/ 目录下 → command；位于 agents/ 目录下 → agent
  - 其余 .md 文件 → 跳过（只做结构事实检查，不做排版/语感机检）
  - 其余目录 → 递归找出上述三类文件逐个查（跳过 node_modules、.git 与收录插件）

统计口径：
  - skill：description 硬限与跨 skill 引用，references 的回指与引用经济性，跨文件重复
  - command：command-check；agent：agent-check；其余 md：不检
  - 只统计落在目标目录下的命中，同仓其他组件的问题不带入
  - 不做本仓全量扫描；要全量扫描直接跑各脚本（不传参数）

用法：python3 check.py <SKILL.md | command.md | agent.md | 目录 ...> [--json]
退出码：0 无 ERROR；1 有 ERROR 或没找到目标；2 用法错误。
"""

import argparse
import contextlib
import glob
import importlib.util
import io
import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {"node_modules", ".git", "__pycache__", "tests", "fixtures"}
# 结果里的标签 → 模块文件名（文件名带连字符，不能直接 import）
MODULE_FILES = {
    "vocab": "skill-vocab-check",
    "dup": "skill-dup-check",
    "command": "command-check",
    "agent": "agent-check",
    "xref": "xref",
}


def load_modules() -> Dict[str, Any]:
    """按文件名加载同目录的五个机检模块，键是 MODULE_FILES 的标签。"""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    mods: Dict[str, Any] = {}
    for tag, file_name in MODULE_FILES.items():
        spec = importlib.util.spec_from_file_location(file_name, os.path.join(HERE, f"{file_name}.py"))
        if spec is None or spec.loader is None:
            raise ImportError(f"找不到机检模块：{file_name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[file_name] = module
        spec.loader.exec_module(module)
        mods[tag] = module
    return mods


def captured(fn: Any, *args: Any) -> Tuple[List[str], List[str]]:
    """调用会自行打印的机检函数，吞掉它的输出，只返回 (errors, warnings)。

    单个机检模块崩溃不拖垮整轮：崩溃折成该目标的 ERROR，其余模块与其余目标照常检查。
    """
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer):
            errors, warnings = fn(*args)
        return list(errors), list(warnings)
    except Exception as exc:  # noqa: BLE001 - 机检模块互相隔离，一个崩溃不影响其他目标
        return [f"机检模块崩溃（{getattr(fn, '__module__', '?')}.{getattr(fn, '__name__', '?')}）：{exc!r}"], []


def detect_kind(path: str) -> str:
    """判断一个文件的类型：skill、command、agent、doc 或 none。"""
    name = os.path.basename(path)
    if name == "SKILL.md":
        return "skill"
    if not name.endswith(".md"):
        return "none"
    parent = os.path.basename(os.path.dirname(path))
    if parent == "commands":
        return "command"
    if parent == "agents":
        agent_dir = os.path.dirname(path)
        if os.path.basename(os.path.dirname(os.path.dirname(agent_dir))) == "skills":
            return "doc"
        return "agent"
    return "doc"


def collect(arg: str) -> List[Tuple[str, str]]:
    """把一个命令行参数解析成 (路径, 类型) 列表；文件按名判，目录递归找三类组件。"""
    path = os.path.abspath(arg)
    if os.path.isfile(path):
        kind = detect_kind(path)
        return [(path, kind)] if kind != "none" else []
    if not os.path.isdir(path):
        return []
    skill_md = os.path.join(path, "SKILL.md")
    if os.path.isfile(skill_md):
        return [(skill_md, "skill")]
    found: List[Tuple[str, str]] = []
    for current, dirs, files in os.walk(path):
        dirs[:] = sorted(
            d
            for d in dirs
            if d not in SKIP_DIRS
            and not os.path.isfile(os.path.join(current, d, "upstream.json"))
            and not os.path.isfile(os.path.join(current, d, ".claude-plugin", "plugin.json"))
        )
        base = os.path.basename(current)
        for name in sorted(files):
            full = os.path.join(current, name)
            kind = detect_kind(full)
            if kind in ("skill", "command", "agent") or (kind == "doc" and base in ("commands", "agents")):
                found.append((full, kind))
    return found


def check_skill(skill_md: str, mods: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """检查一个 skill：description 硬限、references 回指与引用经济性、跨文件重复。"""
    skill_dir = os.path.dirname(skill_md)
    name = os.path.basename(skill_dir)
    errors: List[str] = []
    warnings: List[str] = []
    files = [skill_md] + sorted(glob.glob(os.path.join(skill_dir, "references", "**", "*.md"), recursive=True))
    for path in files:
        # reference 的命中带上文件名，否则看不出命中落在 SKILL.md 还是哪份 reference。
        label = "" if path == skill_md else f"{os.path.relpath(path, skill_dir)}："
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                content = handle.read()
        except OSError as exc:
            errors.append(f"读取失败：{path}：{exc!r}")
            continue
        if path != skill_md:
            ref_errors, ref_warnings = captured(mods["xref"].check_reference_backlinks, path, content)
            errors += [f"[xref] {label}{m}" for m in ref_errors]
            warnings += [f"[xref] {label}{m}" for m in ref_warnings]
        eco_errors, eco_warnings = captured(mods["xref"].check_reference_economy, path, content)
        errors += [f"[xref] {label}{m}" for m in eco_errors]
        warnings += [f"[xref] {label}{m}" for m in eco_warnings]
        xref_errors: List[str] = []
        xref_warnings: List[str] = []
        check_xref = getattr(mods["xref"], "check_xref", None)
        if callable(check_xref):
            try:
                check_xref(path, content, xref_errors, xref_warnings)
            except Exception as exc:  # noqa: BLE001 - 机检模块互相隔离
                xref_errors.append(f"机检模块崩溃（xref.check_xref）：{exc!r}")
        errors += [f"[xref] {label}{m}" for m in xref_errors]
        warnings += [f"[xref] {label}{m}" for m in xref_warnings]
    for tag in ("vocab", "dup"):
        errs, warns = captured(mods[tag].check_skill, skill_dir, name)
        errors += [f"[{tag}] {m}" for m in errs]
        warnings += [f"[{tag}] {m}" for m in warns]
    return errors, warnings


def check_one(path: str, kind: str, mods: Dict[str, Any]) -> Dict[str, Any]:
    """检查单个目标，返回带类型、ERROR 与 WARN 明细的结果。"""
    if kind == "skill":
        try:
            errors, warnings = check_skill(path, mods)
        except Exception as exc:  # noqa: BLE001 - 单目标隔离
            errors, warnings = [f"机检崩溃：{exc!r}"], []
    elif kind == "command":
        errors, warnings = captured(mods["command"].check_command, path)
    elif kind == "agent":
        errors, warnings = captured(mods["agent"].check_agent, path)
    else:
        errors, warnings = [], ["目标不是 skill / command / agent，未检（跳过）"]
    if kind in ("command", "agent"):
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                content = handle.read()
        except OSError as exc:
            errors.append(f"读取失败：{exc!r}")
        else:
            eco_errors, eco_warnings = captured(mods["xref"].check_reference_economy, path, content)
            errors += [f"[xref] {m}" for m in eco_errors]
            warnings += [f"[xref] {m}" for m in eco_warnings]
    return {"path": path, "type": kind, "errors": errors, "warnings": warnings}


def display(path: str) -> str:
    """能相对当前目录表达就用相对路径，否则用绝对路径。"""
    rel = os.path.relpath(path)
    return path if rel.startswith("..") else rel


def run(targets: List[str]) -> Tuple[List[Dict[str, Any]], int, int]:
    """检查一组命令行参数，返回 (逐目标结果, ERROR 总数, WARN 总数)。"""
    collected: List[Tuple[str, str]] = []
    for arg in targets:
        collected += collect(arg)
    unique = list(dict.fromkeys(collected))
    mods = load_modules()
    results = [check_one(path, kind, mods) for path, kind in unique]
    error_count = sum(len(r["errors"]) for r in results)
    warning_count = sum(len(r["warnings"]) for r in results)
    return results, error_count, warning_count


def main(argv: Optional[List[str]] = None) -> int:
    """跑机检总入口；返回 0（无 ERROR）/ 1（有 ERROR 或没找到目标）。"""
    parser = argparse.ArgumentParser(description="机检总入口：按路径判类型，只统计目标范围内的命中。")
    parser.add_argument("targets", nargs="*", help="SKILL.md、command.md、agent.md 或目录")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)
    results, error_count, warning_count = run(args.targets)
    if args.json:
        print(
            json.dumps(
                {"error_count": error_count, "warning_count": warning_count, "targets": results},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1 if error_count or not results else 0
    if not results:
        print("未找到目标：传 SKILL.md、command.md、agent.md，或含它们的目录")
        return 1
    for r in results:
        if r["errors"]:
            head = f"[FAIL] {r['type']}  {display(r['path'])}"
        elif r["warnings"]:
            head = f"[WARN] {r['type']}  {display(r['path'])}"
        else:
            head = f"[PASS] {r['type']}  {display(r['path'])}"
        print(f"{head}（{len(r['errors'])} ERROR / {len(r['warnings'])} WARN）")
        for m in r["errors"]:
            print(f"    ERROR {m}")
        for m in r["warnings"]:
            print(f"    WARN  {m}")
    summary_level = "FAIL" if error_count else ("WARN" if warning_count else "PASS")
    print(f"\n[{summary_level}] 合计 {len(results)} 个目标：{error_count} ERROR / {warning_count} WARN")
    return 1 if error_count else 0


if __name__ == "__main__":
    sys.exit(main())
