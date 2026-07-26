#!/usr/bin/env bash
# wechat-ask-notify.sh —— PreToolUse hook 拦截 AskUserQuestion，发详细企微通知
#
# Claude 要问用户问题时，先调 AskUserQuestion 工具。本 hook 在该工具执行前触发，
# 从 tool_input.questions 提取问题标题 + 选项，发企微通知，让用户不在终端前也能
# 知道"Claude 在问什么、有哪些选项"。
#
# 与 wechat-notify.sh（Notification hook）协作：
# - Notification hook 发笼统"等你确认"
# - 本 hook（PreToolUse + AskUserQuestion）发具体"问什么 + 选项"
# 两者可能同时触发（AskUserQuestion 通常也触发 Notification），内容互补不重复。
#
# 设计要点：
# - key 读 ~/.claude/.env（同 wechat-notify.sh）
# - 失败静默：hook 失败绝不阻塞 AskUserQuestion 工具执行
# - 超时兜底：curl --max-time 5
# - 只拦 AskUserQuestion（matcher 在 hooks.json 配），脚本内再校验 tool_name

set -uo pipefail

WEBHOOK_URL_BASE="https://qyapi.weixin.qq.com/cgi-bin/webhook/send"
ENV_FILE="$HOME/.claude/.env"

# 读 stdin（PreToolUse payload JSON）
input=$(cat)

# 校验 tool_name（matcher 已限 AskUserQuestion，双保险）
tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null)
if [[ "$tool_name" != "AskUserQuestion" ]]; then
  exit 0
fi

# 提取 cwd（项目目录）
cwd=$(echo "$input" | jq -r '.cwd // empty' 2>/dev/null)
short_cwd="$cwd"
if [[ -n "$cwd" && -n "$HOME" ]]; then
  short_cwd="${cwd/#$HOME/~}"
fi

# 读 key：source ~/.claude/.env
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
webhook_key="${WECHAT_WEBHOOK_KEY:-}"
if [[ -z "$webhook_key" ]]; then
  exit 0
fi

# 提取 questions 数组，用 Python 解析（jq 复杂嵌套不如 Python 稳）
# 输出 markdown 文本，bash 接收
md=$(echo "$input" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
questions = data.get('tool_input', {}).get('questions', []) or []
if not questions:
    sys.exit(0)
lines = ['## ❓ Claude 在问你']
for i, q in enumerate(questions, 1):
    header = q.get('header', '')
    question = q.get('question', '')
    multi = q.get('multiSelect', False)
    # 问题标题（header 作为小标题，question 作为正文）
    if header:
        lines.append(f'**{i}. {header}**' + ('（可多选）' if multi else ''))
    if question:
        lines.append(f'> {question}')
    # 选项列表
    options = q.get('options', []) or []
    for opt in options:
        label = opt.get('label', '')
        desc = opt.get('description', '')
        if label:
            line = f'- **{label}**'
            if desc:
                line += f' — {desc}'
            lines.append(line)
cwd = data.get('cwd', '')
if cwd and cwd.startswith('$HOME'):
    cwd = '~' + cwd[len('$HOME'):]
if cwd:
    lines.append(f'> **目录：** \`{cwd}\`')
print('\n'.join(lines))
" 2>/dev/null) || exit 0

# Python 输出为空（解析失败/无 questions）→ 静默退出
if [[ -z "$md" ]]; then
  exit 0
fi

# 用 jq -Rs 构造企微 markdown 消息 JSON body
msg_body=$(jq -n --arg content "$md" '{msgtype:"markdown",markdown:{content:$content}}' 2>/dev/null)
if [[ -z "$msg_body" ]]; then
  exit 0
fi

# POST 企微 webhook，超时兜底，失败静默（绝不阻塞 AskUserQuestion 工具执行）
curl -s -X POST "${WEBHOOK_URL_BASE}?key=${webhook_key}" \
  -H 'Content-Type: application/json' \
  -d "$msg_body" \
  --max-time 5 >/dev/null 2>&1 || true

exit 0
