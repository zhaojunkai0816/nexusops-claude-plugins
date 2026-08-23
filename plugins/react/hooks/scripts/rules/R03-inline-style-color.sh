#!/usr/bin/env bash
# R03-inline-style-color.sh —— tsx 内联 style 硬编码色值。
# style={{ color: '#1677ff' }} 须经语义 token/主题变量;固定分类色板常量文件(非 style 行)不在本规则范围。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.tsx|*.ts) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" R03 "内联 style 禁硬编码色值,走语义 token" \
  'style=.*(#[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]([0-9a-fA-F]{3})?([^0-9a-fA-Z]|$)|rgba?\()'
exit 0
