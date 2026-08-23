#!/usr/bin/env bash
# P03-hardcoded-allure-label.sh —— Epic/Feature/Tag 硬编码字符串。
# 须用模块级常量复用(取值来自项目 allure 常量模块,如 constants/allure.py),非硬编码、非泛名。
# 只查字面量调用 allure.epic("...");模块级局部常量(allure.epic(_EPIC))不报。
# story 不查——story 取自 requirements 文档中文名,字面量是惯例。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P03 "Epic/Feature/Tag 须走模块级常量(如 constants/allure.py),禁硬编码字符串" \
  'allure\.(epic|feature|tag)\([[:space:]]*["'"'"']'
exit 0
