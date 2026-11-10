#!/usr/bin/env bash
# pytest-lint.sh —— autotest lint CLI 入口（兼容旧命令名）。
#
# 本文件只做两件事：解释器解析链 + exec Python 引擎。
# 解析链 python3 → python → py，逐个 --version 探测（跳过 WindowsApps 商店 stub）；
# 三者皆缺静默 exit 0。规则、作用域、档位、输出格式、退出码全部在 lint.py，shell 不承载任何检测逻辑。
# 退出码：0=干净或仅 W 提醒；1=有 B 红线。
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
exec "$py" "${dir}/lint.py" --cli "$@"
