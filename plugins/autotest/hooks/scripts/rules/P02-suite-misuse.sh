#!/usr/bin/env bash
# P02-suite-misuse.sh —— API 测试与单测标签混用。
# API 测试(Epic/Feature/Story)禁用 suite/sub_suite;同文件混用两套标签必报。
# API 测试识别(路径启发):文件在 epic_*/feature_* 目录下(tests/ 按 requirements epic-feature 组织)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

# 同文件既有 epic/feature/story 又有 suite/sub_suite → 混用
if grep -qE 'allure\.(epic|feature|story)\(' -- "$file" 2>/dev/null; then
  emit_hits "$file" P02 "标签混用:已用 Epic/Feature/Story 又用 suite/sub_suite(API 用前者,单测用后者)" 'allure\.(sub_)?suite\('
  exit 0
fi

# API 测试目录(epic_*/feature_*)禁 suite/sub_suite
case "$file" in
  */epic_*/*|*/feature_*/*)
    emit_hits "$file" P02 "API 测试禁用 suite/sub_suite(用 Epic/Feature/Story)" 'allure\.(sub_)?suite\('
    ;;
esac
exit 0
