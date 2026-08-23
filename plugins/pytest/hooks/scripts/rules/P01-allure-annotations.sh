#!/usr/bin/env bash
# P01-allure-annotations.sh —— Allure 注解完备性(AST,非 grep)。
# 每个测试方法必填 @allure.title / @allure.severity / @allure.id;
# @allure.id 文件内重复即报(唯一稳定,跨报告追踪)。
# @smoke / @pytest.mark.smoke 视为已满足 severity(项目约定自动映射 CRITICAL)。
# 只查测试文件(test_*.py / *_test.py);python3 缺失或语法错静默跳过。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
case "$(basename "$file")" in
  test_*.py|*_test.py) ;;
  *) exit 0 ;;
esac

python3 - "$file" <<'PYEOF' 2>/dev/null || true
import ast
import sys

path = sys.argv[1]
try:
    tree = ast.parse(open(path, encoding="utf-8").read())
except Exception:
    sys.exit(0)


def dotted(node):
    """取装饰器/调用头部的点分名(allure.id(...) -> 'allure.id'),取不到返回 None。"""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return "{}.{}".format(base, node.attr) if base else None
    if isinstance(node, ast.Call):
        return dotted(node.func)
    return None


seen_ids = {}
for fn in ast.walk(tree):
    if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
        continue
    if not fn.name.startswith("test_"):
        continue
    decos = [d for d in (dotted(dec) for dec in fn.decorator_list) if d]
    if "pytest.fixture" in decos or "fixture" in decos:
        continue  # fixture 恰好以 test_ 命名,非测试方法
    if "allure.title" not in decos:
        print("{}\tP01\t测试方法缺 @allure.title(中文语义化标题必填)".format(fn.lineno))
    has_sev = "allure.severity" in decos or "smoke" in decos or "pytest.mark.smoke" in decos
    if not has_sev:
        print("{}\tP01\t测试方法缺 @allure.severity(或项目约定 @smoke 自动映射)".format(fn.lineno))
    id_deco = next((dec for dec in fn.decorator_list if dotted(dec) == "allure.id"), None)
    if id_deco is None:
        print("{}\tP01\t测试方法缺 @allure.id(唯一稳定,跨报告追踪)".format(fn.lineno))
        continue
    try:
        val = ast.literal_eval(id_deco.args[0]) if id_deco.args else None
    except Exception:
        val = None
    if val is None:
        print("{}\tP01\t@allure.id 参数须是稳定字面量(字符串/数字)".format(fn.lineno))
    elif val in seen_ids:
        print("{}\tP01\t@allure.id({}) 与第 {} 行用例重复,id 须唯一".format(fn.lineno, repr(val), seen_ids[val]))
    else:
        seen_ids[val] = fn.lineno
PYEOF
exit 0
