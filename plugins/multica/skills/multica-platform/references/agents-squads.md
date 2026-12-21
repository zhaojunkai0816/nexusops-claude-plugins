# Agent 与 Squad 契约

## Agent 的两个文本字段

- `description`：目录摘要，只用于列表与展示，不注入运行时 prompt，上限 255 字符。
- `instructions`：运行时行为契约。daemon 在领取任务时读取并交给 provider，职责、边界、输出与升级规则都写这里。

只写丰富 description、留空 instructions，会得到一个没有行为契约的空壳 agent。

## 创建与更新

```bash
multica agent create --name "<name>" --runtime-id <runtime-id> \
  --description "<summary>" --instructions "$(cat ./instructions.md)" \
  --model <model> --max-concurrent-tasks 4 --output json
```

- `--name` 与 `--runtime-id` 必填。
- `instructions` 没有独立文件 flag；用 `"$(cat <file>)"` 从文件读入，避免超长单行与转义错误。
- `--max-concurrent-tasks` 范围 1–50，默认 6；创建时显式传 0 会被拒绝。
- `--permission-mode`：`private` 仅 owner 可调用；`public_to` 用 `--public-to-workspace` 或 `--public-to-member` 配置允许名单。
- `--model`、`--thinking-level`、`--service-tier` 是运行时相关字段，合法值由 provider 与 runtime 目录决定；不确定时留空用运行时默认。
- `agent update` 只改传入字段；空字符串可清空 `--model`、`--thinking-level`、`--service-tier`、`--mcp-config`。

## 密钥与 MCP

`custom_env` 是敏感材料。三个输入通道中优先用后两个：

```bash
multica agent create ... --custom-env-stdin
multica agent create ... --custom-env-file ./env.json     # 0600
multica agent env set <agent-id> --custom-env-stdin
```

- `agent get/list` 不返回明文，只给 `has_custom_env` 与 `custom_env_key_count`。
- 读取明文需要 `agent env get`，只允许 agent 的人类 owner 或 workspace owner/admin；agent 身份一律拒绝。
- 创建后改 `custom_env` 不走 `agent update`，必须用 `agent env set`，会写审计记录。
- `mcp_config` 同样敏感，但可以由 `agent update --mcp-config` 设置；`--mcp-config null` 清空。
- 命令行内联 JSON 会进 shell history 与 `ps`；真实密钥用 stdin 或 0600 文件。
- 工作区 MCP 库不自动给任何 agent；用 `agent mcp add <agent-id> <server-id>` 分配。运行时本地 MCP 始终合并，agent 私有 `mcp_config` 同名优先。

## 技能绑定

创建 agent 不会自动绑定 workspace skill；绑定是独立操作。

```bash
multica agent skills add <agent-id> --skill-ids <skill-id>   # 追加
multica agent skills set <agent-id> --skill-ids <skill-id>   # 整体替换
multica agent skills list <agent-id> --output json
```

- `add` 是增量，保留已有绑定。
- `set` 是替换，未列出的绑定会被删除；`--skill-ids ''` 清空全部。
- 领取任务时先装 workspace 绑定技能，再追加平台内置技能。
- 能力适合放绑定技能，不要整段粘贴进 `instructions`。

## 复制

```bash
multica agent copy <source-agent-id> --name "<copy>"
multica agent copy <source-agent-id> --runtime-id <target-runtime> --model <model>
```

- 复制便携配置：description、instructions、conversation starters、custom args、并发、调用权限与技能绑定。
- 切换 runtime 时，`model` / `thinking_level` / `service_tier` 不复制，必须重新指定。
- 从不复制：`custom_env`、`mcp_config`、`runtime_config`；复制后单独设置。
- `--no-skills` 跳过技能绑定。

## 未绑定与归档

- runtime 被删除后，agent 变成未绑定：`runtime_id` 为空，`runtime_bound: false`，保留全部数据但任何触发都报 `agent_runtime_required`。
- 重新绑定用 `agent update <id> --runtime-id <runtime-id>`。
- 归档 agent 在路由、autopilot、评论/mention 就绪检查中 fail closed，不会入队。

## Squad

Squad 是路由与协调对象，不是 agent，自己不做工作。

- 指派 issue 给 squad → 路由到 `leader_id`。
- mention squad → 路由到 leader。
- squad 的 autopilot → 执行者是 leader。
- squad 成员不会自动扇出。
- `instructions` 是给 leader 的协调说明，不是每个成员的 prompt。

```bash
multica squad create --name "<name>" --leader <agent> --output json
multica squad update <squad-id> --instructions "<leader policy>"
multica squad member add <squad-id> --member-id <id> --type agent|member --role <role>
multica squad activity <issue-id> action|no_action|failed --reason "<why>"
```

- `role` 只是 roster 标签，不产生调度或权限。
- leader briefing 会附上成员名单与成员的已绑定技能，便于按能力委派。
- leader 对父 issue 的状态权限，只在 issue 的 assignee 指向该 squad 时成立；被 `@squad` 临时拉进别人 issue 时没有状态写权限。
- `squad activity` 只由 squad leader 在评估当前触发后调用，且只能记录当前 run 所在 issue。

## 写操作清单

以下会创建对象、启动运行或改持久状态，执行前必须有明确意图：

- `agent create`、`agent copy`、`agent skills add/set`、`agent env set`、`agent mcp add/remove`。
- `squad create/update/delete`、成员增删与角色变更。
- 指派 issue 给 squad、把 squad 指派 issue 移出 backlog、在 squad issue 上评论或 mention squad。
- `agent update` 改 instructions、并发、runtime、权限。
