#!/usr/bin/env bash
# wechat-notify.sh —— Notification hook 触发时发企业微信群通知
#
# Claude Code 需要用户确认/注意时触发 Notification 事件，本脚本发一条消息到企微群 webhook，
# 让用户不在终端前也能收到提醒。
#
# 设计要点：
# - key 不进任何 git：放 ~/.claude/.env（WECHAT_WEBHOOK_KEY=xxx），脚本 source 该文件读 env。
# - 失败静默：hook 失败绝不影响 Claude 本身的通知机制，全程 || true + stderr 重定向。
# - 超时兜底：curl --max-time 5，防网络卡住拖慢 Claude。
# - payload 字段：hook_event_name / cwd 通用确定有；Notification 特有 message 字段待实测，
#   脚本同时 dump 完整 payload 到 ~/.claude/hooks/ 供诊断，确认字段后优化消息内容。

set -uo pipefail

WEBHOOK_URL_BASE="https://qyapi.weixin.qq.com/cgi-bin/webhook/send"
ENV_FILE="$HOME/.claude/.env"
PAYLOAD_DUMP="$HOME/.claude/hooks/last-notification-payload.json"

# 读 stdin（Notification payload JSON）
input=$(cat)

# dump 完整 payload 供诊断（确认 message 字段结构后可删此步）；放 ~/.claude 不进 git
mkdir -p "$HOME/.claude/hooks" 2>/dev/null
echo "$input" > "$PAYLOAD_DUMP" 2>/dev/null || true

# 提取通用字段（容错：缺字段不报错）
hook_event=$(echo "$input" | jq -r '.hook_event_name // empty' 2>/dev/null)
cwd=$(echo "$input" | jq -r '.cwd // empty' 2>/dev/null)

# 提取通知专属字段（Notification hook 通常带 message；不同版本字段名可能不同，全取）
message=$(echo "$input" | jq -r '.message // empty' 2>/dev/null)
reason=$(echo "$input" | jq -r '.reason // empty' 2>/dev/null)
title=$(echo "$input" | jq -r '.title // empty' 2>/dev/null)
# 剩余未知字段（排除已知字段后），用 jq 列出来，便于消息里带上更多上下文
extra_fields=$(echo "$input" | jq -r 'to_entries | map(select(.key | IN("hook_event_name","cwd","message","reason","title","session_id","transcript_path","permission_mode") | not)) | .[] | "  \(.key): \(.value)"' 2>/dev/null | head -20)

# 读 key：source ~/.claude/.env（set -a 让变量进环境），再取 WECHAT_WEBHOOK_KEY
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
webhook_key="${WECHAT_WEBHOOK_KEY:-}"

# key 缺失则静默退出（不报错、不阻塞 Claude）
if [[ -z "$webhook_key" ]]; then
  exit 0
fi

# 组装 markdown 消息（企微 markdown 类型，支持标题/加粗/引用/颜色，比 text 美观）
# cwd 取短路径：用 ~ 替换 $HOME 减少噪音
short_cwd="$cwd"
if [[ -n "$cwd" && -n "$HOME" ]]; then
  short_cwd="${cwd/#$HOME/~}"
fi

# 组装 markdown 内容：标题 + 通知文案（message/reason/title）+ 目录 + 额外字段
# 配色克制：主体加粗，状态码用 warning 色（需关注信号），目录 comment 灰弱化
# 字段标签用行内代码做"标签化"，比"内容:"更结构化
md_lines=("## 🔔 Claude 通知" "")
# 通知主体：优先 message，否则 reason，否则 title，都没有则给通用提示
if [[ -n "$message" ]]; then
  md_lines+=("\`内容\` ${message}")
elif [[ -n "$reason" ]]; then
  md_lines+=("\`原因\` <font color=\"warning\">${reason}</font>")
elif [[ -n "$title" ]]; then
  md_lines+=("\`标题\` ${title}")
else
  md_lines+=("> <font color=\"comment\">Claude 正在等你确认</font>")
fi
# 次要字段（若 message 与 reason 都有，把另一个也带上，reason 用 warning 信号色）
[[ -n "$reason" && -n "$message" ]] && md_lines+=("\`原因\` <font color=\"warning\">${reason}</font>")
[[ -n "$title" && -n "$message" ]] && md_lines+=("\`标题\` ${title}")
# 目录弱化：comment 灰 + 行内代码，放底部
md_lines+=("")
md_lines+=("<font color=\"comment\">目录 \`${short_cwd:-未知}\`</font>")
# 额外字段（非已知字段），用代码块风格列出
if [[ -n "$extra_fields" ]]; then
  md_lines+=("")
  md_lines+=("\`其他\`")
  md_lines+=("\`\`\`")
  md_lines+=("$extra_fields")
  md_lines+=("\`\`\`")
fi
md=$(printf '%s\n' "${md_lines[@]}")

# 用 jq -Rs 构造企微 markdown 消息 JSON body（防转义错）
msg_body=$(jq -n --arg content "$md" '{msgtype:"markdown",markdown:{content:$content}}' 2>/dev/null)

if [[ -z "$msg_body" ]]; then
  exit 0
fi

# POST 企微 webhook，超时兜底，失败静默
curl -s -X POST "${WEBHOOK_URL_BASE}?key=${webhook_key}" \
  -H 'Content-Type: application/json' \
  -d "$msg_body" \
  --max-time 5 >/dev/null 2>&1 || true

exit 0
