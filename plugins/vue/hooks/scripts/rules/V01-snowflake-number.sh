#!/usr/bin/env bash
# V01-snowflake-number.sh —— Snowflake ID 禁 Number()/parseInt()(ts/vue)。
# 19 位超 2^53,Number() 截断成错误值;后端 Long 已 String 序列化,id 类型 string | number 直接当字符串用。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.vue|*.ts) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" V01 "Snowflake ID 禁 Number()/parseInt()(19 位丢精度),id 直接当字符串用" \
  '(Number|parseInt)\([[:space:]]*[a-zA-Z_.]*[Ii]d([^A-Za-z0-9_]|$)'
exit 0
