#!/usr/bin/env bash
# knowledge-reminder.sh —— 知识沉淀候选提醒入口（Stop，Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Node 适配器；Node 缺失/任何失败静默 exit 0（失败静默红线）。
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
exec "$node_bin" "${dir}/knowledge-reminder.mjs"