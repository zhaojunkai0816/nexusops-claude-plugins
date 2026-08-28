#!/usr/bin/env bash
# devops-lint-hook.sh —— devops 插件 PostToolUse hook 包装。
#
# Edit/Write 落盘 Dockerfile*/部署脚本/*compose*.yml|yaml 后即时跑 lint,按规则档位分流:
#   - B 档红线违规 → 清单写 stderr + exit 2(PostToolUse 的 exit 2 把 stderr 反馈给 Claude 自行修复;
#     PostToolUse 本就无阻断能力,编辑已落盘,纯提示非阻塞)
#   - 仅 W 档提醒违规 → additionalContext JSON + exit 0(注入为工具结果旁的系统提醒,Claude 知悉
#     但不被强制修——给误报面大/修复路径不确定的规则用,如 compose 缺 healthcheck)
#   - 干净 / 非目标文件 / 脚本异常 / python3 缺失 → 一律静默 exit 0(失败静默硬约束,绝不干扰 Claude)
#
# 依赖:python3(解析 stdin JSON、拼 additionalContext;缺失即静默退出)。lint 引擎与本脚本同目录,不依赖环境变量。
set -uo pipefail

script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
[ -f "${script_dir}/devops-lint.sh" ] || exit 0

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

base="$(basename "$file_path" 2>/dev/null)"
case "$base" in
  Dockerfile*|*.sh|*compose*.yml|*compose*.yaml) ;;
  *) exit 0 ;;
esac

rc=0
out="$(bash "${script_dir}/devops-lint.sh" "$file_path" 2>/dev/null)" || rc=$?
[ -n "$out" ] || exit 0

# devops-lint.sh 退出码 1 = 含 B 档红线;输出首列是档位(B/W),展示时剥掉
if [ "$rc" -eq 1 ]; then
  echo "devops 插件 lint 发现红线(PostToolUse 自动检查,修复后无需重跑):" >&2
  printf '%s\n' "$out" | cut -f2- >&2
  exit 2
fi

# 仅 W 档提醒:additionalContext 注入(事实陈述措辞,不强制修),exit 0 不干扰
printf '%s\n' "$out" | cut -f2- | python3 -c '
import json, sys
ctx = "devops lint 提醒(非红线,可酌情处理):\n" + sys.stdin.read().rstrip("\n")
print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "PostToolUse",
        "additionalContext": ctx
    }
}, ensure_ascii=False))
' 2>/dev/null || true
exit 0
