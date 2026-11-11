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
  - 解析失败 → 静默 exit 0；引擎基础设施异常 → `JAVA_LINT_FAILURE_MODE` 分流：
    open（默认，project.local 可配）静默放行；strict 输出明确原因后按工具语义拦截。
- 每次 hook 运行原子写状态 `.claude/hook-status/java-post-lint.json`（文件名含插件与 hook，直接查看即可）。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable

HOOK_EVENT = "PostToolUse"
FAILURE_MODE_ENV = "JAVA_LINT_FAILURE_MODE"
SKIP_DIRS = {
    "__pycache__", ".git", ".venv", "venv", "node_modules", ".idea",
    "target", "build", "dist", "generated-sources", ".gradle", ".mvn",
}
# 生成物排除：压缩产物 / sourcemap 不审（内容非手写源码，命中全是噪声）。
SKIP_SUFFIXES = (".min.js", ".min.css", ".map")


@dataclass(frozen=True)
class Hit:
    """一条命中：行号 + 短码 + 明确修复指令 + 档位（输出时短码翻译成全局 ID）。"""

    line: int
    code: str
    msg: str
    sev: str = "B"


@dataclass(frozen=True)
class Rule:
    """规则声明。`id` 全局唯一；`scope`/`exclude` 为路径片段，引擎统一过滤。

    `ast_check`（可选，探测后取用）：tree-sitter 可用时的精查路径，签名 `(path, tree, text)`；
    可用则**替代** `check`（防双报），AST 路径异常自动回退 `check`。未装 tree-sitter 时仅走 `check`。
    """

    id: str
    code: str
    sev: str
    exts: tuple[str, ...]
    check: Callable[[Path, str], Iterable[Hit]]
    scope: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()
    ast_check: Callable[[Path, Any, str], Iterable[Hit]] | None = None


# tree-sitter 探测后取用（可选增强，PREREQUISITES.md 登记）：进程内探测一次缓存结果；
# 未安装 / API 形态不符 → None，全部规则走正则路径（hook 失败静默红线的降级面）。
_TS_STATE: dict = {"parser": None, "probed": False}


def java_parser() -> Any | None:
    """tree-sitter-java Parser（懒探测，进程内缓存）；不可用返回 None。"""
    if _TS_STATE["probed"]:
        return _TS_STATE["parser"]
    _TS_STATE["probed"] = True
    try:
        import tree_sitter
        import tree_sitter_java

        lang = tree_sitter.Language(tree_sitter_java.language())
        try:
            parser = tree_sitter.Parser(lang)  # tree-sitter >= 0.22
        except TypeError:
            parser = tree_sitter.Parser()
            parser.set_language(lang)  # 旧版 API 兜底
        _TS_STATE["parser"] = parser
    except Exception:
        _TS_STATE["parser"] = None
    return _TS_STATE["parser"]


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
    """跑一个文件的全部适用规则；单规则异常不拖垮其他规则。

    有规则声明 ast_check 且 tree-sitter 可用 → 整文件 parse 一次共享 Tree（AST 精查替代正则，
    AST 路径异常回退该规则的 check）；否则全部走 check（fallback 是默认路径）。
    """
    if norm_path(path).lower().endswith(SKIP_SUFFIXES):
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return []
    parser = java_parser() if any(rule.ast_check for rule in rules) else None
    tree = None
    if parser is not None:
        try:
            tree = parser.parse(text.encode("utf-8"))
        except Exception:
            tree = None
    hits: list[Hit] = []
    for rule in rules:
        if not str(path).lower().endswith(rule.exts):
            continue
        if rule.scope and not matches_any(path, rule.scope):
            continue
        if rule.exclude and matches_any(path, rule.exclude):
            continue
        if rule.ast_check is not None and tree is not None:
            try:
                hits.extend(rule.ast_check(path, tree, text))
                continue
            except Exception:
                pass  # AST 路径异常 → 回退该规则的 check，不丢检查
        try:
            hits.extend(rule.check(path, text))
        except Exception:
            continue
    return sorted(hits, key=lambda h: (h.line, h.code))


def iter_files(targets: list[str]) -> Iterable[Path]:
    """展开 CLI 目标：文件直接产出，目录递归并跳过构建/缓存目录与生成物后缀。"""
    for target in targets:
        p = Path(target)
        if p.is_file():
            yield p
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for name in files:
                    if not name.lower().endswith(SKIP_SUFFIXES):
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


def host_tool() -> str:
    """状态记录用：当前宿主工具。"""
    return "zcode" if is_zcode() else "claude"


def project_root(payload: dict | None = None) -> Path:
    """hook 状态落点：git 仓库根 > payload cwd > CLAUDE/ZCODE_PROJECT_DIR > 当前目录。

    状态归仓库根——会话工作在子目录时状态不散落（stop-review 取未提交改动也以仓库根为准）。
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


def write_hook_status(root: Path, fields: dict) -> None:
    """hook 状态原子落盘 `.claude/hook-status/java-post-lint.json`；失败静默（绝不影响模型）。"""
    try:
        status_dir = root / ".claude" / "hook-status"
        status_dir.mkdir(parents=True, exist_ok=True)
        target = status_dir / "java-post-lint.json"
        # tmp 带 pid：并行会话同项目并发写不互相覆盖临时文件（终文件=最后完成者，语义不变）。
        tmp = target.parent / f"{target.name}.{os.getpid()}.tmp"
        doc = {"recordedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        doc.update(fields)
        tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, target)
    except Exception:
        pass


def strict_enabled() -> bool:
    """strict：引擎基础设施异常时给出明确拦截反馈（project.local opt-in，默认 open 静默放行）。"""
    return os.environ.get(FAILURE_MODE_ENV, "").strip().lower() == "strict"


def infra_fail_exit(label: str) -> int:
    """基础设施异常出口：open 静默放行（默认红线）；strict 按工具语义输出明确原因后拦截。

    命中规则的拦截不受此开关影响——那是 hook 正常工作；这里只管「引擎自己挂了」怎么办。
    """
    if not strict_enabled():
        return 0
    msg = f"{label} lint 引擎异常，本次检查未完成"
    try:
        if is_zcode():
            print(
                json.dumps(
                    {
                        "hookSpecificOutput": {
                            "hookEventName": HOOK_EVENT,
                            "additionalContext": (
                                msg + f"（{FAILURE_MODE_ENV}=strict 模式提示，非阻塞；"
                                "修复引擎或改为 open 恢复静默）"
                            ),
                        }
                    },
                    ensure_ascii=False,
                )
            )
            return 0
        sys.stderr.write(msg + f"；已按 strict 拦截（设 {FAILURE_MODE_ENV}=open 恢复静默放行）\n")
        return 2
    except Exception:
        return 0


def run_hook(rules: tuple[Rule, ...], label: str) -> int:
    """PostToolUse：同一份检测结果按工具能力分流输出，并落状态文件。"""
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return 0
    if not isinstance(payload, dict):
        return 0
    root = project_root(payload)
    raw_path = extract_file_path(payload)
    if not raw_path:
        return 0
    path = Path(raw_path.replace("\\", "/"))
    if not path.is_file():
        return 0
    hits = run_file(path, rules)

    red = sum(1 for h in hits if h.sev == "B")
    warn = len(hits) - red
    outcome = "red" if red else ("warn" if warn else "clean")
    # 状态只对真实 hook 调用记录：两宿主 stdin 必带 cwd；合成 payload（单测）不带 → 跳过落盘。
    if isinstance(payload.get("cwd"), str) and payload["cwd"]:
        write_hook_status(
            root,
            {
                "hook": "post-lint",
                "stack": label,
                "outcome": outcome,
                "file": norm_path(path),
                "red": red,
                "warn": warn,
                "ruleIds": [rule_id_of(rules, h.code) for h in hits],
                "hostTool": host_tool(),
            },
        )
    if not hits:
        return 0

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
