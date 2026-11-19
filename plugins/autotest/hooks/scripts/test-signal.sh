#!/usr/bin/env bash
# test-signal.sh —— 测试结果摘要入口（PostToolUse Bash，Claude Code / ZCode 共用）。
#
# 先按 stdin JSON 的命令做廉价预检，非测试命令直接退出，不启动 Node；
# 命中后再交给 test-signal.mjs 解析输出。Node 缺失/任何失败静默 exit 0（失败静默红线）。
set -uo pipefail

payload="$(cat)"
printf '%s' "$payload" |
  grep -Eq '"command"[[:space:]]*:[[:space:]]*"(pytest|python3?|py|npm|pnpm|yarn|npx|vitest)([[:space:]]|")' ||
  exit 0

dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
node_bin=""
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_bin="$cand"
    break
  fi
done
[ -n "$node_bin" ] || exit 0

printf '%s' "$payload" | "$node_bin" "${dir}/test-signal.mjs"
exit 0