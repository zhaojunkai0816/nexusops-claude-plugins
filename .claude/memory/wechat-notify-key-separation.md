---
name: wechat-notify-key-separation
description: 插件涉及凭据（webhook key/token）时，key 与代码分离——key 放 ~/.claude/.env（WECHAT_WEBHOOK_KEY），脚本 source .env 读，插件代码不存 key
metadata:
  type: project
---

做涉及凭据的插件（如 wechat-notify 的企微 webhook key）时，**key 与代码分离**：

- **key 放用户全局 .env**：`~/.claude/.env`（`WECHAT_WEBHOOK_KEY=xxx`，`chmod 600`）。`~/.claude/` 不在任何 git 仓库，key 天然不进 git，且跨项目复用。
- **脚本 source .env 读 key**：`[ -f "$HOME/.claude/.env" ] && set -a && . "$HOME/.claude/.env" && set +a`，再取 `${WECHAT_WEBHOOK_KEY:-}`，空则静默退出。`set -a` 让 .env 里的变量导出到环境。
- **插件代码不存 key**：脚本只读 key，不写死、不回显；README 用占位符 `<你的 key>` 不写真实值。
- **文档/待续清单也不写真实 key**：本次踩过——todo 文件里写了真实 key，被 Claude Code 自动分类器拦截（"Credential Leakage"），修了才让提交。

**Why:** 企微机器人 key 泄露 = 谁都能往群里发消息。key 进 git（哪怕 .gitignore 也易漏）风险高；放 `~/.claude/.env` 全局目录既隔离又跨项目可用，且 .env 是标准格式（nexusops 各服务都用 .env 存凭据）。比之前的"双路 fallback（env + 纯文本文件）"更简单——一个 source 搞定。2026-07-26 做 wechat-notify 时，初版 todo 文件误写真实 key，自动分类器拦了，证明这个风险真实存在。

**How to apply:**
- 凡插件涉及凭据（webhook key、API token、密码），一律放 `~/.claude/.env`（全局、不进 git），禁放插件 git 仓库。
- 脚本用 `set -a; . "$HOME/.claude/.env"; set +a` source 后取 env 变量，空则静默退出。
- README / 文档 / 待续清单写配置说明时用占位符，**绝不**写真实 key 值。
- 提交前 `grep -rn "<真实 key 前缀>" . --exclude-dir=.git` 扫一遍确认无残留。

关联 [[plugin-marketplace-git-source-install]]（同 wechat-notify 插件）、[[config-yaml-python-parsing]]。
