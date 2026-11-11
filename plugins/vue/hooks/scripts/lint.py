#!/usr/bin/env python3
"""vue lint 引擎：Vue / TS / CSS 静态红线（Claude Code / ZCode 共用）。

规则 ID 全局唯一：`vue-<规则名>`（如 `vue-snowflake-number`）。短码 V01/V02 只作插件内索引。
规则实现位置：本文件 `rule_*` 函数 + `RULES` 注册表；全局登记见 `docs/references/lint-rules.md`。
新增规则 = 写 `rule_<name>` + `RULES` 加一行，不再一规则一 shell 文件。

两种入口：
- CLI：`vue-lint.sh <file|dir>...`；输出 `<档位>\\t<file>:<line>: [<规则 ID>] <提示>`，有 B 退出 1。
- Hook：`vue-lint-hook.sh`（PostToolUse JSON）
  - Claude Code：有 B → stderr + exit 2；仅 W → additionalContext + exit 0。
  - ZCode：PostToolUse 只保证 additionalContext → B/W 统一 additionalContext + exit 0。
  - 解析失败 → 静默 exit 0；引擎基础设施异常 → `VUE_LINT_FAILURE_MODE` 分流：
    open（默认，project.local 可配）静默放行；strict 输出明确原因后按工具语义拦截。
- 每次 hook 运行原子写状态 `.claude/hook-status/vue-post-lint.json`（文件名含插件与 hook，直接查看即可）。
"""

from __future__ import annotations

import json
import os
import subprocess
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable

PLUGIN_LABEL = "vue"
HOOK_EVENT = "PostToolUse"
FAILURE_MODE_ENV = "VUE_LINT_FAILURE_MODE"
SKIP_DIRS = {
    "__pycache__", ".git", ".venv", "venv", "node_modules", ".idea",
    "dist", "build", ".nuxt", ".output", "coverage",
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
    """规则声明。`id` 全局唯一；`scope`/`exclude` 为路径片段，引擎统一过滤。"""

    id: str
    code: str
    sev: str
    exts: tuple[str, ...]
    check: Callable[[Path, list[str], str], Iterable[Hit]]
    scope: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()


def norm_path(path: Path | str) -> str:
    """统一为正斜杠路径（Windows 反斜杠归一）。"""
    return str(path).replace("\\", "/")


def matches_any(path: Path | str, fragments: tuple[str, ...]) -> bool:
    """路径是否命中任一片段：单段按完整组件匹配，多段（如 src/styles）按子路径匹配。"""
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


def mask_ts(text: str) -> str:
    """把 TS/Vue 的注释与字符串替换为空格，保留行列（避免注释示例误报）。"""
    out: list[str] = []
    i = 0
    n = len(text)
    state = "code"  # code | line | block | single | double | template
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if state == "code":
            if ch == "/" and nxt == "/":
                out.append("  ")
                i += 2
                state = "line"
                continue
            if ch == "/" and nxt == "*":
                out.append("  ")
                i += 2
                state = "block"
                continue
            if ch in ("'", '"', "`"):
                out.append(" ")
                state = {"'": "single", '"': "double", "`": "template"}[ch]
                i += 1
                continue
            out.append(ch)
            i += 1
            continue
        if state == "line":
            if ch == "\n":
                out.append("\n")
                state = "code"
            else:
                out.append(" ")
            i += 1
            continue
        if state == "block":
            if ch == "*" and nxt == "/":
                out.append("  ")
                i += 2
                state = "code"
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
            continue
        # 字符串内部：保留换行，其余置空；遇到对应引号（允许反斜杠转义）结束
        if ch == "\\" and state != "template":
            out.append("  ")
            i += 2
            continue
        if (state == "single" and ch == "'") or (state == "double" and ch == '"') or (state == "template" and ch == "`"):
            out.append(" ")
            state = "code"
            i += 1
            continue
        out.append("\n" if ch == "\n" else " ")
        i += 1
    return "".join(out)


def strip_css_comments(lines: list[str]) -> list[str]:
    """剥 CSS 注释（含跨行），用空格占位保持行号；返回逐行文本。"""
    result: list[str] = []
    in_block = False
    for line in lines:
        s = line
        if in_block:
            idx = s.find("*/")
            if idx == -1:
                result.append("")
                continue
            s = " " * (idx + 2) + s[idx + 2 :]
            in_block = False
        while True:
            start = s.find("/*")
            if start == -1:
                break
            end = s.find("*/", start + 2)
            if end == -1:
                s = s[:start] + " " * (len(s) - start)
                in_block = True
                break
            s = s[:start] + " " * (end + 2 - start) + s[end + 2 :]
        result.append(s)
    return result


def rule_v01(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[vue-snowflake-number] Snowflake ID 禁 Number()/parseInt()。

    检什么：TS/Vue 里对 id 变量做 Number(...) / parseInt(...)。
    为什么：19 位雪花 ID 超过 JS 2^53 安全整数，转换会丢精度得到错误 id。
    怎么修：id 直接当字符串用（后端 Long 已 String 序列化）。
    """
    for no, line in enumerate(mask_ts(text).splitlines(), 1):
        if re.search(r"(Number|parseInt)\(\s*[a-zA-Z_.]*[Ii]d([^A-Za-z0-9_]|$)", line):
            yield Hit(no, "V01", "Snowflake ID 禁 Number()/parseInt()（19 位超 2^53 丢精度）：id 直接当字符串用")


def rule_v02(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[vue-hardcoded-color] 禁硬编码色值（css / .vue 的 template+style 段）。

    检什么：hex / rgb() / rgba() 直接写在样式里（token 定义行、var(--x) 兜底、styles/ 目录、.vue <script> 段豁免）。
    为什么：硬编码色值让主题/暗色切换失效，且与语义 token 双轨。
    怎么修：走项目语义 token（var(--color-*)）或组件库变量；token 层是项目标准，未建先建。
    """
    in_script = False
    for no, raw in enumerate(strip_css_comments(lines), 1):
        line = raw
        if path.suffix == ".vue":
            if re.search(r"<script[^>]*>", line):
                in_script = True
            if in_script:
                if "</script>" in line:
                    in_script = False
                continue
        if re.match(r"^[ \t]*--", line):
            continue  # token 定义行本身是绑定层，合法
        line = re.sub(r"var\([^)]*\)", "", line)
        if re.search(r"rgba?\(|#[0-9a-fA-F]{3,8}(?![0-9a-fA-F])", line):
            yield Hit(no, "V02", "禁硬编码色值：走项目语义 token var(--color-*) 或组件库变量")


RULES: tuple[Rule, ...] = (
    Rule("vue-snowflake-number", "V01", "B", (".ts", ".vue"), rule_v01),
    Rule("vue-hardcoded-color", "V02", "B", (".css", ".vue"), rule_v02, exclude=("styles",)),
)

RULE_ID_BY_CODE: dict[str, str] = {rule.code: rule.id for rule in RULES}


def rule_id_of(code: str) -> str:
    """短码 → 全局唯一规则 ID。"""
    return RULE_ID_BY_CODE.get(code, code)


def run_file(path: Path) -> list[Hit]:
    """跑一个文件的全部适用规则；单规则异常不拖垮其他规则。"""
    if norm_path(path).lower().endswith(SKIP_SUFFIXES):
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return []
    lines = text.splitlines()
    hits: list[Hit] = []
    for rule in RULES:
        if not str(path).lower().endswith(rule.exts):
            continue
        if rule.scope and not matches_any(path, rule.scope):
            continue
        if rule.exclude and matches_any(path, rule.exclude):
            continue
        try:
            hits.extend(rule.check(path, lines, text))
        except Exception:
            continue
    return sorted(hits, key=lambda h: (h.line, h.code))


def iter_files(targets: list[str]) -> Iterable[Path]:
    """展开 CLI 目标：文件直接产出，目录递归并跳过依赖/构建目录与生成物后缀。"""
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


def format_report(path: Path, hits: list[Hit]) -> str:
    """人类/模型可读清单：文件:行 [全局规则 ID] 明确修复指令。"""
    return "\n".join(f"{norm_path(path)}:{h.line}: [{rule_id_of(h.code)}] {h.msg}" for h in hits) + "\n"


def run_cli(argv: list[str]) -> int:
    """CLI：输出带档位清单；有 B 返回 1。"""
    if not argv:
        sys.stderr.write("用法: vue-lint.sh <file|dir>...\n")
        return 0
    report: list[tuple[str, Path, Hit]] = []
    for path in iter_files(argv):
        for hit in run_file(path):
            report.append((hit.sev, path, hit))
    if not report:
        return 0
    for sev, path, hit in report:
        print(f"{sev}\t{norm_path(path)}:{hit.line}: [{rule_id_of(hit.code)}] {hit.msg}")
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
    """hook 状态原子落盘 `.claude/hook-status/vue-post-lint.json`；失败静默（绝不影响模型）。"""
    try:
        status_dir = root / ".claude" / "hook-status"
        status_dir.mkdir(parents=True, exist_ok=True)
        target = status_dir / "vue-post-lint.json"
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


def run_hook() -> int:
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
    hits = run_file(path)

    red = sum(1 for h in hits if h.sev == "B")
    warn = len(hits) - red
    outcome = "red" if red else ("warn" if warn else "clean")
    # 状态只对真实 hook 调用记录：两宿主 stdin 必带 cwd；合成 payload（单测）不带 → 跳过落盘。
    if isinstance(payload.get("cwd"), str) and payload["cwd"]:
        write_hook_status(
            root,
            {
                "hook": "post-lint",
                "stack": PLUGIN_LABEL,
                "outcome": outcome,
                "file": norm_path(path),
                "red": red,
                "warn": warn,
                "ruleIds": [rule_id_of(h.code) for h in hits],
                "hostTool": host_tool(),
            },
        )
    if not hits:
        return 0

    report = format_report(path, hits)
    if is_zcode():
        header = (
            f"{PLUGIN_LABEL} lint 红线（必须修复）：{red} 条\n"
            if red
            else f"{PLUGIN_LABEL} lint 提醒（非红线，可酌情处理）\n"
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
            f"{PLUGIN_LABEL} lint 发现 {red} 条红线（必须修复；PostToolUse 自动检查，修复后无需重跑）：\n"
        )
        sys.stderr.write(report)
        return 2
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": HOOK_EVENT,
                    "additionalContext": f"{PLUGIN_LABEL} lint 提醒（非红线，可酌情处理）：\n" + report,
                }
            },
            ensure_ascii=False,
        )
    )
    return 0


def main(argv: list[str]) -> int:
    """入口：`--hook` 走 PostToolUse 协议；`--cli` 或直接传路径走 CLI。"""
    if len(argv) > 1 and argv[1] == "--hook":
        return run_hook()
    if len(argv) > 1 and argv[1] == "--cli":
        return run_cli(argv[2:])
    return run_cli(argv[1:])


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except SystemExit:
        raise
    except Exception:
        # open（默认）：失败静默硬约束，不阻塞模型；strict（project.local opt-in）：给明确原因后拦截。
        sys.exit(infra_fail_exit(PLUGIN_LABEL))
