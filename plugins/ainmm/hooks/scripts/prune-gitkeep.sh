#!/usr/bin/env bash
# prune-gitkeep.sh —— 过期 .gitkeep 清理 hook 包装（settings hook 统一入口）。
#
# hooks.json 无法在 Windows 解析 python3(该常名仅 macOS/Linux 有),事件 hook 统一经本包装器
# 以 python3 → python → py 解析链定位解释器再 exec prune-gitkeep.py;三者皆缺静默 exit 0
# (失败静默硬约束)。stdin 的 hook payload JSON 原样透传给 prune-gitkeep.py。
set -uo pipefail

plugin_root="$(cd "$(dirname "$0" 2>/dev/null)/../.." 2>/dev/null && pwd)" || exit 0
target="${plugin_root}/scripts/prune-gitkeep.py"
[ -f "$target" ] || exit 0

py_bin="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)" || exit 0
exec "$py_bin" "$target" "$@"
