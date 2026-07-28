# wechat-notify

Claude Code **需要你确认**（权限批准）或**问你问题**时，自动发一条消息到企业微信群 webhook，让你不在终端前也能知道"该回来确认/回答了"。

> 只在两种场景发，不刷屏：
> - **权限确认**（如 "Claude is requesting permission to use Bash"）→ Notification 的 `permission_prompt`
> - **问你问题**（AskUserQuestion 工具）→ PreToolUse 拦截，发问题 + 选项
>
> 其它通知（空闲等待输入、MCP elicitation、后台 agent 等）一律不发。

## 工作原理

两个 hook 协作，精确覆盖"Claude 需要你"的两个时机：

```
Claude 问你问题 → AskUserQuestion 工具 → PreToolUse（wechat-ask-notify.sh）
                                      → 提取问题标题 + 选项 → 发详细通知

Claude 等你批准 → Notification(permission_prompt) → Notification hook（wechat-notify.sh）
                                      → 发"需要你确认"通知（带 payload 的 message）
```

- **AskUserQuestion 拦截**：工具执行前从 `tool_input.questions` 提取问题 + 选项，发详细通知——你能在企微里看到"Claude 在问什么、有哪些选项"。
- **权限确认通知**：Claude 需要你批准某次工具使用时触发 Notification 的 `permission_prompt`，发 payload 里带的通知正文（`message`，如 "Claude needs your permission"）。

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

**权限确认通知**（Notification → permission_prompt）：
```
## 🔔 Claude 需要你确认
<message，如 "Claude needs your permission">
<font color="comment">目录 `<cwd>`</font>
```

**AskUserQuestion 通知**（PreToolUse 拦截）：
```
## ❓ Claude 在问你
### 1. <header>（可多选）
> <question>
- **<选项 label>** — <description>
- ...
<font color="comment">目录 `<cwd>`</font>
```

> Notification 的 `notification_type` 由 hooks.json 的 matcher 限定为 `permission_prompt`，脚本只在权限确认时跑。`message` 为 Claude Code 给的通知正文。AskUserQuestion 的 `tool_input.questions` 结构确定，能稳定提取问题 + 选项。

## 安装

见仓库根 [README.md](../../README.md) 的"安装"段，启用 `wechat-notify@nexusops-plugins`。

## 设计要点

- **只发两种，不刷屏**：Notification matcher 限定 `permission_prompt`（权限确认），外加 PreToolUse 拦 AskUserQuestion。不挂 Bash、不抓 `idle_prompt`，避免每条命令 / 每次回复结束都刷一条。
- **key 与代码分离**：key 在 `~/.claude/.env`（`WECHAT_WEBHOOK_KEY`），插件代码不存 key。
- **失败静默**：key 缺失或 curl 失败都不报错、不阻塞 Claude（hook 失败不应影响 Claude 本身的通知 / 工具机制）。
- **超时兜底**：curl `--max-time 5`，防网络卡住拖慢 Claude。
- **可移植路径**：hook command 用 `${CLAUDE_PLUGIN_ROOT}`，不写死绝对路径。
- **配色克制**：markdown 主体灰 + 加粗，不用刺眼高亮色。
