#!/usr/bin/env bash
# guardian.sh —— guardian 过程守卫入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + nexusops-rules env 注入 + exec Node 引擎；哨兵逻辑全在 guardian.mjs。
# nexusops-rules env 提供（project.yaml/project.local.yaml 的 nexusops.env） GUARDIAN_LOOP_THRESHOLD / GUARDIAN_MAX_FILES / GUARDIAN_BUDGET_MODE 等机器私有配置；
# Node 缺失静默 exit 0（失败静默红线）。用法：guardian.sh budget|postok|failure|prompt|session
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
root_dir="${CLAUDE_PROJECT_DIR:-${ZCODE_PROJECT_DIR:-$PWD}}"
# 配置统一走 nexusops-rules env（YAML 由 CLI 解析，bash 不解析 YAML）；CLI 缺失静默跳过。
rules_bin="${NEXUSOPS_RULES_BIN:-}"
[ -n "$rules_bin" ] || rules_bin="$(command -v nexusops-rules 2>/dev/null || true)"
if [ -n "$rules_bin" ]; then
  # set -a：env 输出是 KEY='value' 赋值（无 export），不自动导出的话 Node 引擎读不到配置
  set -a
  eval "$("$rules_bin" env 2>/dev/null)" || true
  set +a
  export NEXUSOPS_RULES_BIN="${NEXUSOPS_RULES_BIN:-$rules_bin}"
fi
node_bin=""
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_bin="$cand"
    break
  fi
done
[ -n "$node_bin" ] || exit 0
exec "$node_bin" "${dir}/guardian.mjs" "${1:-}"
