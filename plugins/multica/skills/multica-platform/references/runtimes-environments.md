# Runtime、Daemon 与本地环境

## 执行链

1. 用户动作创建或更新排队任务。
2. 任务指向 agent 与 runtime。
3. 服务端经 daemon WebSocket 唤醒 runtime；daemon 也轮询。
4. daemon 领取任务。
5. 服务端下发任务上下文、仓库、项目资源、会话与 workdir 提示、任务令牌。
6. daemon 准备工作目录并启动 provider CLI。
7. `multica repo checkout` 与本地 daemon 通信，不直连 GitHub。

## Daemon 与 runtime

```bash
multica daemon status --output json
multica daemon start
multica daemon stop
multica daemon logs --follow --lines 200
multica daemon disk-usage --top 20
multica runtime list --output json
multica runtime usage <runtime-id> --output json
multica runtime activity <runtime-id> --output json
multica runtime update <runtime-id> --target-version <version>
```

- daemon 默认后台运行；`daemon start` 不注册开机自启，只有 `daemon autostart enable` 会。
- 关键默认值：轮询 30 秒、heartbeat 15 秒、最大并发 20、workspace 根 `~/multica_workspaces`、空闲 watchdog 2 小时。
- daemon 自动探测 PATH 上的多种 agent CLI，每个注册为 runtime。
- `runtime delete` 有活跃 agent 时拒绝；`--cascade` 会解绑 agent 并取消其排队/运行任务，agent 本身保留但无法运行，直到重新绑定。
- `runtime update` 与 `runtime delete` 是写操作；不要为了测试重启 daemon 或升级 runtime。

## 任务执行与状态

任务状态包括排队、派发、运行、等本地目录、完成、失败、取消。

- `waiting_local_directory` 出现在 `in_place` 模式：同一目录一次只跑一个任务。
- run 超时、重试、取消由平台策略控制；失败且无重试时，内置 `in_progress` 会回退 `todo`。
- 自定义状态不会自动回退；需要恢复机制时由 reconciler 或人工处理。
- `issue cancel-task` 停止运行中的 run；改状态不会停止已在跑的任务。
- `issue runs --active` 只返回排队、派发、运行、等目录的任务。

## run 内 CLI 边界

- daemon 注入任务级 `mat_` 令牌与私有配置根。
- API 命令使用任务身份，不回落本机人类 profile。
- `login`、`logout`、`setup`、`workspace switch`、`daemon start/stop/restart`、`daemon logs`、`daemon probe-runtimes` 不可用。
- `daemon status` 与 `daemon disk-usage` 只报告承载当前任务的 runtime。
- `repo checkout` 需要 `MULTICA_DAEMON_PORT` 与任务令牌，且只能从当前任务 workdir 或其子目录调用。
- 平台 instructions 统一写 `"$MULTICA_CLI_PATH"`，不写机器路径。

## repo checkout

```bash
multica repo checkout <url>
multica repo checkout <url> --ref <branch-or-sha>
multica repo checkout <url> --fresh
```

- 在任务工作目录创建专用分支；多数 runtime 用 linked worktree。
- 重复 checkout 不会静默丢弃工作：
  - 有未提交改动、未跟踪文件或未推送提交时原样保留，只抓取远端。
  - 已在当前任务分支上视为完成，只抓取远端。
  - 干净且没有未推送内容时，才从最新默认分支或 `--ref` 建新分支。
- `--fresh` 会丢弃现有 checkout 的未提交改动与未跟踪文件；不会删除含未推送提交的分支。使用前先 push 需要保留的提交。
- 项目 `github_repo` 资源带 `ref` 时，默认按该 ref 检出；显式 `--ref` 覆盖。

## 排查 agent 没跑

按顺序检查：

1. 是否本应创建任务：看 issue、评论、autopilot 上下文。
2. assignee 是 agent 还是 squad：squad 路由到 leader。
3. agent 是否归档，或绑定的 runtime 当前 actor 不可用。
4. runtime 是否在线：`runtime list`，看 `last_seen_at`。
5. 任务是否被领取，还是卡在排队、运行、等本地目录。
6. 是否卡在 repo checkout：先确认任务或项目上下文里有没有仓库。
7. 是否被 project workflow 限制：状态不在 workflow、步骤已被别人移动，会直接拒绝写入。

## 本地环境

环境是 issue 侧栏里的开发服务，来源有两种：

- 声明式：仓库 `.multica/environments.toml`，用 `multica env start <name>` 启动。
- 检测式：监听 TCP 端口且工作目录在 run 目录内的进程，两次扫描间隔约 30 秒。

```bash
multica env start <name>
multica env start <name> --wait=false
multica env list --output json
multica env stop <name>
```

- `env` 命令需要 run 的 `MULTICA_DAEMON_PORT` 与 `MULTICA_TOKEN`，只能在本机 run 内使用。
- 只支持 macOS 与 Linux；`localhost` URL 只在运行机器上可打开。
- 同一 issue、机器、名称与 checkout 都一致时才复用；不同 checkout 会起第二个实例。
- 每个环境随其进程组停止；必须一起跑的服务放同一个环境。

### `.multica/environments.toml`

```toml
[environments.web]
label = "Web app"
start = "npm ci && npx vite --port $MULTICA_PORT --strictPort"
# url = "http://localhost:$MULTICA_PORT"
# ready = "http://localhost:$MULTICA_PORT/health"
# stop = "docker compose down"
ttl = "24h"
```

- 文件放仓库根并提交到 run 检出的分支。
- `start` 用 `/bin/sh -c` 执行，进程组持续到所有进程结束。
- `url` 与 `ready` 支持 `$MULTICA_PORT` 替换；只有这一个变量会被替换。
- 不要硬编码端口：用 `$MULTICA_PORT`，额外端口用 `$((MULTICA_PORT + 1))`。
- run 的 checkout 不带依赖，`start` 里自己安装；10 分钟就绪窗口包含安装时间。
- 环境只在需要给成员打开时启动；不要为了自己可测的东西长期占用端口。

## 磁盘与收口

- `daemon disk-usage` 看 run 目录与 artifact 占用。
- daemon 的 GC 只回收 artifact 与整 run 目录，不删除仓库里的临时分支。
- linked worktree 仍注册在 `git worktree list` 时不会被当作普通 run 目录回收。
- 收口时先确认交付提交已进入集成分支或归档 tag，再删除临时分支与 worktree；当前 run 自己的 worktree 不能自删。
- 删除 ref 前把 tip 归档为 tag；清理结果写进验证报告与收尾评论。
