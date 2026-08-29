#!/usr/bin/env bash
# R01-tailwind-native-color.sh —— Tailwind 原生色阶类 / 任意值色类(ts/tsx,**W 提醒档**,非红线)。
# 团队约定:色值经语义 token(bg-primary/text-fg/border-line),不走原生色阶(bg-blue-500)与硬编码任意值(text-[#fff])。
# 为什么 W 不是 B:原生色阶只在「项目建了语义 token 层」时才是违规——未建 token 层的项目
# (原生 Tailwind 调色板合法用法)B 档强拦会逼 Claude 用根本不存在的 token,改出编译错。
# token 层是否存在由 skill/agent 侧判断(react-coding-method);机械层只提醒不强拦。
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

emit_hits "$file" R01 "Tailwind 原生色阶类,若项目有语义 token 层则走 token(bg-primary/text-fg/border-line;提醒档不强制)" \
  '(^|[^A-Za-z0-9-])(bg|text|border|ring|fill|stroke|from|to|via|outline|shadow|divide|accent|caret)-(red|blue|green|yellow|gray|grey|slate|zinc|neutral|stone|orange|amber|lime|emerald|teal|cyan|sky|indigo|violet|purple|fuchsia|pink|rose)-[0-9]{2,3}([^0-9]|$)' W
emit_hits "$file" R01 "任意值色类(text-[#fff] 等),若项目有语义 token 层则走 token(提醒档不强制)" \
  '(^|[^A-Za-z0-9-])(bg|text|border|ring|fill|stroke)-(dark-)?\[#[0-9a-fA-F]{3,8}\]' W
exit 0
