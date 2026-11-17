#!/usr/bin/env bash
# guardian.sh —— guardian 过程守卫入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + project.local 注入 + exec Node 引擎；哨兵逻辑全在 guardian.mjs。
# project.local 提供 GUARDIAN_LOOP_THRESHOLD / GUARDIAN_MAX_FILES / GUARDIAN_BUDGET_MODE 等机器私有配置；
# Node 缺失静默 exit 0（失败静默红线）。用法：guardian.sh budget|postok|failure|prompt|session
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
root_dir="${CLAUDE_PROJECT_DIR:-${ZCODE_PROJECT_DIR:-$PWD}}"
if [ -f "$root_dir/project.local" ]; then
  set -a
  . "$root_dir/project.local" 2>/dev/null || true
  set +a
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
