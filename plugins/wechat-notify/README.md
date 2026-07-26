# wechat-notify

Claude Code 触发 **Notification** 事件（权限确认、空闲等待输入）时，自动发一条消息到企业微信群 webhook，让你不在终端前也能知道"该回来确认了"。

## 工作原理

```
Claude 需要确认 → Notification hook → wechat-notify.sh → curl 企微 webhook → 企微群收到消息
```

## 配置 webhook key

key **不进任何 git 仓库**，放用户全局目录（跨项目复用，天然隔离）：

```bash
mkdir -p ~/.claude/hooks
printf '你的企微机器人key\n' > ~/.claude/hooks/wechat-webhook-key.txt
chmod 600 ~/.claude/hooks/wechat-webhook-key.txt
```

也可设环境变量 `WECHAT_WEBHOOK_KEY`（脚本先读 env，再 fallback 读该文件）。

> 企微机器人 key 泄露 = 谁都能往群里发消息，故不入 git。

## 消息内容

初版发送：

```
Claude 需要你确认
事件: Notification
目录: <cwd 短路径>
```

> Notification hook 的完整 payload 字段待实测确认（脚本会 dump 一次到 `~/.claude/hooks/last-notification-payload.json` 供诊断），确认有 message 字段后优化消息内容。

## 安装

见仓库根 [README.md](../../README.md) 的"安装"段，启用 `wechat-notify@nexusops-plugins`。

## 设计要点

- **只挂 Notification**：Claude 需要用户注意/确认时触发，正是"需要确认时通知"的语义。
- **key 与代码分离**：key 在 `~/.claude/hooks/`，插件代码不存 key。
- **失败静默**：key 缺失或 curl 失败都不报错、不阻塞 Claude（hook 失败不应影响 Claude 本身的通知机制）。
- **超时兜底**：curl `--max-time 5`，防网络卡住拖慢 Claude。
- **可移植路径**：hook command 用 `${CLAUDE_PLUGIN_ROOT}`，不写死绝对路径。
