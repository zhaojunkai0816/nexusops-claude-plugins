#!/usr/bin/env bash
# P07-service-api-client.sh —— Service 层禁直接用 api_client(services/ 目录)。
# 绕过 AO 直接发请求破坏分层;Service 只构造注入 AO + Factory。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  */services/*) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P07 "Service 层禁直接用 api_client(必须经 AO 发请求)" \
  '(^|[^A-Za-z0-9_])api_client'
exit 0
