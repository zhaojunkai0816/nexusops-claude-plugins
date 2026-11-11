#!/usr/bin/env bash
# git-gate.sh —— security Git 凭据门禁 hook 入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Python 门禁引擎；命令识别、模式扫描、deny 协议、
# SECURITY_GIT_GATE_FAILURE_MODE（project.local，open 默认/strict 拦截）全在 git_gate.py。
# PreToolUse deny 用 permissionDecision JSON（两边工具协议同形）；引擎异常 open 静默放行。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# project.local：机器私有 KEY=value（缺失静默跳过；约定见仓库 plugin-config 规范）。
# ZCode 不注 CLAUDE_PROJECT_DIR，回退 ZCODE_PROJECT_DIR，再回退 cwd（hook 工作目录=项目目录）。
root_dir="${CLAUDE_PROJECT_DIR:-${ZCODE_PROJECT_DIR:-$PWD}}"
if [ -f "$root_dir/project.local" ]; then
  set -a
  . "$root_dir/project.local" 2>/dev/null || true
  set +a
fi
py=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    py="$cand"
    break
  fi
done
[ -n "$py" ] || exit 0
export PYTHONIOENCODING=utf-8
exec "$py" "${dir}/git_gate.py"
