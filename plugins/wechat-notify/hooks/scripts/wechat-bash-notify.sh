#!/usr/bin/env bash
# wechat-bash-notify.sh —— PreToolUse hook 拦截 Bash,发"即将执行命令"企微通知
#
# Claude 要执行 Bash 命令时,权限弹窗之前先发通知,让用户不在终端前也能知道
# "Claude 即将跑什么命令、可能需要回来确认"。发完即放行,绝不阻塞工具执行。
#
# 与 wechat-notify.sh(Notification hook)的区别:
# - Notification 在权限弹窗出现后触发,发"等你确认"
# - 本 hook 在工具执行前触发,发"即将执行 X",更早一步
# 两者可能同时触发(需权限的 Bash 也会触发 Notification),内容互补不重复。
#
# 设计要点:
# - key 读 ~/.claude/.env(同 wechat-notify.sh)
# - 失败静默:hook 失败绝不阻塞 Bash 工具执行,全程 || true + stderr 重定向
# - 超时兜底:curl --max-time 5
# - 只拦 Bash(matcher 在 hooks.json 配),脚本内再校验 tool_name
# - 发完即放行:exit 0 不返回任何决定,正常权限流程照常走

set -uo pipefail

WEBHOOK_URL_BASE="https://qyapi.weixin.qq.com/cgi-bin/webhook/send"
ENV_FILE="$HOME/.claude/.env"

# 读 stdin(PreToolUse payload JSON)
input=$(cat)

# 校验 tool_name(matcher 已限 Bash,双保险)
tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null)
if [[ "$tool_name" != "Bash" ]]; then
  exit 0
fi

# 提取 cwd(项目目录)
cwd=$(echo "$input" | jq -r '.cwd // empty' 2>/dev/null)
short_cwd="$cwd"
if [[ -n "$cwd" && -n "$HOME" ]]; then
  short_cwd="${cwd/#$HOME/~}"
fi

# 读 key:source ~/.claude/.env
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
webhook_key="${WECHAT_WEBHOOK_KEY:-}"
if [[ -z "$webhook_key" ]]; then
  exit 0
fi

# 提取 Bash 命令(tool_input.command)
command_text=$(echo "$input" | jq -r '.tool_input.command // empty' 2>/dev/null)

# 命令为空(异常 payload)→ 静默退出
if [[ -z "$command_text" ]]; then
  exit 0
fi

# 组装 markdown 消息:标题 + 命令体(代码块) + 目录
# 配色克制:标题加粗,命令用代码块保持原样,目录 comment 灰弱化
# 多行命令用代码块包裹,企微 markdown 代码块不支持语法高亮但能保换行
md_lines=("## ⚡ Claude 即将执行 Bash" "")
md_lines+=("\`\`\`")
md_lines+=("$command_text")
md_lines+=("\`\`\`")
md_lines+=("")
md_lines+=("<font color=\"comment\">目录 \`${short_cwd:-未知}\`</font>")
md=$(printf '%s\n' "${md_lines[@]}")

# 用 jq -Rs 构造企微 markdown 消息 JSON body(防转义错)
msg_body=$(jq -n --arg content "$md" '{msgtype:"markdown",markdown:{content:$content}}' 2>/dev/null)
if [[ -z "$msg_body" ]]; then
  exit 0
fi

# POST 企微 webhook,超时兜底,失败静默(绝不阻塞 Bash 工具执行)
curl -s -X POST "${WEBHOOK_URL_BASE}?key=${webhook_key}" \
  -H 'Content-Type: application/json' \
  -d "$msg_body" \
  --max-time 5 >/dev/null 2>&1 || true

# 发完即放行:exit 0 不返回任何 JSON 决定,正常权限流程照常走
exit 0
