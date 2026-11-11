#!/usr/bin/env bash
# react-lint-hook.sh —— react PostToolUse hook 入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Python 引擎；stdin JSON、跨工具输出协议、档位分流全在 lint.py。
# ZCode 侧红线走 additionalContext（其 PostToolUse 无 exit 2 语义）；Claude Code 保持 exit 2 + stderr。
# 引擎基础设施异常时按 REACT_LINT_FAILURE_MODE（project.local，open 默认/strict 拦截）分流。
# 出错静默 exit 0，不阻塞模型。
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
exec "$py" "${dir}/lint.py" --hook
