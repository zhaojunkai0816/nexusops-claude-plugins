---
name: multica-platform
description: "本 skill 用于在 Multica 平台执行操作：查询与创建 issue、评论与附件、子事项与阶段、状态迁移与 workflow、属性与标签、PR 关联、agent 与 squad、autopilot 与 wakeup、project 与 runtime、本地环境、workspace 技能导入。当用户要在 Multica 建/查/改 issue、给 issue 评论、把任务派给 agent、调整 workflow、排查 run 为什么没跑或没触发、导入技能，或当前会话运行在 Multica run 内需要平台命令契约时使用。不用于设计 Multica 接入方案（用 multica:multica-integration）。"
user-invocable: false
allowed-tools: Bash(multica *), Bash(git *)
---

# 操作 Multica

本 skill 管平台契约：命令做什么、服务端校验什么、哪些写操作不可撤销。

每轮 run 的工作流（当前在哪个 issue、何时评论、写到哪个状态）由 Multica 运行时 brief 负责。两者冲突时，以 brief 里的 `[Project workflow]` 块为准。

## 路由

按任务域打开一份 reference，通常只开一份；跨域再加。

| 打开 | 当任务涉及 |
| --- | --- |
| `references/cli-and-identity.md` | 安装、登录、profile、workspace 解析、输出与错误、run 内 CLI 边界 |
| `references/issues.md` | issue 创建/查询/状态/属性/PR 关联/子事项/阶段/运行记录/重复标记 |
| `references/comments.md` | 评论读取、写入、附件、mention、steering、图表 |
| `references/wakeups.md` | 事件唤醒、条件唤醒、定时唤醒、check-in |
| `references/agents-squads.md` | agent 字段、密钥、MCP、技能绑定、复制；squad 路由 |
| `references/projects-workflows.md` | project 与 project resource、执行模式、workflow 步骤与 handoff |
| `references/automation.md` | autopilot、IM 通道、Git 托管集成 |
| `references/runtimes-environments.md` | daemon、runtime、repo checkout、本地环境、排障 |
| `references/skills.md` | workspace skill 导入/刷新/冲突/绑定、运行时注入 |

不要因为不确定就全读。每份 reference 自带完整契约，按域选择即可。

## 核心不变量

- **先读后写。** 先跑对应域的 `list` / `get`，确认现状再变更；命令形状不清楚先 `multica <command> --help`，不要猜 flag。
- **名字不是 id。** mention、assign、所有 `--*-id` 都收真实 UUID，来自对应 `list --output json`。显示名填进 id 位置不会报错，只会静默失败或写错对象。
- **stdout 与 stderr 分开。** `--output json` 写 stdout，警告与确认写 stderr。解析输出时不要 `2>&1`，否则成功的写会被误判为失败，诱发重复重试。
- **写操作是真的。** 创建、更新、删除、改派、评论、mention、触发、改状态都会改持久状态或启动真实 run。不要为了看效果执行写命令；用户没有明确要求时，先提议再执行。
- **状态键不是状态类别。** 自定义状态只有生命周期语义，不继承 `backlog` 停车、`in_review` 完成、`blocked` 失败等内置行为。需要内置行为时直接用内置 key。
- **评论读取要有界。** 先扫根评论（`--roots-only --summary --compact`），再按需展开（`--thread <id> --tail 30`）。不要整段拉取忙 issue 的全部评论。
- **凭据只进安全通道。** 不打印 token；`custom_env` 与 MCP 密钥用 `--*-stdin` 或 0600 文件。平台 instructions 里的 CLI 调用统一写 `"$MULTICA_CLI_PATH"`。
- **一个 issue 一个 PR 是默认。** 只有能独立合并、独立验证、文件集不冲突时才拆子事项；不要按前后端分层拆。

## 命令地图

只读命令（安全）：

```bash
multica issue list|get|children|runs|pull-requests|timeline|usage
multica issue comment list
multica project list|get|resource list
multica workflow list|get
multica agent list|get|skills list
multica runtime list|usage|activity
multica squad list|get|member list
multica autopilot list|get|runs
multica skill list|get|files list
```

写命令（先确认）：

```bash
multica issue create|update|status|assign|delete|reorder
multica issue comment add|update|delete|resolve
multica project create|update|status|resource add|resource update
multica workflow create|update|handoff set
multica agent create|update|copy|skills add|skills set|env set
multica autopilot create|update|trigger|trigger-add|trigger-delete
multica skill import|refresh|update|delete
```

## 状态与触发速查

| 动作 | 结果 |
| --- | --- |
| `issue status <id> backlog` | 保留 assignee，但暂停触发 |
| `issue status <id> todo` | 从 backlog 移出，启动 assignee 的 run |
| `issue status <id> in_review` | 显式状态写入；是否完成由项目 workflow 或人工决定 |
| `issue assign <id> --to <agent>` | 改派并启动；加 `--no-start` 只改归属 |
| 评论 `@agent` / `@squad` | 启动 run；`@member` / `@issue` 只渲染链接 |
| 进入带 handler 的 workflow 步骤 | 改派给 handler；handler 是 agent 时启动 run |
| 子事项到终态 | 父 assignee 在阶段屏障关闭时被唤醒 |

自定义状态不会自动回退。需要失败恢复时，由 reconciler 或人工显式处理。

## 输出纪律

- 给用户的结论先写发生了什么，再写下一步；命令与字段放后面。
- 评论只写结论、证据指针与下一步，建议 ≤20 行 / 1500 字；长内容落仓库文档或附件。
- 报告、日志与证据的落点遵循项目约定；不要把原始日志、数据库导出、凭据塞进评论或附件。

## 异常分类与转交

1. 预期行为：平台就是这么设计的，解释契约。
2. 配置问题：workflow、project resource、agent 绑定、runtime 状态。
3. 产品限制：权限、上限、provider 能力。
4. 真实缺陷：可复现、与文档契约矛盾。
5. 设计问题：门、状态模型、issue 层级、续跑策略 → `multica:multica-integration`。

不要为了消除抱怨而静默改路由、brief 或触发方式。这些是产品契约，改动前先确认。

## 相关 skill

- 接入设计、状态建模、编排器分工、上下文水位与续跑：`multica:multica-integration`
- 平台能力全貌与源码依据：Multica 官方文档与仓库