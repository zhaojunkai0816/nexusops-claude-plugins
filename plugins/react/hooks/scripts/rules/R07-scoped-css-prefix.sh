#!/usr/bin/env bash
# R07-scoped-css-prefix.sh —— scoped css 类选择器缺项目命名空间前缀(.css)。
# 类选择器须 nexusops- 前缀全拼(如 .nexusops-table-host),防缩写前缀难检索、与 antd/Tailwind 类名撞车;
# .ant- 前缀是对 antd 的覆盖选择器,豁免。styles/ 目录(全局样式层)豁免。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.css) ;;
  *) exit 0 ;;
esac
case "$file" in
  */styles/*) exit 0 ;;
esac

grep -nE '^[[:space:]]*\.[A-Za-z][A-Za-z0-9_-]*' -- "$file" 2>/dev/null \
  | grep -vE '^[0-9]+:[[:space:]]*\.(nexusops|ant-)' \
  | while IFS= read -r hit; do
      printf '%s\t%s\t%s\n' "${hit%%:*}" "R07" "scoped css 类选择器须 nexusops- 前缀全拼(.ant- 覆盖选择器豁免)"
    done
exit 0
