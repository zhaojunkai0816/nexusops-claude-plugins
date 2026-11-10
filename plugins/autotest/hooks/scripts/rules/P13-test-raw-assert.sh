#!/usr/bin/env bash
# P13-test-raw-assert.sh —— tests/ services/ 禁裸 assert(**B 红线**)。
# 断言必须是项目断言层的语义能力:tests/ 只编排场景 + 调 require_*/check_*(check_* 内部才包 with check),
# services/ 只用硬断言。裸 assert 散落导致契约变更要改多处、失败信息不统一、软断言无法汇总。
# 纯逻辑自检(如 `assert len(FRESH_CASES) >= 10`)可保留:在该行或紧邻上一行注释「纯逻辑自检」。
# unit_tests/ 与 conftest.py 不在本红线内(单测允许纯逻辑 assert;fixture 用 pytest.fail)。
# AST 实现(非 grep):docstring/字符串里的示例不误报;python 缺失或语法错静默跳过。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.py) ;;
  *) exit 0 ;;
esac
# 前置补 / 再匹配:目录扫描产出的相对路径 `tests/x.py` 也能命中 */tests/*
case "/$file" in
  */tests/*|*/services/*) ;;
  *) exit 0 ;;
esac
case "/$file" in
  */unit_tests/*|*/conftest.py|*/__init__.py) exit 0 ;;
esac

# python 解释器解析链:python3(macOS/Linux)→ python/py(Windows);皆缺则命令名落空,静默跳过
NU_PYTHON="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)"
"$NU_PYTHON" - "$file" <<'PYEOF' 2>/dev/null || true
import ast
import io
import sys
import tokenize

path = sys.argv[1]
try:
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
except Exception:
    sys.exit(0)

lines = src.splitlines()
comments = {}
try:
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            comments[tok.start[0]] = tok.string
except Exception:
    pass

MARKER = "纯逻辑自检"


def is_pure_logic_check(lineno):
    """该行或紧邻的连续注释行标注「纯逻辑自检」→ 允许的例外。"""
    if MARKER in comments.get(lineno, ""):
        return True
    i = lineno - 1
    while i >= 1 and lines[i - 1].strip().startswith("#"):
        if MARKER in comments.get(i, ""):
            return True
        i -= 1
    return False


hits = sorted(
    node.lineno
    for node in ast.walk(tree)
    if isinstance(node, ast.Assert) and not is_pure_logic_check(node.lineno)
)
for lineno in hits:
    print(
        "{}\tP13\ttests/services 禁裸 assert:改走 ResponseChecker / require_*(多检查点 check_*);"
        "纯逻辑自检须注释「纯逻辑自检」\tB".format(lineno)
    )
PYEOF
exit 0
