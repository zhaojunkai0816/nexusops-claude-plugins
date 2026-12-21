# Autopilot、通道与 VCS

## Autopilot

Autopilot 不是 agent，是一条把工作派给 agent 或 squad leader 的规则。

```bash
multica autopilot list --output json
multica autopilot get <id> --output json
multica autopilot create --title "<title>" --description "<prompt>" \
  --agent <agent> --mode create_issue|run_only --output json
multica autopilot update <id> --status active|paused
multica autopilot runs <id> --output json
multica autopilot trigger-add <id> --kind schedule --cron "0 9 * * *" --timezone Asia/Shanghai
multica autopilot trigger-add <id> --kind webhook --label "ci"
multica autopilot trigger <id>
```

### 执行模式

| 模式 | 行为 | 适用 |
| --- | --- | --- |
| `create_issue` | 每次触发先建 issue，再指派；讨论、状态与 run 都在 issue 上 | 需要团队可见、可评审的自动工作 |
| `run_only` | 直接创建 run，不建 issue；结果只在 run history | 无需协作记录的后台任务 |

- `create_issue` 在 runtime 离线时仍建 issue，run 等 runtime 上线。
- `run_only` 要求触发时 runtime 可用；否则记为 skipped，且不自动重试。
- 标题模板只支持 `{{date}}`，UTC 日期；其他变量会被拒绝。

### 触发与去重

- schedule 用标准 5 字段 cron，timezone 用 IANA 名称，默认 UTC。人类确认的是墙上时间时，必须显式写时区。
- webhook 请求体必须是 JSON object 或 array，最大 256 KiB；带 `Idempotency-Key` 或 `X-GitHub-Delivery` 时按幂等键去重。
- 可配事件过滤与签名密钥；签名缺失或不匹配返回 401。
- 业务级忽略返回 200 `ignored`，避免发送方无限重试。
- `trigger` 返回非零表示未启动；只有状态 `issue_created` 或 `running` 才算派发成功。`skipped` 的 `failure_reason` 会给原因。

### 排障

1. `autopilot get`：状态、模式、assignee、triggers。
2. `autopilot runs`：run 状态与失败原因。
3. 目标是 squad 时看 leader；目标是 agent 时看 runtime 是否在线。
4. webhook 看 delivery 状态：`queued` 表示 worker 尚未完成派发，`failed` 带错误。
5. `list` 的 `LAST_STATUS=failed` 即使 `STATUS=active` 也要当失败处理。

### 权限与副作用

- 读操作所有成员可用；`get` 默认隐藏 webhook token。
- 编辑、删除、触发、管理 trigger 需要创建者、owner/admin 或显式 collaborator。
- 通过 agent 创建或触发的 autopilot，归属发起请求的人类，不归属机器 owner。
- `get` 的 `--show-secrets` 只在用户明确要求取回 webhook 凭据时使用；不要把 token 写进评论、日志或文档。

## IM 通道

支持 Feishu/Lark、Slack、DingTalk、WeCom、Telegram。每个 Bot 只绑定一个 agent。

- 群里只放行显式 @Bot 的消息；单聊不需要 @。
- 第一次给 Bot 发消息会收到账号绑定链接，15 分钟内单次有效。
- 会话边界：飞书按 chat；Slack DM 按 channel、频道内按 thread；钉钉与企微按会话；Telegram 按 chat，论坛 topic 独立。
- 同一上下文内连发消息有 3 秒防抖，合并为一次 run；`/clear` 是硬批边界。
- `/issue` 用消息创建 issue 并指派给 Bot 绑定的 agent，命令本身不进入 Chat。
- `/new` 创建新 Chat；`/clear` 留在当前 Chat 但给 agent 全新可见上下文。
- Slack 原生 slash command 识别不到频道 thread，频道内用 `@Multica /new` 或 `@Multica /clear`。

## VCS 集成

GitHub 走 App 安装；Forgejo / Gitea / GitLab 走自托管连接与 webhook。两类集成都只读仓库事件，不 push、不评论、不写 status check。

- PR 关联规则与平台一致：标题或分支含 issue key，或正文关闭关键词后紧跟 key。
- 关联状态以 `issue pull-requests --output json` 为准。
- 所有关联 PR 合并后，按 workspace 设置把 issue 移到目标状态，默认 `done`。
- 只交付部分内容、或合并后仍需发布/验证的 issue，提前设 `--pr-auto-complete off`。
- 一个 PR 可关联多个 issue；同一标识命中多个 workspace 时平台不会自动关联任何一方，需要人工在正确 workspace 链接。
- agent 开 PR 不需要平台配置 VCS：在 runtime 主机用本机 Git 凭证 push 并开 PR；仓库检出接受任意 Git URL。

## Quick Action

Quick Action 保存「找谁 + 说什么」，运行路径是发一条普通评论，再走评论触发链路。

- 权限、归因、squad 路由、run 合并都继承评论规则。
- 运行 Quick Action 不改 issue assignee 与状态。
- prompt 原样发送，不支持变量；prompt 里的 `mention://agent|squad|member|all` 会被拒绝，只允许 `mention://issue/...`。
- 需要额外触发或通知时，不要用 Quick Action 绕，直接写评论。
