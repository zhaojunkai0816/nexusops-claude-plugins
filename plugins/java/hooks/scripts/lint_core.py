#!/usr/bin/env python3
"""java lint 通用引擎：类型、路径过滤、CLI / hook 协议。

规则本体在 `rules_java.py`（一条规则一个函数）；本文件不包含任何具体规则。
规则 ID 全局唯一：`java-<规则名>`（如 `java-controller-doc`），输出与代码注释都用它；
短码 J01…J20 只作插件内索引；全局登记见 `docs/references/lint-rules.md`。

两种入口（由 lint.py 调用）：
- CLI：输出 `<档位>\\t<file>:<line>: [<规则 ID>] <提示>`；有 B 退出 1。
- Hook（PostToolUse）：
  - Claude Code：有 B → stderr + exit 2；仅 W → additionalContext + exit 0。
  - ZCode：PostToolUse 只保证 additionalContext → B/W 统一 additionalContext + exit 0。
  - 解析失败/内部异常 → 静默 exit 0。
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable

HOOK_EVENT = "PostToolUse"
SKIP_DIRS = {
    "__pycache__", ".git", ".venv", "venv", "node_modules", ".idea",
    "target", "build", "dist", "generated-sources", ".gradle", ".mvn",
}


@dataclass(frozen=True)
class Hit:
    """一条命中：行号 + 短码 + 明确修复指令 + 档位（输出时短码翻译成全局 ID）。"""

    line: int
    code: str
    msg: str
    sev: str = "B"


@dataclass(frozen=True)
class Rule:
    """规则声明。`id` 全局唯一；`scope`/`exclude` 为路径片段，引擎统一过滤。"""

    id: str
    code: str
    sev: str
    exts: tuple[str, ...]
    check: Callable[[Path, str], Iterable[Hit]]
    scope: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()


def norm_path(path: Path | str) -> str:
    """统一为正斜杠路径（Windows 反斜杠归一）。"""
    return str(path).replace("\\", "/")


def matches_any(path: Path | str, fragments: tuple[str, ...]) -> bool:
    """路径是否命中任一片段：单段按完整组件匹配，多段（如 src/main）按子路径匹配。"""
    if not fragments:
        return False
    p = norm_path(path)
    wrapped = "/" + p.strip("/") + "/"
    parts = set(PurePosixPath(p).parts)
    for frag in fragments:
        frag = frag.strip("/")
        if "/" in frag:
            if f"/{frag}/" in wrapped:
                return True
        elif frag in parts:
            return True
    return False


def rule_id_of(rules: tuple[Rule, ...], code: str) -> str:
    """短码 → 全局唯一规则 ID。"""
    for rule in rules:
        if rule.code == code:
            return rule.id
    return code


def run_file(path: Path, rules: tuple[Rule, ...]) -> list[Hit]:
    """跑一个文件的全部适用规则；单规则异常不拖垮其他规则。"""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return []
    hits: list[Hit] = []
    for rule in rules:
        if not str(path).lower().endswith(rule.exts):
            continue
        if rule.scope and not matches_any(path, rule.scope):
            continue
        if rule.exclude and matches_any(path, rule.exclude):
            continue
        try:
            hits.extend(rule.check(path, text))
        except Exception:
            continue
    return sorted(hits, key=lambda h: (h.line, h.code))


def iter_files(targets: list[str]) -> Iterable[Path]:
    """展开 CLI 目标：文件直接产出，目录递归并跳过构建/缓存目录。"""
    for target in targets:
        p = Path(target)
        if p.is_file():
            yield p
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for name in files:
                    yield Path(root) / name


def format_report(path: Path, hits: list[Hit], rules: tuple[Rule, ...]) -> str:
    """人类/模型可读清单：文件:行 [全局规则 ID] 明确修复指令。"""
    return "\n".join(
        f"{norm_path(path)}:{h.line}: [{rule_id_of(rules, h.code)}] {h.msg}" for h in hits
    ) + "\n"


def run_cli(argv: list[str], rules: tuple[Rule, ...], label: str) -> int:
    """CLI：输出带档位清单；有 B 返回 1。"""
    if not argv:
        sys.stderr.write(f"用法: {label}-lint.sh <file.java|dir>...\n")
        return 0
    report: list[tuple[str, Path, Hit]] = []
    for path in iter_files(argv):
        for hit in run_file(path, rules):
            report.append((hit.sev, path, hit))
    if not report:
        return 0
    for sev, path, hit in report:
        print(f"{sev}\t{norm_path(path)}:{hit.line}: [{rule_id_of(rules, hit.code)}] {hit.msg}")
    return 1 if any(sev == "B" for sev, _, _ in report) else 0


def extract_file_path(payload: dict) -> str:
    """Claude Code 与 ZCode 都用 tool_input.file_path；兼容 path/file 变体。"""
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        for key in ("file_path", "path", "file"):
            value = tool_input.get(key)
            if isinstance(value, str) and value:
                return value
    for key in ("file_path", "path"):
        value = payload.get(key)
        if isinstance(value, str) and value:
            return value
    return ""


def is_zcode() -> bool:
    """ZCode 注入 ZCODE_PLUGIN_ID/ROOT；Claude Code 不注入。"""
    return bool(os.environ.get("ZCODE_PLUGIN_ID") or os.environ.get("ZCODE_PLUGIN_ROOT"))


def run_hook(rules: tuple[Rule, ...], label: str) -> int:
    """PostToolUse：同一份检测结果按工具能力分流输出。"""
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return 0
    if not isinstance(payload, dict):
        return 0
    raw_path = extract_file_path(payload)
    if not raw_path:
        return 0
    path = Path(raw_path.replace("\\", "/"))
    if not path.is_file():
        return 0
    hits = run_file(path, rules)
    if not hits:
        return 0

    red = sum(1 for h in hits if h.sev == "B")
    report = format_report(path, hits, rules)
    if is_zcode():
        header = (
            f"{label} lint 红线（必须修复）：{red} 条\n"
            if red
            else f"{label} lint 提醒（非红线，可酌情处理）\n"
        )
        print(
            json.dumps(
                {"hookSpecificOutput": {"hookEventName": HOOK_EVENT, "additionalContext": header + report}},
                ensure_ascii=False,
            )
        )
        return 0

    if red:
        sys.stderr.write(
            f"{label} lint 发现 {red} 条红线（必须修复；PostToolUse 自动检查，修复后无需重跑）：\n"
        )
        sys.stderr.write(report)
        return 2
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": HOOK_EVENT,
                    "additionalContext": f"{label} lint 提醒（非红线，可酌情处理）：\n" + report,
                }
            },
            ensure_ascii=False,
        )
    )
    return 0


def main(argv: list[str], rules: tuple[Rule, ...], label: str) -> int:
    """统一入口：`--hook` 走 hook 协议；`--cli` 或直接传路径走 CLI。"""
    if len(argv) > 1 and argv[1] == "--hook":
        return run_hook(rules, label)
    if len(argv) > 1 and argv[1] == "--cli":
        return run_cli(argv[2:], rules, label)
    return run_cli(argv[1:], rules, label)
