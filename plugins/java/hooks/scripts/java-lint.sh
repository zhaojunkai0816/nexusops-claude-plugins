#!/usr/bin/env bash
# java-lint.sh —— java lint CLI 入口。
#
# 只做解释器解析链 + exec Python 引擎；规则、作用域、档位、输出与退出码全在 lint.py / rules_java.py。
# 退出码：0=干净或仅 W 提醒；1=有 B 红线。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
py="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)" || exit 0
exec "$py" "${dir}/lint.py" --cli "$@"
