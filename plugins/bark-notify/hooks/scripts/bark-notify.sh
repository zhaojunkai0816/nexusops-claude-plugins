#!/usr/bin/env bash
# bark-notify.sh —— Notification(permission_prompt) 触发时推 Bark 到 iPhone
#
# Claude 需要你批准某次工具使用（权限确认）时触发 Notification 的 permission_prompt，
# 本脚本推一条 Bark 通知到你手机，让你不在电脑前也能收到"该回来确认了"。
#
# hooks.json 的 Notification matcher 已限定 permission_prompt，故本脚本只在权限确认时跑；
# idle_prompt（空闲等待输入）/ elicitation / agent 等其它通知类型不发，避免刷屏。
#
# 配置（放 ~/.claude/.env，不进 git）：
#   BARK_KEY=<你的 Bark 设备 key>          # Bark app 首页那串
#   BARK_SERVER=https://api.day.app         # 可选，默认官方；自建填你的地址
#
# 设计要点：
# - key 不进任何 git：放 ~/.claude/.env（set -a source），缺失静默退出。
# - 失败静默：hook 失败绝不影响 Claude 本身的通知机制，全程 || true + stderr 重定向。
# - 超时兜底：curl --max-time 5。
# - 走 POST JSON（title/body），支持中文/多行；level=timeSensitive 穿透 iOS 专注模式。

set -uo pipefail

BARK_SERVER_DEFAULT="https://api.day.app"
ENV_FILE="$HOME/.claude/.env"

# 读 stdin（Notification payload JSON）
input=$(cat)

# 提取通用字段（容错：缺字段不报错）
cwd=$(echo "$input" | jq -r '.cwd // empty' 2>/dev/null)

# Notification 专属字段：message（正文）/ title（可选）
message=$(echo "$input" | jq -r '.message // empty' 2>/dev/null)
ntitle=$(echo "$input" | jq -r '.title // empty' 2>/dev/null)

# 读配置：source ~/.claude/.env（set -a 让变量进环境）
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
bark_key="${BARK_KEY:-}"
bark_server="${BARK_SERVER:-$BARK_SERVER_DEFAULT}"
bark_server="${bark_server%/}"  # 去尾斜杠，防 // 双斜杠

# key 缺失则静默退出（不报错、不阻塞 Claude）
[[ -z "$bark_key" ]] && exit 0

# cwd 取短路径：用 ~ 替换 $HOME 减少噪音
short_cwd="$cwd"
if [[ -n "$cwd" && -n "$HOME" ]]; then
  short_cwd="${cwd/#$HOME/~}"
fi

# 组装 title/body（纯文本，Bark 走 APNs 不支持 markdown）
notify_title="🔔 Claude 需要你确认"
if [[ -n "$message" ]]; then
  notify_body="$message"
elif [[ -n "$ntitle" ]]; then
  notify_body="$ntitle"
else
  notify_body="Claude 正在等你确认"
fi
[[ -n "$short_cwd" ]] && notify_body="${notify_body}

📁 ${short_cwd}"

# 构造 Bark POST JSON（group 聚合、level 穿透专注模式）
msg_body=$(jq -n \
  --arg title "$notify_title" \
  --arg body "$notify_body" \
  --arg group "Claude" \
  --arg level "timeSensitive" \
  '{title:$title, body:$body, group:$group, level:$level}' 2>/dev/null)
[[ -z "$msg_body" ]] && exit 0

# POST Bark，超时兜底，失败静默
curl -s -X POST "${bark_server}/${bark_key}" \
  -H 'Content-Type: application/json' \
  -d "$msg_body" \
  --max-time 5 >/dev/null 2>&1 || true

exit 0
