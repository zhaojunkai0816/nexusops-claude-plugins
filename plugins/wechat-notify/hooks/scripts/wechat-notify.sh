#!/usr/bin/env bash
# wechat-notify.sh —— Notification(permission_prompt) 触发时发企业微信群通知
#
# Claude 需要你批准某次工具使用（权限确认）时触发 Notification 的 permission_prompt，
# 本脚本发一条消息到企微群 webhook，让你不在终端前也能收到"该回来确认了"。
#
# hooks.json 的 Notification matcher 已限定 permission_prompt，故本脚本只在权限确认时跑；
# idle_prompt（空闲等待输入）/ elicitation / agent 等其它通知类型一律不发，避免刷屏。
#
# 设计要点：
# - key 不进任何 git：放 ~/.claude/.env（WECHAT_WEBHOOK_KEY=xxx），脚本 source 该文件读 env。
# - 失败静默：hook 失败绝不影响 Claude 本身的通知机制，全程 || true + stderr 重定向。
# - 超时兜底：curl --max-time 5，防网络卡住拖慢 Claude。
# - Notification payload：message（正文，优先）/ title（可选）。
#   注意：Notification 没有 reason 字段（那是 Stop/PermissionDenied 等事件的字段），
#   区分通知类型用 notification_type，由 hooks.json matcher 限定，脚本内不必再判。

set -uo pipefail

WEBHOOK_URL_BASE="https://qyapi.weixin.qq.com/cgi-bin/webhook/send"
ENV_FILE="$HOME/.claude/.env"

# 读 stdin（Notification payload JSON）
input=$(cat)

# 提取通用字段（容错：缺字段不报错）
cwd=$(echo "$input" | jq -r '.cwd // empty' 2>/dev/null)

# Notification 专属字段：message（正文）/ title（可选）
message=$(echo "$input" | jq -r '.message // empty' 2>/dev/null)
title=$(echo "$input" | jq -r '.title // empty' 2>/dev/null)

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

# 组装 markdown 消息（企微 markdown 类型，支持标题/加粗/引用/颜色）
# cwd 取短路径：用 ~ 替换 $HOME 减少噪音
short_cwd="$cwd"
if [[ -n "$cwd" && -n "$HOME" ]]; then
  short_cwd="${cwd/#$HOME/~}"
fi

# 主体：优先 message，其次 title，都没有则通用提示
# 配色克制：主体加粗，目录 comment 灰弱化放底部
md_lines=("## 🔔 Claude 需要你确认" "")
if [[ -n "$message" ]]; then
  md_lines+=("${message}")
elif [[ -n "$title" ]]; then
  md_lines+=("\`标题\` ${title}")
else
  md_lines+=("> <font color=\"comment\">Claude 正在等你确认</font>")
fi
# title 作次要信息（若 message 也在）
[[ -n "$title" && -n "$message" ]] && md_lines+=("<font color=\"comment\">${title}</font>")
# 目录弱化：comment 灰 + 行内代码，放底部
md_lines+=("")
md_lines+=("<font color=\"comment\">目录 \`${short_cwd:-未知}\`</font>")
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
