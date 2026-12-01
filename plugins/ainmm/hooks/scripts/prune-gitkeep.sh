#!/usr/bin/env bash
# prune-gitkeep.sh —— 过期 .gitkeep 清理 hook 入口（SessionStart / Stop）。
#
# 规则实现已迁入本插件（prune-gitkeep.mjs，零依赖）；本脚本只做 Node 定位与静默容错——
# Node 缺失/失败一律静默 exit 0（失败静默硬约束）。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
node_bin=""
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_bin="$cand"
    break
  fi
done
[ -n "$node_bin" ] || exit 0
"$node_bin" "${dir}/prune-gitkeep.mjs" >/dev/null 2>&1 || true
exit 0
