#!/usr/bin/env bash
# 规则共享助手(被 rules/P*.sh source,文件名 _ 前缀不参与入口自动发现)。
# 规则脚本契约:入参 <file>,命中输出 `<行号>\t<码>\t<提示>\t<档位>`(无命中无输出),恒 exit 0。
set -uo pipefail

# emit_hits <file> <code> <msg> <grep -E pattern> [sev]
# 单行 grep -E 型规则通用实现:逐命中输出行号 + 规则码 + 提示 + 档位
# 档位第 4 列:B=红线(exit 2 反馈强修)/ W=提醒(additionalContext 注入,不强制);缺省 B
# 与 java/react/devops 三插件同构(0.4.1 起对齐两档架构)
emit_hits() {
  local file="$1" code="$2" msg="$3" pattern="$4" sev="${5:-B}"
  grep -nE "$pattern" -- "$file" 2>/dev/null | while IFS= read -r hit; do
    printf '%s\t%s\t%s\t%s\n' "${hit%%:*}" "$code" "$msg" "$sev"
  done
  return 0
}
