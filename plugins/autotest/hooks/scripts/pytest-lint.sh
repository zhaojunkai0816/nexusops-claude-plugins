#!/usr/bin/env bash
# pytest-lint.sh —— autotest lint CLI 入口（兼容旧命令名）。
#
# 本文件只做两件事：解释器解析链 + exec Python 引擎。
# 规则、作用域、档位、输出格式、退出码全部在 lint.py，shell 不承载任何检测逻辑。
# 退出码：0=干净或仅 W 提醒；1=有 B 红线。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
py="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)" || exit 0
exec "$py" "${dir}/lint.py" --cli "$@"
