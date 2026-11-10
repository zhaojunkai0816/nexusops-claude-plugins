#!/usr/bin/env bash
# java-lint.sh —— java lint CLI 入口。
#
# 只做解释器解析链 + exec Python 引擎；规则、作用域、档位、输出与退出码全在 lint.py / rules_java.py。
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
