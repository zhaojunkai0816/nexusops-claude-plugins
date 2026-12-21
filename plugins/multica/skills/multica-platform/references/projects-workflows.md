# Project 与 Workflow 契约

## Project

Project 是持久上下文容器，资源会注入后续任务。

```bash
multica project list --output json
multica project get <project-id> --output json
multica project resource list <project-id> --output json
multica project create --title "<title>" --repo <github-url> --output json
multica project create --title "<title>" --start-date <YYYY-MM-DD> --due-date <YYYY-MM-DD>
multica project update <project-id> --title "<title>"
multica project status <project-id> in_progress
```

- project 的 `description` 是持久上下文：绑定到项目的 issue 会把 description 注入 `## Project Context`，并写入任务目录的 `.multica/project/resources.json`。
- 项目级、每个任务都应遵守的规则写 description，不要靠评论临时补充。
- `--start-date` / `--due-date` 是日历日 `YYYY-MM-DD`；更新时传空串清除，省略则保持不变。
- 项目没有 `MUL-123` 式标识；评论里引用项目用 `[名称](mention://project/<uuid>)`，这是纯链接，不触发任何 run。

## Project resource

常用资源：

- `github_repo`：持久 GitHub 仓库上下文，可带 `ref` 固定检出的分支或提交。
- `local_directory`：daemon 本机路径，绑定 `daemon_id`，可带 `execution_mode`。

```bash
multica project resource add <project-id> --type github_repo --url <url> --ref <branch-or-sha>
multica project resource add <project-id> --type local_directory \
  --local-path <abs-path> --daemon-id <daemon-id> --execution-mode worktree
multica project resource update <project-id> <resource-id> --execution-mode in_place
multica project resource remove <project-id> <resource-id>
```

- 资源是持久上下文，会影响未来任务；`repo checkout` 只是任务级检出状态。
- 用户没有明确要求某个本机路径时，不要擅自修改 `local_directory`。
- 资源更新后，用 `resource list` 验证是唯一确认路径。

## 执行模式

`in_place` 是默认：在用户目录里跑，一次只跑一个任务，第二个任务进入 `waiting_local_directory`。

`worktree`：每个任务用自己的 git worktree，可并发；交付落在用户仓库的分支上，不改工作副本。

- 同一对话的所有任务共用一个分支：issue 用 `agent/<agent>/<issue>`，chat 用 `agent/<agent>/chat-<session>`；每一轮从上一轮的工作继续，而不是从 `HEAD`。
- 续接由 `refs/multica/local-state/<branch>` 的所有权记录决定，不看分支名。同名但用户自建或已 force-move 的分支不会被接管。
- 每轮只重放用户自上次快照后的改动；冲突时 worktree 以合并中状态交给 agent，解决前不交付。
- `worktree` 要求路径是至少有一个提交的 git 仓库；daemon 必须广告 `local-worktree-v1` 能力，保存时与领取时各检查一次。
- 保存 `worktree` 时 daemon 不支持会返回 HTTP 422 `daemon_version_unsupported`；升级本机 Multica 后重试。

## 项目 Workflow

项目可以绑定 workflow：有序状态列，每列可把 issue 交接给 handler。

- handler 可以是固定 agent、squad、成员、项目 lead 或 creator。
- issue 的项目使用 workflow 时，每轮 prompt 带 `[Project workflow]` 块；该块的状态与命令就是本 issue 的完整状态契约，内置的 `in_progress` / `in_review` 规则不再适用。
- **步骤的 instructions 就是本步骤的工作范围。** 有交接的步骤带着 owner 写的指令；没有指令的步骤只要求处理 issue 本身。
- 不要从列名推断阶段：`todo` 不代表调研，`in_progress` 不代表开发，除非 instructions 明确写。
- workflow 只接受自己的状态 key；写入其他状态报 `status_not_in_workflow`，错误会列出允许的 key。Default workflow 接受全部状态。
- **改状态就是交接。** 进入带 handler 的列会改派给 handler，并启动 handler 的 run；成员 handler 只改派、不运行。
- run 结束时不会自动推进状态；做完一步要自己用块里的命令移到下一个状态。
- 列可以配置「需要返工」状态，把 issue 送回。
- 进入自己负责的步骤会启动自己的 run，即使移动是当前 run 做的；平台会跳过自己的事件唤醒，不要额外加 wakeup。
- 没有 handler 的步骤不启动任何 run；把 issue 移进去后如果工作仍归你，就在当前 run 继续做。
- 一个 run 只做一个步骤；run 绑定排队时的状态。别人中途移动 issue 后，你的状态写入会被 `workflow_step_moved` 拒绝，不要重试。
- assignee 拥有步骤；被 mention 进来的其他 agent 看得到状态，但不应改，除非被明确要求。
- workflow 没有 blocked 列时，先评论说明阻塞，再按步骤的返工状态处理，或保持原状态。

## 读取与修改 workflow

只在任务本身关于 workflow 时使用；在 workflow 里做 issue 不需要这些命令。

```bash
multica workflow list
multica workflow get <workflow>                 # id、前缀、名称或 default
multica project workflow get <project-id>       # 无 workflow 时 uses_default: true
```

单步修改：

```bash
multica workflow handoff set <workflow> <status-key> \
  --handler <none|project_lead|creator|member/agent/squad> \
  --instructions-file ./step.md --next <status> --back <status>
```

- 只改传入的 flag，其余保持不变。
- 修改影响所有共享该 workflow 的项目；只想改一个项目时加 `--copy-for-project <project-id>`。

整份替换：

```bash
multica workflow create --name "<name>" --steps-file ./steps.json
multica workflow update <workflow> --steps-file ./steps.json
```

- `--steps-file` 是步骤数组，按看板顺序；可写 `status_key` 或 `new_status` 创建新状态。
- `todo`、`done`、`cancelled` 缺失时自动补上。
- 步骤上限 50；步骤指令上限 8000 字符。

切换项目 workflow：

```bash
multica project workflow set <project-id> <workflow|default> --dry-run
multica project workflow set <project-id> <workflow> --map old=new
```

- 目标 workflow 缺少 issue 当前状态时，必须提供映射；否则报 `workflow_status_mapping_required`。
- 切换不改派 issue，也不启动 run。
- Default 与仍被项目使用的 workflow 不能删除。
- 编辑或删除 workflow 需要 owner 或 workspace admin；切换项目需要 admin 或项目 lead。403 就是答案，不要绕过。

## 状态目录

```bash
multica issue-status list
multica issue-status create --name "QA" --category started --color "#3b82f6" --icon three_quarters
multica issue-status update <key-or-name> --icon check
```

- 内置 7 个状态不可改名、改色、归档或删除。
- 自定义 key 由名称派生，可用 `--key` 固定；创建后不可改。
- 分类：`backlog`、`unstarted`、`started`、`done`、`closed`。
- 归档自定义状态前必须移走所有引用 issue，包括已完成与已取消；占用时返回 409 `issue_status_in_use`。
- 归档不会自动移动 issue。
