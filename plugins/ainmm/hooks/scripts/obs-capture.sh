#!/usr/bin/env bash
# obs-capture.sh —— ainmm 观测采集 hook 包装(settings hook 统一入口)。
#
# hooks.json 无法在 Windows 解析 python3(该常名仅 macOS/Linux 有),事件 hook 统一经本包装器
# 以 python3 → python → py 解析链定位解释器再 exec obs-capture.py;逐个 --version 探测跳过
# WindowsApps 的 python 商店 stub(退出码非 0);三者皆缺静默 exit 0(失败静默硬约束)。
# mod(register.ts/lifeguard.ts)侧由 TS resolvePython 同链探测,语义一致。
# stdin 的 hook payload JSON 原样透传给 obs-capture.py。
set -uo pipefail

plugin_root="$(cd "$(dirname "$0" 2>/dev/null)/../.." 2>/dev/null && pwd)" || exit 0
target="${plugin_root}/scripts/obs-capture.py"
[ -f "$target" ] || exit 0

py_bin=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    py_bin="$cand"
    break
  fi
done
[ -n "$py_bin" ] || exit 0

export PYTHONIOENCODING=utf-8
exec "$py_bin" "$target" "$@"
