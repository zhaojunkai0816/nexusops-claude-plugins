#!/usr/bin/env bash
# pytest-lint-hook.sh —— autotest PostToolUse hook 入口（Claude Code / ZCode 共用）。
#
# 本文件只做两件事：解释器解析链 + exec Python 引擎。
# stdin JSON 解析、跨工具输出协议（Claude Code exit 2+stderr / ZCode additionalContext）、
# 档位分流全部在 lint.py；shell 出错静默 exit 0，不阻塞模型。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
py="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)" || exit 0
exec "$py" "${dir}/lint.py" --hook
