#!/usr/bin/env python3
"""security Git 凭据门禁（PreToolUse: Bash）：git commit/push 前扫描确定性高危凭据。

入口：git-gate.sh（stdin 是 PreToolUse hook JSON；Claude Code / ZCode 协议同形）。
- `git commit` → 扫暂存区新增行（`git diff --cached -U0`）；
  `git push` → 扫待推送提交新增行（`git log --patch -U0 @{u}..HEAD`；无 upstream 放行并记状态）。
- 命中 → `permissionDecision: "deny"` + 规则 ID/文件:行/修复指引（命中拦截不受 FAILURE_MODE 影响）。
- 基础设施异常（git 不可用等）→ `SECURITY_GIT_GATE_FAILURE_MODE`：
  open（默认）静默放行；strict 输出明确原因 deny（可临时改 open 解锁）。
- 占位符豁免：行含 `<` / `${` / `os.environ` / `getenv` / `process.env` / `your-` /
  `xxx` / `CHANGE_ME` / `placeholder` / `example` / `dummy` 视为非真实凭据。
- 每次运行原子写状态 `.claude/hook-status/security-git-gate.json`（文件名含插件与 hook，直接查看即可）。
- 非 git commit/push 命令不处理，静默放行。
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

FAILURE_MODE_ENV = "SECURITY_GIT_GATE_FAILURE_MODE"
HOOK_EVENT = "PreToolUse"
STACK = "security"
GATE_NAME = "security-git-gate"

# 确定性高危模式：只收高信号规则（B 级拦截必须确定性，宁缺勿滥防误报）。
PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("sec-cred-private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "私钥文件内容"),
    (
        "sec-cred-credential-assign",
        # 不带前导 \b：DB_PASSWORD / SECRET_KEY 这类下划线前缀命名才是常见形态；
        # 紧跟 `\s*[:=]` 的约束已排除 tokenizer 等包含词的误报。
        re.compile(
            r"(?i)(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|secret[_-]?key)"
            r"\s*[:=]\s*[\"'][^\"']{8,}[\"']"
        ),
        "疑似硬编码凭据赋值",
    ),
    ("sec-cred-aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}"), "AWS AccessKeyId"),
    ("sec-cred-aliyun-access-key", re.compile(r"LTAI[0-9A-Za-z]{12,}"), "阿里云 AccessKey"),
    (
        "sec-cred-jwt",
        re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),
        "JWT 令牌",
    ),
    (
        "sec-cred-slack-webhook",
        re.compile(r"hooks\.slack\.com/services/T[0-9A-Za-z]+/B[0-9A-Za-z]+/[0-9A-Za-z]+"),
        "Slack Webhook 地址",
    ),
]

# 占位符豁免子串：命中任一即视为非真实凭据（文档示例/环境引用/模板占位）。
PLACEHOLDER_MARKS = (
    "<", "${", "os.environ", "getenv", "process.env", "your-", "your_",
    "xxx", "CHANGE_ME", "changeme", "placeholder", "example", "dummy",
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
    """门禁状态原子落盘 `.claude/hook-status/security-git-gate.json`；失败静默。"""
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


def infra_fail() -> int:
    """基础设施异常出口：open 静默放行；strict deny（两边协议同形，无需分支）。"""
    if not strict_enabled():
        return 0
    return deny(
        f"security 凭据门禁引擎异常，本次检查未完成；已按 strict 拦截"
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


def scan_added_lines(patch: str) -> list[tuple[str, str, int, str]]:
    """解析 unified patch 新增行 → (规则 ID, 文件, 新文件行号, 证据行)。"""
    hits: list[tuple[str, str, int, str]] = []
    file_path = ""
    new_line = 0
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            file_path = line[6:]
        elif line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            new_line = int(match.group(1)) if match else 0
        elif line.startswith("+") and not line.startswith("+++"):
            content = line[1:]
            if any(mark in content for mark in PLACEHOLDER_MARKS):
                new_line += 1
                continue
            for rule_id, pattern, label in PATTERNS:
                if pattern.search(content):
                    hits.append((rule_id, file_path, new_line, label))
            new_line += 1
    return hits


def gate_command(command: str) -> str | None:
    """识别门禁目标：commit 扫暂存区；push 扫待推送提交。其余返回 None。"""
    if re.search(r"\bgit\s+commit\b", command):
        return "commit"
    if re.search(r"\bgit\s+push\b", command):
        return "push"
    return None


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
    if not isinstance(command, str) or not command:
        return 0
    scope = gate_command(command)
    if scope is None:
        return 0

    if scope == "commit":
        diff = run_git(root, ["diff", "--cached", "-U0"])
        if diff is None:
            write_status(root, {"hook": "git-gate", "stack": STACK, "outcome": "infra-error",
                                "scope": scope, "hits": 0, "ruleIds": [], "hostTool": "zcode" if is_zcode() else "claude"})
            return infra_fail()
        patch = diff.stdout
    else:
        upstream = run_git(root, ["rev-parse", "--abbrev-ref", "@{u}"])
        if upstream is None or not upstream.stdout.strip():
            # 无 upstream（新分支未跟踪远端）：无可扫范围，放行并记录。
            write_status(root, {"hook": "git-gate", "stack": STACK, "outcome": "skipped-no-upstream",
                                "scope": scope, "hits": 0, "ruleIds": [], "hostTool": "zcode" if is_zcode() else "claude"})
            return 0
        log = run_git(root, ["log", "--patch", "-U0", "@{u}..HEAD"])
        if log is None:
            write_status(root, {"hook": "git-gate", "stack": STACK, "outcome": "infra-error",
                                "scope": scope, "hits": 0, "ruleIds": [], "hostTool": "zcode" if is_zcode() else "claude"})
            return infra_fail()
        patch = log.stdout

    hits = scan_added_lines(patch)
    rule_ids = sorted({h[0] for h in hits})
    host = "zcode" if is_zcode() else "claude"
    if hits:
        lines = "\n".join(f"- [{rid}] {path}:{line} {label}" for rid, path, line, label in hits)
        write_status(root, {"hook": "git-gate", "stack": STACK, "outcome": "blocked",
                            "scope": scope, "hits": len(hits), "ruleIds": rule_ids, "hostTool": host})
        return deny(
            f"security 凭据门禁：{scope} 内容命中 {len(hits)} 处确定性高危凭据，禁止提交：\n{lines}\n"
            "修复：移除真实凭据，改从 project.local / 环境变量注入（仓库 plugin-config 约定）；"
            "已入库历史另行轮换泄露的密钥。"
        )
    write_status(root, {"hook": "git-gate", "stack": STACK, "outcome": "clean",
                        "scope": scope, "hits": 0, "ruleIds": [], "hostTool": host})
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
