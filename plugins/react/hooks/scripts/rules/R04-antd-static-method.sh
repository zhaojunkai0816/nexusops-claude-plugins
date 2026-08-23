#!/usr/bin/env bash
# R04-antd-static-method.sh —— antd 静态方法(ts/tsx)。
# 静态方法注入未分层样式压过 @layer antd,必须 <App> 包根 + App.useApp() 拿实例。
# 机械检测两形态:①行首锚定的 import 从 antd 直导 message/notification(实例用法从 useApp 取,不会这样导入;
#   锚定 ^import 排除注释里的示例 import);②Modal.confirm/info/... 大写静态调用(小写 modal.confirm 是 useApp 实例,不报)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.tsx|*.ts) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" R04 "禁从 antd 直导 message/notification 走静态方法,须 App.useApp() 拿实例" \
  '^[[:space:]]*import[[:space:]]*\{[^}]*(message|notification)[^}]*\}[[:space:]]*from[[:space:]]*["'"'"']antd["'"'"']'
emit_hits "$file" R04 "Modal.confirm 等静态方法须改 App.useApp() 的 modal 实例" \
  '(^|[^A-Za-z0-9_.])Modal\.(confirm|info|success|error|warning|warn)\('
exit 0
