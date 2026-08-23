#!/usr/bin/env bash
# R06-reference-alias.sh —— @reference 禁 @/ 别名(.css)。
# @tailwindcss/postcss 在 PostCSS 层自己解析路径,不走 webpack/tsconfig 的 @/ 别名,
# 写别名报 Can't resolve '@/styles/...',dev server 起不来;须相对路径。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.css) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" R06 "@reference 禁 @/ 别名(PostCSS 层不解析,须相对路径)" \
  '@reference[[:space:]]+["'"'"']@/'
exit 0
