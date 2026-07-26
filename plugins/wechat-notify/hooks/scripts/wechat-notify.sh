#!/usr/bin/env bash
# wechat-notify.sh —— Notification hook 触发时发企业微信群通知
#
# Claude Code 需要用户确认/注意时触发 Notification 事件，本脚本发一条消息到企微群 webhook，
# 让用户不在终端前也能收到提醒。
#
# 设计要点：
# - key 不进任何 git：先读 $WECHAT_WEBHOOK_KEY，再 fallback ~/.claude/hooks/wechat-webhook-key.txt，
#   都无则静默退出（不报错、不阻塞 Claude）。
# - 失败静默：hook 失败绝不影响 Claude 本身的通知机制，全程 || true + stderr 重定向。
# - 超时兜底：curl --max-time 5，防网络卡住拖慢 Claude。
# - payload 字段：hook_event_name / cwd 通用确定有；Notification 特有 message 字段待实测，
#   脚本同时 dump 完整 payload 到 ~/.claude/hooks/ 供诊断，确认字段后优化消息内容。

set -uo pipefail

WEBHOOK_URL_BASE="https://qyapi.weixin.qq.com/cgi-bin/webhook/send"
KEY_FILE="$HOME/.claude/hooks/wechat-webhook-key.txt"
PAYLOAD_DUMP="$HOME/.claude/hooks/last-notification-payload.json"

# 读 stdin（Notification payload JSON）
input=$(cat)

# dump 完整 payload 供诊断（确认 message 字段结构后可删此步）；放 ~/.claude 不进 git
mkdir -p "$HOME/.claude/hooks" 2>/dev/null
echo "$input" > "$PAYLOAD_DUMP" 2>/dev/null || true

# 提取通用字段（容错：缺字段不报错）
hook_event=$(echo "$input" | jq -r '.hook_event_name // empty' 2>/dev/null)
cwd=$(echo "$input" | jq -r '.cwd // empty' 2>/dev/null)

# 读 key：先 env，再 fallback 文件
webhook_key="${WECHAT_WEBHOOK_KEY:-}"
if [[ -z "$webhook_key" && -f "$KEY_FILE" ]]; then
  webhook_key=$(head -1 "$KEY_FILE" 2>/dev/null | tr -d '[:space:]')
fi

# key 缺失则静默退出（不报错、不阻塞 Claude）
if [[ -z "$webhook_key" ]]; then
  exit 0
fi

# 组装消息文本（cwd 取短路径：用 ~ 替换 $HOME 减少噪音）
short_cwd="$cwd"
if [[ -n "$cwd" && -n "$HOME" ]]; then
  short_cwd="${cwd/#$HOME/~}"
fi

# 用 jq -Rs 构造企微 text 消息 JSON body（防转义错）
msg_body=$(jq -n --arg text "Claude 需要你确认
事件: ${hook_event:-Notification}
目录: ${short_cwd:-未知}" '{msgtype:"text",text:{content:$text}}' 2>/dev/null)

if [[ -z "$msg_body" ]]; then
  exit 0
fi

# POST 企微 webhook，超时兜底，失败静默
curl -s -X POST "${WEBHOOK_URL_BASE}?key=${webhook_key}" \
  -H 'Content-Type: application/json' \
  -d "$msg_body" \
  --max-time 5 >/dev/null 2>&1 || true

exit 0
