#!/usr/bin/env bash
# pytest-stop-review.sh —— autotest Stop 收尾复查 hook 入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Python 复查器；stdin JSON、循环护栏、block 协议全在 pytest-stop-review.py。
# 复查器自身失败静默 exit 0（复查不做硬拦，绝不锁死会话）。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
py=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    py="$cand"
    break
  fi
done
[ -n "$py" ] || exit 0
export PYTHONIOENCODING=utf-8
exec "$py" "${dir}/pytest-stop-review.py"
