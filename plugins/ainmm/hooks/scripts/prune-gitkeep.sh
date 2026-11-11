#!/usr/bin/env bash
# prune-gitkeep.sh —— 过期 .gitkeep 清理 hook 入口（SessionStart / Stop）。
#
# 规则实现在 nexusops-rules CLI（`project --fix`，规则 project-gitkeep-lifecycle）；
# 本脚本只做 CLI 定位与静默容错——CLI 缺失/失败一律静默 exit 0（失败静默硬约束）。
set -uo pipefail
root_dir="${CLAUDE_PROJECT_DIR:-${ZCODE_PROJECT_DIR:-$PWD}}"
if [ -f "$root_dir/project.local" ]; then
  set -a
  . "$root_dir/project.local" 2>/dev/null || true
  set +a
fi
bin="${NEXUSOPS_RULES_BIN:-}"
if [ -z "$bin" ]; then
  if command -v nexusops-rules >/dev/null 2>&1; then
    bin="nexusops-rules"
  else
    exit 0
  fi
fi
cd "$root_dir" 2>/dev/null || exit 0
"$bin" project --fix >/dev/null 2>&1 || true
exit 0
