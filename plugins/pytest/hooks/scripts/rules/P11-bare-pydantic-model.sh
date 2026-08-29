#!/usr/bin/env bash
# P11-bare-pydantic-model.sh —— Model 层禁裸 pydantic.BaseModel(models/ 目录,**W 提醒档**,非红线)。
# 须继承项目统一 Model 基类(团队封装为 JavaBaseModel,以项目 models/common.py 现状为准),
# 统一 alias/序列化契约;Request/Response 分离。
# 为什么 W 不是 B:基类名绑团队封装——封装命名不同的项目目录匹配即全量误拦;提醒注入,由
# Claude Grep 项目 models/common.py 确认实际基类名后对齐。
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

emit_hits "$file" P11 "Model 须继承项目统一 Model 基类(团队封装为 JavaBaseModel,以项目 models/common.py 现状为准),禁裸 pydantic.BaseModel;提醒档不强制" \
  'class[[:space:]]+[A-Za-z0-9_]+\([[:space:]]*BaseModel([,)])' W
exit 0
