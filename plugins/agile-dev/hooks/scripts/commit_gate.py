#!/usr/bin/env python3
"""agile-dev 提交纪律门禁（PreToolUse: Bash）：git commit 前核对交付纪律的确定性红线。

入口：commit-gate.sh（stdin 是 PreToolUse hook JSON；Claude Code / ZCode 协议同形）。
只拦 `git commit`（push 内容在 commit 时已把过关）。检查项（命中拦截不受 FAILURE_MODE 影响）：
- gate-debt-orphan：暂存新增行出现 `DEBT-<域>-<3位序号>` 标记，但 `docs/debt/README.md`
  台账无对应行 → deny（临时实现须有台账行，无账按隐藏债返工）。
- gate-artifact-process：暂存 `.claude/specs/` `.claude/plans/` `.claude/todo/` → deny
  （过程产物不入库，tracked 文档也不得引用）。
- gate-local-config：暂存 `project.local` / `*.local` / `.env`、`.env.*` / `.mcp.json`
  （`.mcp.json.example` 豁免）→ deny（机器私有配置/凭据载体，约定 gitignore）。
- gate-build-artifact：暂存 `target/` `dist/` `build/` `node_modules/` `__pycache__/` 段
  → 不拦，additionalContext 提醒确认 gitignore（库项目可能故意提交构建物）。
- gate-ai-trailer：`-m` 提交信息含 AI 署名 trailer（Co-Authored-By Claude/AI、
  Generated with …、🤖）→ deny（提交规范）。
- 基础设施异常 → `AGILE_DEV_DEBT_GATE_FAILURE_MODE`：open（默认）静默放行；strict deny。
- 每次运行原子写状态 `.claude/hook-status/agile-dev-commit-gate.json`（文件名含插件与 hook，直接查看即可）。
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

FAILURE_MODE_ENV = "AGILE_DEV_DEBT_GATE_FAILURE_MODE"
HOOK_EVENT = "PreToolUse"
STACK = "agile-dev"
GATE_NAME = "agile-dev-commit-gate"

DEBT_MARKER = re.compile(r"\bDEBT-[a-z][a-z0-9-]*-\d{3}\b")
DEBT_LEDGER = ("docs", "debt", "README.md")

# 过程产物目录（gitignore 产物，禁入库）；机器私有配置文件名模式（凭据载体，禁入库）。
PROCESS_DIRS = {".claude/specs", ".claude/plans", ".claude/todo"}
BUILD_DIRS = {"target", "dist", "build", "node_modules", "__pycache__"}
AI_TRAILER = re.compile(
    r"(Co-Authored-By:\s*(Claude|Anthropic|claude[.\-]ai|AI)\b)|(Generated with\s*(\[?Claude|.*Claude Code))|🤖"
)


def is_zcode() -> bool:
    """ZCode 注入 ZCODE_PLUGIN_ID/ROOT；Claude Code 不注入。"""
    return bool(os.environ.get("ZCODE_PLUGIN_ID") or os.environ.get("ZCODE_PLUGIN_ROOT"))


def project_root(payload: dict | None = None) -> Path:
    """状态/仓库落点：git 仓库根 > payload cwd > CLAUDE/ZCODE_PROJECT_DIR > 当前目录。

    状态归仓库根——会话工作在子目录时状态不散落。
    """
    base = None
    if isinstance(payload, dict):
        cwd_value = payload.get("cwd")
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


def write_status(root: Path, fields: dict) -> None:
    """门禁状态原子落盘 `.claude/hook-status/agile-dev-commit-gate.json`；失败静默。"""
    try:
        status_dir = root / ".claude" / "hook-status"
        status_dir.mkdir(parents=True, exist_ok=True)
        target = status_dir / f"{GATE_NAME}.json"
        tmp = target.parent / f"{target.name}.{os.getpid()}.tmp"
        doc = {"recordedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        doc.update(fields)
        tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, target)
    except Exception:
        pass


def strict_enabled() -> bool:
    """strict：引擎基础设施异常时 deny（project.local opt-in，默认 open 静默放行）。"""
    return os.environ.get(FAILURE_MODE_ENV, "").strip().lower() == "strict"


def deny(reason: str) -> int:
    """PreToolUse deny：Claude Code / ZCode 协议同形（permissionDecision JSON）。"""
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": HOOK_EVENT,
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            },
            ensure_ascii=False,
        )
    )
    return 0


def allow_with(context: str) -> int:
    """放行 + additionalContext（非阻断提醒）。"""
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": HOOK_EVENT,
                    "additionalContext": context,
                }
            },
            ensure_ascii=False,
        )
    )
    return 0


def infra_fail() -> int:
    """基础设施异常出口：open 静默放行；strict deny（两边协议同形）。"""
    if not strict_enabled():
        return 0
    return deny(
        f"提交纪律门禁引擎异常，本次检查未完成；已按 strict 拦截"
        f"（设 {FAILURE_MODE_ENV}=open 恢复静默放行，或修复后重试）"
    )


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess | None:
    """跑只读 git 命令；失败返回 None（交由 infra_fail 分流）。"""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "-c", "core.quotepath=off", *args],
            capture_output=True, text=True, timeout=15,
        )
        return out if out.returncode == 0 else None
    except Exception:
        return None


def staged_paths(patch: str) -> list[str]:
    """暂存文件路径清单（diff 头解析；/dev/null 跳过）。"""
    paths: list[str] = []
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            paths.append(line[6:])
    return paths


def staged_added_lines(patch: str) -> list[str]:
    """暂存新增行内容（去 `+` 前缀）。"""
    return [
        line[1:]
        for line in patch.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]


def is_local_config(path: str) -> bool:
    """机器私有配置/凭据载体：project.local、*.local、.env(.x)、.mcp.json（example 豁免）。"""
    name = PurePosixPath(path).name
    if name == ".mcp.json.example":
        return False
    if name == "project.local" or name.endswith(".local"):
        return True
    if name == ".env" or name.startswith(".env."):
        return True
    return name == ".mcp.json"


def has_segment(path: str, segments: set[str]) -> bool:
    """路径是否含任一目录段。"""
    return bool(segments.intersection(PurePosixPath(path).parts)) or any(
        f"/{seg}/" in f"/{path.strip('/')}/" for seg in segments if "/" in seg
    )


def debt_violations(repo: Path, added_lines: list[str]) -> list[str]:
    """暂存 DEBT 标记中台账缺失的 ID（台账读工作区版本，同批提交台账即可通过）。"""
    markers = sorted({m.group(0) for line in added_lines for m in DEBT_MARKER.finditer(line)})
    if not markers:
        return []
    ledger = repo.joinpath(*DEBT_LEDGER)
    try:
        ledger_text = ledger.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return markers
    return [m for m in markers if m not in ledger_text]


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    root = project_root(payload)
    tool_input = payload.get("tool_input")
    command = tool_input.get("command", "") if isinstance(tool_input, dict) else ""
    if not isinstance(command, str) or not re.search(r"\bgit\s+commit\b", command):
        return 0

    diff = run_git(root, ["diff", "--cached", "-U0"])
    if diff is None:
        host = "zcode" if is_zcode() else "claude"
        write_status(root, {"hook": "commit-gate", "stack": STACK, "outcome": "infra-error",
                            "violations": [], "warnings": [], "hostTool": host})
        return infra_fail()

    paths = staged_paths(diff.stdout)
    added = staged_added_lines(diff.stdout)
    host = "zcode" if is_zcode() else "claude"

    violations: list[str] = []
    # 1) DEBT 台账闭环
    orphan = debt_violations(root, added)
    for debt_id in orphan:
        violations.append(
            f"[gate-debt-orphan] {debt_id} 无台账行：在 docs/debt/README.md 加一行"
            "（ID|债务|类型|证据|维护成本|偿还策略|状态|复审），无账按隐藏债返工"
        )
    # 2) 过程产物 / 3) 机器私有配置
    for path in paths:
        if any(path == d or path.startswith(f"{d}/") for d in PROCESS_DIRS):
            violations.append(f"[gate-artifact-process] {path} 是过程产物，不入库也不被 tracked 文档引用")
        if is_local_config(path):
            violations.append(f"[gate-local-config] {path} 是机器私有配置/凭据载体，进 project.local 体系并 gitignore")
    build_paths = [p for p in paths if has_segment(p, BUILD_DIRS)]
    # 4) AI 署名 trailer
    if AI_TRAILER.search(command):
        violations.append("[gate-ai-trailer] 提交信息带 AI 署名 trailer（提交规范禁止），去掉后重提")

    if violations:
        write_status(root, {"hook": "commit-gate", "stack": STACK, "outcome": "blocked",
                            "violations": violations, "warnings": build_paths, "hostTool": host})
        listing = "\n".join(f"- {v}" for v in violations)
        return deny(f"agile-dev 提交纪律门禁：{len(violations)} 项不满足，禁止提交：\n{listing}")

    write_status(root, {"hook": "commit-gate", "stack": STACK, "outcome": "clean",
                        "violations": [], "warnings": build_paths, "hostTool": host})
    if build_paths:
        listing = "\n".join(f"- {p}" for p in build_paths)
        return allow_with(f"提交纪律门禁提醒（不拦截）：以下暂存文件疑似构建产物，确认是否该进 gitignore：\n{listing}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        # 引擎自身异常走 FAILURE_MODE 分流（open 静默 / strict deny），不抛不阻塞。
        try:
            sys.exit(infra_fail())
        except SystemExit:
            raise
        except Exception:
            sys.exit(0)
