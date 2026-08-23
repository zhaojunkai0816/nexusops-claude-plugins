#!/usr/bin/env bash
# 规则共享助手（被 rules/J*.sh source，文件名 _ 前缀不参与入口自动发现）。
# 规则脚本契约：入参 <file>，命中输出 `<行号>\t<code>\t<提示>`（无命中无输出），恒 exit 0。
set -uo pipefail

# emit_hits <file> <code> <msg> <grep -E pattern>
# 单行 grep -E 型规则通用实现：逐命中输出行号 + 规则码 + 提示
emit_hits() {
  local file="$1" code="$2" msg="$3" pattern="$4"
  grep -nE "$pattern" -- "$file" 2>/dev/null | while IFS= read -r hit; do
    printf '%s\t%s\t%s\n' "${hit%%:*}" "$code" "$msg"
  done
  return 0
}
