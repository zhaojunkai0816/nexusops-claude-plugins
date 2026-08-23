#!/usr/bin/env bash
# P09-http-code-success.sh —— 禁用 HTTP 200 判成功。
# 业务码非 HTTP 码:成功判定用 response.is_success(code == 0)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P09 "禁用 status_code==200 判成功(业务码非 HTTP 码,须 response.is_success 即 code==0)" \
  'status_code[[:space:]]*(==|!=)[[:space:]]*200'
exit 0
