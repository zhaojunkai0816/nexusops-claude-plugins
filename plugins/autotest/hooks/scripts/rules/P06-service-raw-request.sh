#!/usr/bin/env bash
# P06-service-raw-request.sh —— Service 层禁手搓 XxxRequest(...)(services/ 目录)。
# Request 构建归 Factory(build_*),Service 手搓会绕过 Fake 唯一性/业务码生成。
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

emit_hits "$file" P06 "Service 层禁手搓 XxxRequest(...)(须走 Factory 的 build_*)" \
  '(^|[^A-Za-z0-9_])[A-Z][A-Za-z0-9]*Request\('
exit 0
