#!/usr/bin/env python3
"""java Stop 收尾复查：轮次结束时对工作区未提交改动跑同一套 lint 引擎。

入口：java-stop-review.sh（stdin 是 Stop hook JSON；Claude Code / ZCode 同协议）。
- `stop_hook_active=true`（本轮已因本复查续跑过）→ 只记状态不再拦，防循环；
  ZCode 侧另有连续 3 次续跑上限兜底。
- 未提交改动存在 B 红线 → `{"decision":"block","reason":…}` 续跑一轮修复。
- 仅 W 提醒 → `hookSpecificOutput.additionalContext` 注入知悉；干净 → 静默。
- 每次运行原子写 `.claude/hook-status/java-stop-review.json`（文件名含插件与 hook，直接查看即可）。
- 改动范围 = git 工作区未提交改动（含未跟踪文件），与会话边界无关；
  命中扩展名文件 >50 时只报计数（性能护栏）。
- 复查器自身异常一律静默 exit 0（复查不做硬拦，绝不把会话锁死；FAILURE_MODE 不适用于此）。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# 按文件路径加载本插件引擎（唯一模块名，避免与其他插件同名 lint 模块串号）。
import importlib.util  # noqa: E402

_engine_spec = importlib.util.spec_from_file_location(
    "java_lint_engine", Path(__file__).resolve().parent / "lint.py"
)
lint = importlib.util.module_from_spec(_engine_spec)
sys.modules[_engine_spec.name] = lint
_engine_spec.loader.exec_module(lint)  # noqa: E402  (复用 RULES / run_file / format_report，零规则复制)

STACK = "java"
MAX_FILES = 50
HOOK_EVENT = "Stop"


def rule_exts() -> tuple[str, ...]:
    """全部规则的扩展名并集（Stop 复查按扩展名筛改动文件）。"""
    exts: set[str] = set()
    for rule in lint.RULES:
        exts.update(rule.exts)
    return tuple(exts)


def project_root(payload: dict) -> Path:
    """hook 状态落点：git 仓库根 > payload cwd > CLAUDE/ZCODE_PROJECT_DIR > 当前目录。

    状态归仓库根——会话工作在子目录时状态不散落（取未提交改动也以仓库根为准）。
    """
    base = None
    cwd_value = payload.get("cwd") if isinstance(payload, dict) else None
    if isinstance(cwd_value, str) and cwd_value:
        base = Path(cwd_value)
    if base is None:
        for key in ("CLAUDE_PROJECT_DIR", "ZCODE_PROJECT_DIR"):
            value = os.environ.get(key)
            if value:
                base = Path(value)
                break
    if base is None:
        base = Path.cwd()
    try:
        out = subprocess.run(
            ["git", "-C", str(base), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except Exception:
        pass
    return base


def git_repo(root: Path) -> Path | None:
    """git 仓库根（未提交改动路径相对仓库根打印）；非 git 环境返回 None。"""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=10,
        )
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except Exception:
        pass
    return None


def changed_files(repo: Path) -> list[Path]:
    """工作区未提交改动（含未跟踪；删除的不复查）。quotepath=off 保中文路径可读。"""
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "-c", "core.quotepath=off", "status", "--porcelain", "-uall"],
            capture_output=True, text=True, timeout=10,
        )
        if out.returncode != 0:
            return []
    except Exception:
        return []
    files: list[Path] = []
    for line in out.stdout.splitlines():
        if len(line) < 4:
            continue
        x, y, raw = line[0], line[1], line[3:]
        if raw.startswith('"') and raw.endswith('"'):
            raw = raw[1:-1].replace('\\"', '"')
        if " -> " in raw:
            raw = raw.split(" -> ", 1)[1]
        if x == "D" or y == "D":
            continue
        files.append(repo / raw)
    return files


def write_status(root: Path, fields: dict) -> None:
    """复查状态原子落盘 `.claude/hook-status/java-stop-review.json`；失败静默。"""
    try:
        status_dir = root / ".claude" / "hook-status"
        status_dir.mkdir(parents=True, exist_ok=True)
        target = status_dir / "java-stop-review.json"
        tmp = target.parent / f"{target.name}.{os.getpid()}.tmp"
        doc = {"recordedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        doc.update(fields)
        tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, target)
    except Exception:
        pass


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    root = project_root(payload)

    if payload.get("stop_hook_active"):
        # 循环护栏：本轮已续跑过一次，只记状态不再拦。
        write_status(root, {"hook": "stop-review", "stack": STACK, "outcome": "skipped-loop-guard",
                            "red": 0, "warn": 0, "ruleIds": [], "hostTool": lint.lint_core.host_tool()})
        return 0

    repo = git_repo(root)
    if repo is None:
        return 0
    skip_suffixes = lint.lint_core.SKIP_SUFFIXES
    exts = rule_exts()
    candidates = [
        p for p in changed_files(repo)
        if p.is_file() and not p.name.lower().endswith(skip_suffixes)
        and str(p).lower().endswith(exts)
    ]
    scanned = candidates[:MAX_FILES]
    truncated = len(candidates) > MAX_FILES

    red = warn = 0
    reports: list[str] = []
    rule_ids: list[str] = []
    for path in scanned:
        hits = lint.lint_core.run_file(path, lint.RULES)
        if not hits:
            continue
        red += sum(1 for h in hits if h.sev == "B")
        warn += sum(1 for h in hits if h.sev != "B")
        rule_ids.extend(lint.lint_core.rule_id_of(lint.RULES, h.code) for h in hits)
        reports.append(lint.lint_core.format_report(path, hits, lint.RULES))
    report = "\n".join(reports)
    if truncated:
        report = f"（改动较多，仅复查前 {MAX_FILES} 个文件）\n" + report

    if red:
        write_status(root, {"hook": "stop-review", "stack": STACK, "outcome": "blocked",
                            "red": red, "warn": warn, "ruleIds": rule_ids,
                            "hostTool": lint.lint_core.host_tool()})
        print(json.dumps({
            "decision": "block",
            "reason": (
                f"java 收尾复查：工作区未提交改动里有 {red} 条 lint 红线未修，"
                "先修复再结束（修复后复查自动通过）：\n" + report
            ),
        }, ensure_ascii=False))
        return 0

    write_status(root, {"hook": "stop-review", "stack": STACK,
                        "outcome": "warn" if warn else "clean",
                        "red": 0, "warn": warn, "ruleIds": rule_ids,
                        "hostTool": lint.lint_core.host_tool()})
    if warn:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": HOOK_EVENT,
                "additionalContext": f"java 收尾复查：{warn} 条非红线提醒（可酌情处理）：\n" + report,
            }
        }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        # 复查器自身失败静默放行：Stop 复查不做硬拦，绝不锁死会话。
        sys.exit(0)
