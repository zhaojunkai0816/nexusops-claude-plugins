#!/usr/bin/env bash
# P08-handwritten-attach.sh —— 禁手写 allure.attach(json.dumps(...))。
# 报文 attach 走项目 allure 工具(attach_json/attach_response,脱敏+截断);APIClient 默认自动 attach,勿重复。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P08 "禁手写 allure.attach(json.dumps(...)),走项目 allure 工具(attach_json/attach_response)" \
  'allure\.attach\([[:space:]]*json\.dumps\('
exit 0
