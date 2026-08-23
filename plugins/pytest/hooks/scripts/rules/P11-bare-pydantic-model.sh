#!/usr/bin/env bash
# P11-bare-pydantic-model.sh —— Model 层禁裸 pydantic.BaseModel(models/ 目录)。
# 须继承项目 JavaBaseModel(models/common.py,统一 alias/序列化契约);Request/Response 分离。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  */models/*) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" P11 "Model 须继承 JavaBaseModel(models/common.py),禁裸 pydantic.BaseModel" \
  'class[[:space:]]+[A-Za-z0-9_]+\([[:space:]]*BaseModel([,)])'
exit 0
