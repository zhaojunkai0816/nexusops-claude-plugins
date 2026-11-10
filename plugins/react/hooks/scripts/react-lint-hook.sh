#!/usr/bin/env bash
# react-lint-hook.sh —— react PostToolUse hook 入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Python 引擎；stdin JSON、跨工具输出协议、档位分流全在 lint.py。
# ZCode 侧红线走 additionalContext（其 PostToolUse 无 exit 2 语义）；Claude Code 保持 exit 2 + stderr。
# 出错静默 exit 0，不阻塞模型。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
py="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)" || exit 0
exec "$py" "${dir}/lint.py" --hook
