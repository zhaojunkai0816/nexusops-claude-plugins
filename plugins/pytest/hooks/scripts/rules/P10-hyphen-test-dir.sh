#!/usr/bin/env bash
# P10-hyphen-test-dir.sh —— 测试目录禁连字符(tests/ 下目录组件)。
# 连字符不是合法 Python 包名,pytest 按包导入报 ModuleNotFoundError;须 snake_case(对应 requirements kebab 名)。
# 输出行号固定 1(目录级问题,不锚定具体行)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0

case "$file" in
  */tests/*) ;;
  *) exit 0 ;;
esac
rel="${file#*/tests/}"
dirs="${rel%/*}"
[ "$dirs" = "$rel" ] && exit 0   # 文件直接在 tests/ 下,无子目录
case "$dirs" in
  *-*) printf '1\tP10\t测试目录含连字符(%s),Python 包名不合法,须 snake_case\n' "$dirs" ;;
esac
exit 0
