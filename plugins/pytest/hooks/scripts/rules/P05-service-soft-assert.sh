#!/usr/bin/env bash
# P05-service-soft-assert.sh —— Service 层禁 check_* 软断言(services/ 目录)。
# 前置条件软断言失败仍继续流,脏数据污染下游;Service 须用 require_*/assert_api_result_* 硬断言 Fail-Fast。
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

emit_hits "$file" P05 "Service 层禁软断言 check_*(须 require_*/assert_api_result_* 硬断言 Fail-Fast)" \
  '(^|[^A-Za-z0-9_])check_[a-z_]*\(|with check:'
exit 0
