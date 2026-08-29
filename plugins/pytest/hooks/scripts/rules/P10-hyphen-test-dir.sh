#!/usr/bin/env bash
# P10-hyphen-test-dir.sh —— 测试目录禁连字符(tests/ 下目录组件,**W 提醒档**,非红线)。
# 连字符不是合法 Python 包名,pytest 按包导入报 ModuleNotFoundError;须 snake_case(对应 requirements kebab 名)。
# 为什么 W 不是 B:目录级问题,与本次编辑行无因果——编辑目录下任一文件都被强拦,而目录改名牵动
# import 路径往往不是本次编辑能顺手做的(应另开任务);提醒注入,不阻塞当前编辑。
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
  *-*) printf '1\tP10\t测试目录含连字符(%s),Python 包名不合法,须 snake_case(目录改名牵动 import,建议另开任务)\tW\n' "$dirs" ;;
esac
exit 0
