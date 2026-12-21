#!/usr/bin/env python3
"""跨会话提交污染拦截（pre-commit 门禁之一）。

问题背景：多个 Claude Code 会话共用同一工作区与同一 git 暂存区，A 会话未提交的改动
会经三条路径混进 B 会话的提交：git add -A 扫入、共享 index（A 已暂存未提交，B 的
git commit 提交整个暂存区）、release.sh 的 amend 流程。本脚本在提交点核对「暂存文件
的最后编辑会话」，与当前提交会话不一致即拦截。

数据源：harness 项目级观测日志的 edit-post 事件（含会话短号 / 仓库根 / 文件绝对路径），
默认扫仓库根下 .claude/logs/observation/events.log 与同目录最新一份 events-*.log（跨月兜底）。

用法：python3 scripts/commit-scope-guard.py   （由 .githooks/pre-commit 调用）
环境变量：
  CLAUDE_CODE_SESSION_ID       当前会话 ID（Claude Code 的 Bash 环境自带）
  NEXUSOPS_ALLOW_CROSS_SESSION =1 时放行但打印提醒（确认要连带提交时用）
  NEXUSOPS_COMMIT_SCOPE_LOG    覆盖观测日志路径（测试用）
退出码：0 放行；1 拦截；2 用法错误。

放行（尽力归因，失败不拦）：人工终端提交（无 CLAUDE_CODE_SESSION_ID）、文件归因不到
任何会话、观测日志缺失或解析异常、NEXUSOPS_ALLOW_CROSS_SESSION=1、脚本自身异常。

已知边界：经 bash 工具改写文件（sed / 格式化脚本）不产生 edit-post 事件，归因不到
会话 → 放行；edit-post 之后文件又被无事件写入改过（mtime 晚于事件）→ 归因视为已被
覆盖，放行（生成文件如 docs 索引、jq 改写的清单不误拦）。本脚本是尽力而为的门，不是
完备的归属系统；裁定背景见 docs/decisions/adr-20261128-commit-scope-guard.md。
"""

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def _norm(path: str) -> str:
    """归一路径分隔符（Windows 反斜杠转正斜杠）后比较，跨平台安全。"""
    return path.replace("\\", "/")


def _git(args: List[str]) -> str:
    """执行 git 子命令返回 stdout；失败抛 CalledProcessError 由调用方兜底。"""
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def staged_files() -> List[str]:
    """取暂存区文件清单（相对仓库根，含新增 / 修改 / 删除 / 重命名两侧路径）。"""
    out = _git(["diff", "--cached", "--name-only", "-z"])
    return [f for f in out.split("\0") if f]


def observation_log_paths(override: Optional[str], repo_root: str) -> List[Path]:
    """收集待扫描的观测日志：项目级 .claude/logs/observation 主日志 + 最新月份轮转文件（存在才收）。"""
    if override:
        return [Path(override)]
    log_dir = Path(repo_root) / ".claude" / "logs" / "observation"
    paths = []
    main = log_dir / "events.log"
    if main.is_file():
        paths.append(main)
    rotated = sorted(log_dir.glob("events-*.log"))
    if rotated:
        paths.append(rotated[-1])
    return paths


def build_ownership(log_paths: List[Path], repo_root: str) -> Dict[str, Tuple[str, str]]:
    """扫描观测日志建「文件绝对路径 → (最后编辑时间, 会话短号)」映射。

    日志行格式：`时间 | 事件 | 会话短号 | 仓库根 | 工具 | 文件绝对路径 | err=…`；
    只收本仓库（repo_root 一致）的 edit-post 事件，同文件多次编辑取时间最新一条，
    解析不了的行跳过不中断（尽力归因）。
    """
    repo = _norm(repo_root)
    owner: Dict[str, Tuple[str, str]] = {}
    for log in log_paths:
        try:
            text = log.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            parts = line.split(" | ")
            if len(parts) < 6 or parts[1] != "edit-post":
                continue
            if _norm(parts[3]) != repo:
                continue
            ts, sid, path = parts[0], parts[2], _norm(parts[-2])
            prev = owner.get(path)
            if prev is None or ts > prev[0]:
                owner[path] = (ts, sid)
    return owner


def _event_epoch(ts: str) -> float:
    """把日志时间串（本地时区 `YYYY-MM-DD HH:MM:SS`）转 epoch；解析失败返回 -inf（视为远古）。"""
    try:
        return datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").timestamp()
    except ValueError:
        return float("-inf")


def _attribution_stale(abs_path: str, ts: str) -> bool:
    """归因事件之后文件又被无事件的写入（bash 工具 / CLI 再生 / 格式化器）改写过 → 归因失效。

    比较文件 mtime 与事件时间：mtime 更新说明存在后续写入（edit-post 只在 Edit/Write
    工具落地时记录），此时视为归因不到，放行。mtime 取不到（文件已删除）不判过期。
    """
    try:
        return os.stat(abs_path).st_mtime > _event_epoch(ts) + 1
    except OSError:
        return False


def foreign_files(
    staged: List[str], ownership: Dict[str, Tuple[str, str]], repo_root: str, sid: str
) -> Dict[str, List[Tuple[str, str]]]:
    """筛出暂存区里「最后编辑会话 ≠ 当前会话」的文件，按归属会话分组返回。

    归因已被后续无事件写入覆盖的文件（见 _attribution_stale）不判为异会话。
    """
    repo = _norm(repo_root)
    foreign: Dict[str, List[Tuple[str, str]]] = {}
    for rel in staged:
        entry = ownership.get(f"{repo}/{_norm(rel)}")
        if entry and entry[1] != sid and not _attribution_stale(f"{repo}/{_norm(rel)}", entry[0]):
            foreign.setdefault(entry[1], []).append((rel, entry[0]))
    return foreign


def _report(foreign: Dict[str, List[Tuple[str, str]]]) -> str:
    """把拦截 / 提醒内容排成给人看的文本（结论在前、下一步在后）。"""
    lines = ["本次提交会带上其他会话正在改的文件："]
    for other_sid in sorted(foreign):
        for rel, ts in foreign[other_sid]:
            lines.append(f"  - {rel}（最后编辑会话 {other_sid}，{ts}）")
    lines += [
        "下一步二选一：",
        "  1) 只提交本会话的改动：git restore --staged <上面这些文件>，再重新提交",
        "  2) 确认就要连带提交（如接手收尾）：NEXUSOPS_ALLOW_CROSS_SESSION=1 git commit …",
    ]
    return "\n".join(lines)


def main(argv: List[str]) -> int:
    """入口：核对暂存文件归属；返回退出码（0 放行 / 1 拦截 / 2 用法错误）。"""
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if argv:
        print(f"未知参数：{argv}（本脚本无参数，用法见 --help）", file=sys.stderr)
        return 2

    sid_full = os.environ.get("CLAUDE_CODE_SESSION_ID", "").strip()
    if not sid_full:
        return 0  # 人工终端提交（无会话环境），放行
    sid = sid_full[:8]

    try:
        staged = staged_files()
        if not staged:
            return 0
        repo_root = _git(["rev-parse", "--show-toplevel"]).strip()
    except (subprocess.CalledProcessError, OSError):
        return 0  # git 侧拿不到输入（不在仓库 / 意外）——放行，不抢 git 自己的报错

    override = os.environ.get("NEXUSOPS_COMMIT_SCOPE_LOG") or None
    ownership = build_ownership(observation_log_paths(override, repo_root), repo_root)
    foreign = foreign_files(staged, ownership, repo_root, sid)
    if not foreign:
        return 0

    if os.environ.get("NEXUSOPS_ALLOW_CROSS_SESSION", "") == "1":
        print("提醒：本次提交带上了其他会话改过的文件（NEXUSOPS_ALLOW_CROSS_SESSION 显式放行）。", file=sys.stderr)
        print(_report(foreign), file=sys.stderr)
        return 0

    print(_report(foreign), file=sys.stderr)
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # noqa: BLE001 —— 门自身异常必须放行，不能把所有提交砖死
        print(f"提交归属核对未执行（{e}），本道门放行", file=sys.stderr)
        sys.exit(0)
