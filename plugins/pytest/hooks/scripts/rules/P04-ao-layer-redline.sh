#!/usr/bin/env bash
# P04-ao-layer-redline.sh —— AO 层红线(ao/ 目录:纯 HTTP 通信,一个 Controller 一个 AO)。
# 禁 model_dump()(须 request.to_payload())、软断言 check_*、TestContext、依赖 Service。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  */ao/*) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P04 "AO 层禁 model_dump()(不带 alias/不排 None 会发脏字段,须 request.to_payload())" \
  '(^|[^A-Za-z0-9_])model_dump\('
emit_hits "$file" P04 "AO 层禁软断言 check_*(业务判定属 Service/Test)" \
  '(^|[^A-Za-z0-9_])check_[a-z_]*\('
emit_hits "$file" P04 "AO 层禁触碰 TestContext(AO 不知道业务上下文)" \
  'TestContext'
emit_hits "$file" P04 "AO 层禁依赖 Service(依赖单向:Service → AO)" \
  '(^|[^A-Za-z0-9_])(from|import)[[:space:]]+services([.[:space:]])'
exit 0
