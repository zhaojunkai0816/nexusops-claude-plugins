#!/usr/bin/env bash
# P09-http-code-success.sh —— 禁用 HTTP 200 判成功(**W 提醒档**,非红线)。
# 业务码非 HTTP 码:接口/服务层成功判定用 response.is_success(code == 0)。
# 为什么 W 不是 B:单测构造假 httpx.Response(200, ...) 断言 status_code == 200 是合法写法
# (pytest-unit-test skill 明示「永不联网」),B 档会与自家 skill 打架;提醒注入,由 Claude 按层判断。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P09 "禁用 status_code==200 判成功(接口/服务层业务码非 HTTP 码,须 response.is_success 即 code==0;单测假 Response 断言不在此列;提醒档不强制)" \
  'status_code[[:space:]]*(==|!=)[[:space:]]*200' W
exit 0
