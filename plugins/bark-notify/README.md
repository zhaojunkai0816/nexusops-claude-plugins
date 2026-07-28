# bark-notify

Claude Code **需要你确认**（权限批准）或**问你问题**时，自动推一条 Bark 通知到你 iPhone，让你不在电脑前也能收到"该回来确认/回答了"。

> 只在两种场景推，不刷屏：
> - **权限确认**（如 "Claude is requesting permission to use Bash"）→ Notification 的 `permission_prompt`
> - **问你问题**（AskUserQuestion 工具）→ PreToolUse 拦截，推问题 + 选项
>
> 其它通知（空闲等待输入、MCP elicitation、后台 agent 等）一律不发。

## 工作原理

两个 hook 协作，精确覆盖"Claude 需要你"的两个时机：

```
Claude 问你问题 → AskUserQuestion 工具 → PreToolUse（bark-ask-notify.sh）
                                      → 提取问题标题 + 选项 → 推 Bark

Claude 等你批准 → Notification(permission_prompt) → Notification hook（bark-notify.sh）
                                      → 推"需要你确认"（带 payload 的 message）
```

通知走 Bark（iOS），经 Apple APNs 推送——比 IM webhook 更容易穿过企业网隔离；`api.day.app` 不通时还能自建 bark-server。

## 配置

### 1. 手机端：拿 Bark key

1. App Store 装 **Bark**（开发者 Fin，免费）。
2. 打开 app，首页示例 URL 中间那串就是你的 **设备 key**：
   ```
   https://api.day.app/AbCdEfGh1234567890/...
                     └──── 你的 key ────┘
   ```
3. 测试（电脑终端，换成你的 key，手机应立刻收到）：
   ```bash
   curl -X POST "https://api.day.app/你的key" \
     -H 'Content-Type: application/json' \
     -d '{"title":"测试","body":"Bark 能收到吗","group":"Claude","level":"timeSensitive"}'
   ```

### 2. 写配置（不进 git）

key 放用户全局 `.env`（跨项目复用，天然隔离）：

```bash
printf 'BARK_KEY=<你的Bark设备key>\n' >> ~/.claude/.env
# 仅自建服务器时填（默认官方 https://api.day.app）：
# printf 'BARK_SERVER=https://your-bark-server\n' >> ~/.claude/.env
chmod 600 ~/.claude/.env
```

脚本 source `~/.claude/.env` 读 `BARK_KEY`（+ 可选 `BARK_SERVER`）。

> Bark key 泄露 = 别人能给你手机发推送，故不入 git。`~/.claude/` 不在任何 git 仓库下。

## 消息内容

纯文本 title + body（Bark 走 APNs，不支持 markdown 富文本）：

- **权限确认**：标题「🔔 Claude 需要你确认」+ 正文（payload 的 `message`）+ 目录
- **问你问题**：标题「❓ Claude 在问你」+ 正文（问题标题 + 选项列表）+ 目录

固定带 `group=Claude`（通知聚合）+ `level=timeSensitive`（穿透 iOS 专注模式，重要通知不被屏蔽）。

## 安装

见仓库根 [README.md](../../README.md) 的"安装"段，启用 `bark-notify@nexusops-plugins`。

## 设计要点

- **只推两种，不刷屏**：Notification matcher 限定 `permission_prompt`，外加 PreToolUse 拦 AskUserQuestion。
- **key 与代码分离**：key 在 `~/.claude/.env`（`BARK_KEY`），插件代码不存 key。
- **失败静默**：key 缺失或 curl 失败都不报错、不阻塞 Claude。
- **超时兜底**：curl `--max-time 5`。
- **可移植路径**：hook command 用 `${CLAUDE_PLUGIN_ROOT}`。
- **自建友好**：`BARK_SERVER` 可指向自建 bark-server，彻底绕开公网隔离。
