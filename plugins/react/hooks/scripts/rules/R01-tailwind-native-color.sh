#!/usr/bin/env bash
# R01-tailwind-native-color.sh —— Tailwind 原生色阶类 / 任意值色类(ts/tsx)。
# 色值必须经语义 token(bg-primary/text-fg/border-line),禁原生色阶(bg-blue-500)与硬编码任意值(text-[#fff])。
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

emit_hits "$file" R01 "Tailwind 原生色阶类禁用,走语义 token(bg-primary/text-fg/border-line)" \
  '(^|[^A-Za-z0-9-])(bg|text|border|ring|fill|stroke|from|to|via|outline|shadow|divide|accent|caret)-(red|blue|green|yellow|gray|grey|slate|zinc|neutral|stone|orange|amber|lime|emerald|teal|cyan|sky|indigo|violet|purple|fuchsia|pink|rose)-[0-9]{2,3}([^0-9]|$)'
emit_hits "$file" R01 "任意值色类禁用(text-[#fff] 等),走语义 token" \
  '(^|[^A-Za-z0-9-])(bg|text|border|ring|fill|stroke)-(dark-)?\[#[0-9a-fA-F]{3,8}\]'
exit 0
