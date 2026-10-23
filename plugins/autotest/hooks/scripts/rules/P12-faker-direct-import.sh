#!/usr/bin/env bash
# P12-faker-direct-import.sh —— Factory 层禁 from faker import Faker(data/factories/ 目录)。
# 统一走项目 Fake 封装(utils/fake.py,唯一性/业务码生成);Fake 封装本体在 utils/,不在本目录。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  */data/factories/*) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P12 "Factory 须注入项目 Fake(utils/fake.py),禁 from faker import Faker 直接用" \
  'from faker import|import faker'
exit 0
