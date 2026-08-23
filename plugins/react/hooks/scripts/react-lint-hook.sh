#!/usr/bin/env bash
# react-lint-hook.sh —— react 插件 PostToolUse hook 包装。
#
# Edit/Write 落盘 .tsx/.ts/.css 后即时跑红线 lint:
#   - 有违规 → 违规清单写 stderr + exit 2(PostToolUse 的 exit 2 把 stderr 反馈给 Claude 自行修复;
#     PostToolUse 本就无阻断能力,编辑已落盘,纯提示非阻塞)
#   - 非 .tsx/.ts/.css / 脚本异常 / python3 缺失 → 一律静默 exit 0(失败静默硬约束,绝不干扰 Claude)
#
# 依赖:python3(解析 stdin JSON;缺失即静默退出)。lint 引擎与本脚本同目录,不依赖环境变量。
set -uo pipefail

script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
[ -f "${script_dir}/react-lint.sh" ] || exit 0

input="$(cat 2>/dev/null)" || exit 0
[ -n "$input" ] || exit 0

file_path="$(printf '%s' "$input" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
    print(d.get("tool_input", {}).get("file_path", ""))
except Exception:
    pass
' 2>/dev/null)" || exit 0
[ -n "$file_path" ] || exit 0

case "$file_path" in
  *.tsx|*.ts|*.css) ;;
  *) exit 0 ;;
esac

out="$(bash "${script_dir}/react-lint.sh" "$file_path" 2>/dev/null)" || true
if [ -n "$out" ]; then
  echo "react 插件 lint 发现红线(PostToolUse 自动检查,修复后无需重跑):" >&2
  printf '%s\n' "$out" >&2
  exit 2
fi
exit 0
