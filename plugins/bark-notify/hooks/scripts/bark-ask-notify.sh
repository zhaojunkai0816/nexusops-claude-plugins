#!/usr/bin/env bash
# bark-ask-notify.sh —— PreToolUse 拦截 AskUserQuestion，推 Bark 详细通知
#
# Claude 要问你问题时调 AskUserQuestion 工具，本 hook 在工具执行前触发，
# 从 tool_input.questions 提取问题标题 + 选项，组装纯文本推到 Bark。
#
# 与 bark-notify.sh（permission_prompt）互补：那个发"需要确认"，这个发"在问什么+选项"。
#
# 配置同 bark-notify.sh（BARK_KEY / BARK_SERVER 放 ~/.claude/.env）。
# 失败静默：绝不阻塞 AskUserQuestion 工具执行。

set -uo pipefail

BARK_SERVER_DEFAULT="https://api.day.app"
ENV_FILE="$HOME/.claude/.env"

# 读 stdin（PreToolUse payload JSON）
input=$(cat)

# 校验 tool_name（matcher 已限 AskUserQuestion，双保险）
tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null)
[[ "$tool_name" != "AskUserQuestion" ]] && exit 0

# 读配置：source ~/.claude/.env
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
bark_key="${BARK_KEY:-}"
bark_server="${BARK_SERVER:-$BARK_SERVER_DEFAULT}"
bark_server="${bark_server%/}"
[[ -z "$bark_key" ]] && exit 0

# 用 Python 解析 questions，组装纯文本 body（jq 处理嵌套数组不如 Python 稳）
body=$(echo "$input" | python3 -c "
import json, sys, os
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
questions = data.get('tool_input', {}).get('questions', []) or []
if not questions:
    sys.exit(0)
lines = []
for i, q in enumerate(questions, 1):
    header = q.get('header', '')
    question = q.get('question', '')
    if header:
        mark = '（可多选）' if q.get('multiSelect') else ''
        lines.append(f'{i}. {header}{mark}')
    if question:
        lines.append(question)
    for opt in (q.get('options', []) or []):
        label = opt.get('label', '')
        desc = opt.get('description', '')
        if not label:
            continue
        tag = ' 推荐' if '推荐' in label else ''
        label = label.replace('(推荐)', '').replace('（推荐）', '').strip()
        lines.append(f'  · {label}{tag}' + (f' — {desc}' if desc else ''))
    lines.append('')
cwd = data.get('cwd', '')
home = os.environ.get('HOME', '')
if cwd and home and cwd.startswith(home):
    cwd = '~' + cwd[len(home):]
if cwd:
    lines.append(f'📁 {cwd}')
print('\n'.join(lines).rstrip())
" 2>/dev/null) || exit 0

# Python 输出为空（解析失败/无 questions）→ 静默退出
[[ -z "$body" ]] && exit 0

# 构造 Bark POST JSON（group 聚合、level 穿透专注模式）
msg_body=$(jq -n \
  --arg body "$body" \
  --arg group "Claude" \
  --arg level "timeSensitive" \
  '{title:"❓ Claude 在问你", body:$body, group:$group, level:$level}' 2>/dev/null)
[[ -z "$msg_body" ]] && exit 0

# POST Bark，超时兜底，失败静默（绝不阻塞 AskUserQuestion 工具执行）
curl -s -X POST "${bark_server}/${bark_key}" \
  -H 'Content-Type: application/json' \
  -d "$msg_body" \
  --max-time 5 >/dev/null 2>&1 || true

exit 0
