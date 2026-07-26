# wechat-notify

Claude Code 触发 **Notification** 事件（权限确认、空闲等待输入）时，自动发一条消息到企业微信群 webhook，让你不在终端前也能知道"该回来确认了"。

## 工作原理

两个 hook 协作，覆盖"Claude 需要你"的两种场景：

```
Claude 要问你问题 → AskUserQuestion 工具 → PreToolUse hook（wechat-ask-notify.sh）
                                              → 提取问题标题 + 选项 → 发详细通知

Claude 等你确认/注意 → Notification 事件 → Notification hook（wechat-notify.sh）
                                          → 发"等你确认"通知（带 payload 里的 message/reason）
```

- **AskUserQuestion 拦截**：在工具执行前从 `tool_input.questions` 提取问题 + 选项，发详细通知——你能在企微里看到"Claude 在问什么、有哪些选项"。
- **Notification 通知**：Claude 需要你注意时触发（权限确认、空闲等待），发 payload 里带的通知内容。

## 配置 webhook key

key **不进任何 git 仓库**，放用户全局 `.env`（跨项目复用，天然隔离）：

```bash
printf 'WECHAT_WEBHOOK_KEY=<你的企微机器人key>\n' > ~/.claude/.env
chmod 600 ~/.claude/.env
```

脚本 source `~/.claude/.env` 读 `WECHAT_WEBHOOK_KEY`。

> 企微机器人 key 泄露 = 谁都能往群里发消息，故不入 git。`~/.claude/` 不在任何 git 仓库下。

## 消息内容

企微 **markdown** 类型，配色克制（主体灰 + 加粗，不用刺眼高亮色）：

**AskUserQuestion 通知**（PreToolUse 拦截）：
```
## ❓ Claude 在问你
**1. <header>**（可多选）
> <question>
- **<选项 label>** — <description>
- ...
> **目录：** `<cwd>`
```

**Notification 通知**（Notification hook）：
```
## 🔔 Claude 通知
**内容：** <message>
**原因：** <reason>
> **目录：** `<cwd>`
```

> Notification hook 的完整 payload 字段待实测（脚本 dump 到 `~/.claude/hooks/last-notification-payload.json`），确认有 message 字段后优化消息内容。AskUserQuestion 的 `tool_input.questions` 结构确定，能稳定提取问题+选项。

## 安装

见仓库根 [README.md](../../README.md) 的"安装"段，启用 `wechat-notify@nexusops-plugins`。

## 设计要点

- **两个 hook 协作**：Notification 发笼统"等你确认"，PreToolUse 拦 AskUserQuestion 发具体"问什么 + 选项"。
- **key 与代码分离**：key 在 `~/.claude/.env`（`WECHAT_WEBHOOK_KEY`），插件代码不存 key。
- **失败静默**：key 缺失或 curl 失败都不报错、不阻塞 Claude（hook 失败不应影响 Claude 本身的通知/工具机制）。
- **超时兜底**：curl `--max-time 5`，防网络卡住拖慢 Claude。
- **可移植路径**：hook command 用 `${CLAUDE_PLUGIN_ROOT}`，不写死绝对路径。
- **配色克制**：markdown 主体灰 + 加粗，不用刺眼高亮色。
