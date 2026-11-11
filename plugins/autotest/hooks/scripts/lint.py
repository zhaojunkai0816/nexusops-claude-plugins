#!/usr/bin/env python3
"""autotest lint 引擎：pytest 接口测试静态红线（Claude Code / ZCode 共用）。

设计约定（本文件是规则唯一真相源）：
- 一条规则 = 一个 Rule（`id` / 短码 / 档位 / 扩展名 / 作用域 / check 函数），不再一规则一 shell 文件。
- **规则 ID 全局唯一**：`pytest-<规则名>`（如 `pytest-raw-assert`），输出与代码注释都用它；
  短码（P13）只作插件内历史引用/README 表索引。AI 可按 ID 在仓库里直接检索到规则函数与登记表
  （`docs/references/lint-rules.md`）。
- 规则只做检测；作用域、排除路径、输出格式、退出码、hook 协议由引擎统一处理。
- 档位：B=红线（必须修复）；W=提醒（仅用于检测本身是启发式、强拦必误报的规则）。本插件当前全部 B。
- Python 规则默认在「剥掉注释/字符串」后的代码上匹配（python_mask），避免注释/文档示例误报。

两种入口：
- CLI：`pytest-lint.sh <file.py|dir>...`
  输出 `<档位>\\t<file>:<line>: [<规则 ID>] <提示>`；有 B 退出 1，否则 0。
- Hook：`pytest-lint-hook.sh`（stdin 读 PostToolUse JSON）
  - Claude Code：有 B → stderr 清晰清单 + exit 2（反馈给模型即时修复）；仅 W → additionalContext JSON + exit 0。
  - ZCode：PostToolUse 只保证 additionalContext（无 exit 2 反馈语义）→ B/W 统一 additionalContext + exit 0。
  - 解析失败/非目标文件 → 静默 exit 0（hook 失败静默硬约束）；引擎基础设施异常 →
    `PYTEST_LINT_FAILURE_MODE` 分流：open（默认，project.local 可配）静默放行，
    strict 输出明确原因后按工具语义拦截。
- 每次 hook 运行原子写状态 `.claude/hook-status/autotest-post-lint.json`（文件名含插件与 hook，直接查看即可）。
"""

from __future__ import annotations

import ast
import io
import json
import os
import subprocess
import re
import sys
import tokenize
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable

PLUGIN_LABEL = "autotest"
HOOK_EVENT = "PostToolUse"
FAILURE_MODE_ENV = "PYTEST_LINT_FAILURE_MODE"
SKIP_DIRS = {
    "__pycache__", ".git", ".venv", "venv", ".pytest_cache", ".tox",
    "node_modules", ".idea", "allure-results", ".code-review-graph", "build", "dist",
}
# 生成物排除：压缩产物 / sourcemap 不审（内容非手写源码，命中全是噪声）。
SKIP_SUFFIXES = (".min.js", ".min.css", ".map")


# ---------------------------------------------------------------------------
# 数据结构
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Hit:
    """一条命中：行号 + 规则码 + 给模型看的明确修复指令 + 档位。"""

    line: int
    code: str
    msg: str
    sev: str = "B"


@dataclass(frozen=True)
class Rule:
    """规则声明。

    - `id`：全局唯一编号（`pytest-<规则名>`），输出与检索用；跨插件不重复。
    - `code`：插件内短码（P01…），保留给 README 表与历史引用。
    - `scope` / `exclude`：路径片段（`tests`、`data/factories`、`conftest.py`），
      引擎按完整路径片段匹配，规则自己不重复写路径判断。
    """

    id: str
    code: str
    sev: str
    exts: tuple[str, ...]
    check: Callable[[Path, list[str], str], Iterable[Hit]]
    scope: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# 路径与文本工具
# ---------------------------------------------------------------------------


def norm_path(path: Path | str) -> str:
    """统一为正斜杠路径（Windows 反斜杠也归一），供路径片段匹配。"""
    return str(path).replace("\\", "/")


def path_parts(path: Path | str) -> tuple[str, ...]:
    """拆路径组件（自动去掉开头的 `./`）。"""
    return PurePosixPath(norm_path(path)).parts


def matches_any(path: Path | str, fragments: tuple[str, ...]) -> bool:
    """路径是否命中任一片段：单段按完整组件匹配，多段（如 data/factories）按子路径匹配。"""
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


def python_mask(text: str) -> str:
    """把 Python 注释与字符串字面量替换为等长空格，保留行号/列位。

    目的：规则在「代码骨架」上匹配，注释里的反例/文档示例不会误报；
    行号与列位不变，命中仍能定位到原文件行。
    f-string（3.12 tokenize 的 FSTRING_*）同样按字符串处理。
    """
    lines = text.splitlines(keepends=True)
    chars = [list(line) for line in lines]
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type != tokenize.COMMENT and "STRING" not in tokenize.tok_name.get(tok.type, ""):
                continue
            (sr, sc), (er, ec) = tok.start, tok.end
            for row_no in range(sr, er + 1):
                if row_no - 1 >= len(chars):
                    break
                row = chars[row_no - 1]
                start = sc if row_no == sr else 0
                end = ec if row_no == er else len(row)
                for col in range(start, min(end, len(row))):
                    if row[col] not in "\r\n":
                        row[col] = " "
    except Exception:
        return text
    return "".join("".join(row) for row in chars)


def python_comments(text: str) -> dict[int, str]:
    """行号 → 注释文本（用于「纯逻辑自检」等豁免标记）。"""
    comments: dict[int, str] = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                comments[tok.start[0]] = tok.string
    except Exception:
        pass
    return comments


def has_marker_comment(comments: dict[int, str], lines: list[str], lineno: int, marker: str) -> bool:
    """该行或紧邻的连续注释行含 marker → 命中豁免（如纯逻辑自检）。"""
    if marker in comments.get(lineno, ""):
        return True
    i = lineno - 1
    while i >= 1 and lines[i - 1].strip().startswith("#"):
        if marker in comments.get(i, ""):
            return True
        i -= 1
    return False


def dotted(node: ast.AST) -> str | None:
    """取装饰器/调用头部的点分名：`allure.id(...)` → `allure.id`。"""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return f"{base}.{node.attr}" if base else None
    if isinstance(node, ast.Call):
        return dotted(node.func)
    return None


def is_api_test_dir(path: Path) -> bool:
    """tests/ 下按 requirements epic_*/feature_* 组织；用于 P02 的 API 测试识别。"""
    return any(part.startswith(("epic_", "feature_")) for part in path_parts(path)[:-1])


# ---------------------------------------------------------------------------
# 规则（P01-P13）
# ---------------------------------------------------------------------------


def rule_p01(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-allure-annotations] Allure 注解完备性（AST）。

    检什么：API 测试（tests/）每个测试方法必须有 title + severity + id，id 文件内唯一；
            单测（unit_tests/）只要求 title（分层用 suite/sub_suite，不要求 id/severity）。
    为什么：报告靠 title 组织、靠 severity 分级、靠 id 跨报告追踪，缺一项报告就退化。
    怎么修：补对应 @allure.* 装饰器；id 用稳定字面量（TC-<域>-<场景>-<序号>）。
    """
    if not (path.name.startswith("test_") or path.name.endswith("_test.py")):
        return
    if path.name in {"conftest.py", "__init__.py"}:
        return
    if matches_any(path, ("unit_tests",)):
        layer = "unit"
    elif matches_any(path, ("tests",)):
        layer = "api"
    else:
        return
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return

    seen_ids: dict[object, int] = {}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or not fn.name.startswith("test_"):
            continue
        decos = [d for d in (dotted(dec) for dec in fn.decorator_list) if d]
        if "pytest.fixture" in decos or "fixture" in decos:
            continue  # fixture 恰好以 test_ 命名，不是测试方法

        if "allure.title" not in decos:
            yield Hit(fn.lineno, "P01", "缺 @allure.title：每个测试方法必须写中文语义化标题（报告按标题组织）")
        if layer != "api":
            continue
        has_severity = "allure.severity" in decos or "smoke" in decos or "pytest.mark.smoke" in decos
        if not has_severity:
            yield Hit(fn.lineno, "P01", "缺 @allure.severity：API 测试必须标严重级别（或用 @smoke / @pytest.mark.smoke 自动映射）")

        id_deco = next((dec for dec in fn.decorator_list if dotted(dec) == "allure.id"), None)
        if id_deco is None:
            yield Hit(fn.lineno, "P01", "缺 @allure.id：API 测试必须标稳定唯一 id（如 TC-AUTH-LOGIN-01）")
            continue
        try:
            value = ast.literal_eval(id_deco.args[0]) if id_deco.args else None
        except Exception:
            value = None
        if value is None:
            yield Hit(fn.lineno, "P01", "@allure.id 参数必须是稳定字面量（字符串/数字），禁变量或 f-string")
        elif value in seen_ids:
            yield Hit(fn.lineno, "P01", f"@allure.id({value!r}) 与第 {seen_ids[value]} 行重复：id 必须文件内唯一")
        else:
            seen_ids[value] = fn.lineno


def rule_p02(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-allure-label-mixing] Allure 标签混用（AST，跨行免疫）。

    检什么：API 测试用 Epic/Feature/Story，单测用 suite/sub_suite；同文件两套并存，或
            API 测试目录下出现 suite/sub_suite 即报。
    为什么：混用会让报告分层错乱（同一份报告既按 epic 又按 suite 分组）。
    怎么修：API 测试删 suite/sub_suite 改 Epic/Feature/Story；单测反之。
    """
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    suite_lines: list[int] = []
    has_epic_family = False
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = dotted(node.func)
        if func in ("allure.suite", "allure.sub_suite"):
            suite_lines.append(node.lineno)
        elif func in ("allure.epic", "allure.feature", "allure.story"):
            has_epic_family = True
    if not suite_lines:
        return
    if has_epic_family:
        msg = "Allure 标签混用：已用 Epic/Feature/Story，又出现 suite/sub_suite；API 测试只用前者，单测只用后者"
        for no in suite_lines:
            yield Hit(no, "P02", msg)
    elif is_api_test_dir(path):
        msg = "API 测试禁用 suite/sub_suite：请用 Epic/Feature/Story 分层"
        for no in suite_lines:
            yield Hit(no, "P02", msg)


def rule_p03(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-allure-hardcoded-label] Epic/Feature/Tag 禁硬编码字符串字面量（AST，跨行免疫）。

    检什么：allure.epic/feature/tag 直接传字符串字面量。
    为什么：常量集中在 constants/allure.py 才能改一处全仓生效、且避免泛名/拼写漂移。
    怎么修：改为模块级常量（allure.epic(_EPIC)）。
    """
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if dotted(node.func) not in ("allure.epic", "allure.feature", "allure.tag"):
            continue
        if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            yield Hit(node.lineno, "P03", "Epic/Feature/Tag 须走模块级常量（如 constants/allure.py），禁硬编码字符串")


def rule_p04(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-ao-layer] AO 层红线（ao/ 目录）。

    检什么：AO 内出现 model_dump()、check_* 软断言、TestContext、import services。
    为什么：AO 只做纯 HTTP 通信；混入业务/断言/上下文/反向依赖会破坏四层单向依赖。
    怎么修：序列化走 request.to_payload()；业务断言上移 Service/Test；上下文归 Service。
    """
    checks = (
        (r"(?<![A-Za-z0-9_])model_dump\(", "AO 层禁 model_dump()：序列化须走 request.to_payload()（alias/排除 None）"),
        (r"(?<![A-Za-z0-9_])check_[a-z_]*\(|with\s+check:", "AO 层禁软断言 check_*：业务判定属 Service / Test"),
        (r"\bTestContext\b", "AO 层禁触碰 TestContext：AO 不知道业务上下文"),
        (r"(?<![A-Za-z0-9_])(?:from|import)\s+services(?:[.\s])", "AO 层禁依赖 Service：依赖必须单向 Service → AO"),
    )
    masked = python_mask(text).splitlines()
    for no, line in enumerate(masked, 1):
        for pattern, msg in checks:
            if re.search(pattern, line):
                yield Hit(no, "P04", msg)


def rule_p05(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-service-soft-assert] Service 层只用硬断言。

    检什么：services/ 下出现 check_* 或 with check:。
    为什么：软断言失败仍继续流，前置条件失败会带脏数据污染下游。
    怎么修：改 require_* / assert_api_result_* 硬断言，失败即 Fail-Fast。
    """
    for no, line in enumerate(python_mask(text).splitlines(), 1):
        if re.search(r"(?<![A-Za-z0-9_])check_[a-z_]*\(|with\s+check:", line):
            yield Hit(no, "P05", "Service 层禁软断言 check_*：须用 require_* / assert_api_result_* 硬断言 Fail-Fast")


def rule_p06(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-service-raw-request] Service 层禁手搓 XxxRequest(...)。

    检什么：services/ 下直接构造 XxxRequest(...)。
    为什么：Request 构建归 Factory（Fake 注入/唯一性/业务码生成），手搓会绕过统一生成逻辑。
    怎么修：走 Factory 的 build_*。
    """
    for no, line in enumerate(python_mask(text).splitlines(), 1):
        if re.search(r"(?<![A-Za-z0-9_])[A-Z][A-Za-z0-9]*Request\(", line):
            yield Hit(no, "P06", "Service 层禁手搓 XxxRequest(...)：须走 Factory 的 build_*（Fake/唯一性/业务码生成）")


def rule_p07(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-service-api-client] Service 层禁直接用 api_client。

    检什么：services/ 下出现 api_client。
    为什么：绕过 AO 直接发请求会破坏分层（Service → AO 单向），鉴权/留痕/重试都绕没了。
    怎么修：构造/注入 AO，由 AO 发请求。
    """
    for no, line in enumerate(python_mask(text).splitlines(), 1):
        if re.search(r"(?<![A-Za-z0-9_])api_client\b", line):
            yield Hit(no, "P07", "Service 层禁直接用 api_client：必须经 AO 发请求（分层依赖 Service → AO）")


def rule_p08(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-handwritten-attach] 禁手写 allure.attach(json.dumps(...))（AST，跨行免疫）。

    检什么：allure.attach( 后直接接 json.dumps(。
    为什么：报文 attach 要脱敏/截断/收口成请求级 step；手写会泄露敏感头、破坏报告结构。
    怎么修：走项目 allure 工具（attach_json / attach_response）。
    """
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or dotted(node.func) != "allure.attach":
            continue
        if node.args and isinstance(node.args[0], ast.Call) and dotted(node.args[0].func) == "json.dumps":
            yield Hit(node.lineno, "P08", "禁手写 allure.attach(json.dumps(...))：走项目 allure 工具（attach_json / attach_response）")


def rule_p09(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-http-code-success] 接口/服务层禁用 HTTP 200 判成功。

    检什么：tests/ 与 services/ 下 status_code ==/!= 200（单测 unit_tests/ 按路径排除）。
    为什么：业务码不是 HTTP 状态码；用 200 判成功会把业务失败当成功。
    怎么修：用 response.is_success（业务码 code==0）；HTTP 层单独断言。
    """
    for no, line in enumerate(python_mask(text).splitlines(), 1):
        if re.search(r"status_code\s*(==|!=)\s*200", line):
            yield Hit(no, "P09", "禁用 status_code==200 判成功：接口/服务层须用 response.is_success（业务码 code==0）")


def rule_p10(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-hyphen-test-dir] tests/ 下目录组件禁连字符。

    检什么：tests/ 与文件之间的目录名含 `-`。
    为什么：连字符不是合法 Python 包名，pytest 按包导入会 ModuleNotFoundError。
    怎么修：目录改 snake_case（对应 requirements 的 kebab 名做映射），本次编辑一并改到。
    """
    parts = path_parts(path)
    if "tests" not in parts:
        return
    idx = parts.index("tests")
    dirs = parts[idx + 1 : -1]
    bad = [d for d in dirs if "-" in d]
    if bad:
        yield Hit(1, "P10", f"测试目录含连字符（{'/'.join(bad)}）：Python 包名不合法，须 snake_case，本次编辑一并改到")


def rule_p11(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-bare-pydantic-model] Model 层禁裸 pydantic.BaseModel（AST，跨行/多基类免疫）。

    检什么：models/ 下 class Xx(BaseModel)。
    为什么：统一基类封装 alias/序列化契约（JavaBaseModel），裸 BaseModel 会丢 camelCase 映射。
    怎么修：继承项目统一基类（models/common.py，团队封装为 JavaBaseModel）。
    """
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        if any(dotted(base) == "BaseModel" for base in node.bases):
            yield Hit(node.lineno, "P11", "Model 禁裸 pydantic.BaseModel：须继承项目统一基类（models/common.py，团队封装为 JavaBaseModel）")


def rule_p12(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-faker-direct-import] Factory 层禁直连 faker。

    检什么：data/factories/ 下 from faker import / import faker。
    为什么：统一 Fake 封装负责唯一性/业务码生成，直连 faker 会造出重复/非法业务值。
    怎么修：注入项目 Fake（utils/fake.py），Factory 通过基类拿 self._fake。
    """
    for no, line in enumerate(python_mask(text).splitlines(), 1):
        if re.search(r"from\s+faker\s+import|import\s+faker\b", line):
            yield Hit(no, "P12", "Factory 禁 from faker import / import faker：须注入项目 Fake（utils/fake.py）")


def rule_p13(path: Path, lines: list[str], text: str) -> Iterable[Hit]:
    """[pytest-raw-assert] tests/ services/ 禁裸 assert。

    检什么：tests/ 与 services/ 下的 assert 语句（unit_tests/conftest 按路径排除）。
    为什么：裸 assert 散落会让响应契约变更要改多处、失败信息不统一、软断言无法汇总。
    怎么修：走 ResponseChecker / require_*；多检查点用 check_*。
    例外：纯逻辑自检（不涉及响应契约的本地自检）在该行或紧邻上一行注释「纯逻辑自检」。
    """
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    comments = python_comments(text)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assert):
            continue
        if has_marker_comment(comments, lines, node.lineno, "纯逻辑自检"):
            continue
        yield Hit(
            node.lineno,
            "P13",
            "禁裸 assert：tests/ 只编排场景，断言走 ResponseChecker / require_*（多检查点用 check_*）；"
            "纯逻辑自检须注释「纯逻辑自检」",
        )


RULES: tuple[Rule, ...] = (
    Rule("pytest-allure-annotations", "P01", "B", (".py",), rule_p01),
    Rule("pytest-allure-label-mixing", "P02", "B", (".py",), rule_p02),
    Rule("pytest-allure-hardcoded-label", "P03", "B", (".py",), rule_p03),
    Rule("pytest-ao-layer", "P04", "B", (".py",), rule_p04, scope=("ao",)),
    Rule("pytest-service-soft-assert", "P05", "B", (".py",), rule_p05, scope=("services",)),
    Rule("pytest-service-raw-request", "P06", "B", (".py",), rule_p06, scope=("services",)),
    Rule("pytest-service-api-client", "P07", "B", (".py",), rule_p07, scope=("services",)),
    Rule("pytest-handwritten-attach", "P08", "B", (".py",), rule_p08),
    Rule(
        "pytest-http-code-success", "P09", "B", (".py",), rule_p09,
        scope=("tests", "services"),
        exclude=("unit_tests", "conftest.py", "__init__.py"),
    ),
    Rule("pytest-hyphen-test-dir", "P10", "B", (".py",), rule_p10, scope=("tests",), exclude=("conftest.py", "__init__.py")),
    Rule("pytest-bare-pydantic-model", "P11", "B", (".py",), rule_p11, scope=("models",)),
    Rule("pytest-faker-direct-import", "P12", "B", (".py",), rule_p12, scope=("data/factories",)),
    Rule(
        "pytest-raw-assert", "P13", "B", (".py",), rule_p13,
        scope=("tests", "services"),
        exclude=("unit_tests", "conftest.py", "__init__.py"),
    ),
)

# 短码 → 全局唯一 ID：规则函数仍按短码产出 Hit（少改），输出时统一翻译成可检索的 ID。
RULE_ID_BY_CODE: dict[str, str] = {rule.code: rule.id for rule in RULES}


def rule_id_of(code: str) -> str:
    """把插件内短码（P13）翻译成全局唯一规则 ID（pytest-raw-assert）。"""
    return RULE_ID_BY_CODE.get(code, code)


# ---------------------------------------------------------------------------
# 引擎：文件发现、规则执行、输出与 hook 协议
# ---------------------------------------------------------------------------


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
            continue  # 单规则失败静默，不影响其他规则
    return sorted(hits, key=lambda h: (h.line, h.code))


def iter_files(targets: list[str]) -> Iterable[Path]:
    """展开 CLI 目标：文件直接产出，目录递归并跳过缓存/构建目录与生成物后缀。"""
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
    """人类/模型可读的命中清单：文件:行 [全局规则 ID] 明确修复指令。"""
    return "\n".join(f"{norm_path(path)}:{h.line}: [{rule_id_of(h.code)}] {h.msg}" for h in hits) + "\n"


def run_cli(argv: list[str]) -> int:
    """CLI 入口：输出带档位前缀的清单；有 B 返回 1。"""
    if not argv:
        sys.stderr.write("用法: pytest-lint.sh <file.py|dir>...\n")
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
    """从 hook payload 取文件路径：Claude Code 与 ZCode 都用 tool_input.file_path。"""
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
    """ZCode 注入 ZCODE_PLUGIN_ID / ZCODE_PLUGIN_ROOT；Claude Code 不注入。"""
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
    """hook 状态原子落盘 `.claude/hook-status/autotest-post-lint.json`；失败静默（绝不影响模型）。"""
    try:
        status_dir = root / ".claude" / "hook-status"
        status_dir.mkdir(parents=True, exist_ok=True)
        target = status_dir / "autotest-post-lint.json"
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
    """PostToolUse hook：Claude Code 与 ZCode 共用同一份检测结果，按工具能力分流输出，并落状态文件。"""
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
        # ZCode 的 PostToolUse 只保证 additionalContext（无 exit 2 反馈语义）。
        # 红线用「必须修复」措辞注入，检查结果不丢；退出码保持 0 让 JSON 被解析。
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
        # Claude Code：PostToolUse exit 2 把 stderr 反馈给模型，触发即时修复。
        sys.stderr.write(
            f"{PLUGIN_LABEL} lint 发现 {red} 条红线（必须修复；PostToolUse 自动检查，修复后无需重跑）：\n"
        )
        sys.stderr.write(report)
        return 2

    # Claude Code 仅 W：additionalContext 注入，不强制修。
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
