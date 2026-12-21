# CLI、身份与输出契约

## 安装与连接

| 平台 | 方式 |
| --- | --- |
| macOS / Linux | `brew install multica-ai/tap/multica` |
| 安装脚本 | `curl -fsSL https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.sh \| bash` |
| Windows | `irm https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.ps1 \| iex` |
| 源码 | `make build` 后把 `server/bin/multica` 放进 `PATH` |

- `multica version` 输出 CLI 版本、commit、构建时间与 OS/arch；`--output json` 取结构化结果。
- 首页连接用 `multica setup`；自托管用 `multica setup self-host`，可带 `--server-url`、`--app-url`、`--port`、`--frontend-port`。
- 只重新登录用 `multica login`。无浏览器时先建 PAT，再 `multica login --token`；空值会交互输入，避免进 shell history。
- 自托管更换下载镜像用 `MULTICA_RELEASE_API_BASE_URL` 与 `MULTICA_RELEASE_DOWNLOAD_BASE_URL`；daemon 自更新还需 `MULTICA_DAEMON_AUTO_UPDATE=true`。

## 认证与凭据

- 浏览器登录后服务端发 JWT 到 HttpOnly cookie；写请求需要 CSRF，脚本不能用 cookie，改用 PAT。
- PAT 以 `mul_` 开头，代表账号，可访问你有权限的全部 workspace 与 API。创建入口在 Settings → API Token，默认 90 天。
- PAT 完整值只显示一次，服务端只留哈希、前缀、名称与时间，无法找回。
- `multica login` 会创建 90 天 PAT 写进当前 profile；剩余不足 7 天时自动续期。`auth logout` 只删本地 token，不吊销服务端记录。
- 其他令牌（`mat_` / `mcn_` / `mdt_` / `mpi_` / `mpc_`）由平台在任务或插件流程中注入，不要手工设置。
- 任何输出、评论、文档与提交都不得包含 token；需要的运行时值优先从环境变量读取。

## profile 与配置

| 项 | 默认 profile | 命名 profile |
| --- | --- | --- |
| 配置 | `~/.multica/config.json` | `~/.multica/profiles/<name>/config.json` |
| daemon 日志 | `~/.multica/daemon.log` | `~/.multica/profiles/<name>/daemon.log` |
| daemon PID / 端口 | `~/.multica/daemon.pid`、`daemon.port` | 同目录同名文件 |
| workspace 根 | `~/multica_workspaces` | 该 profile 自己的根 |

- `--profile <name>` 隔离 server、token、默认 workspace 与 daemon 状态；同一机器可并行多个 daemon。
- 配置命令只有 `config show` 与 `config set <key> <value>`，没有 `config get`。
- 优先级：命令行 flag > 环境变量 > `config.json` > 内置默认；设空串清除值。
- 常用键：`server_url`、`app_url`、`workspace_id`、`disable_auto_reload`、`workspaces_root`。
- `config set workspace_id` 不校验访问权；日常切换用 `workspace switch`。
- 常用环境变量：`MULTICA_SERVER_URL`、`MULTICA_WORKSPACE_ID`、`MULTICA_TOKEN`、`MULTICA_DEBUG`、`MULTICA_HTTP_TIMEOUT`。

## workspace 解析

单条命令的解析顺序：

1. `--workspace-id`。
2. `MULTICA_WORKSPACE_ID`。
3. profile 的默认 workspace。

- `workspace list --output json` 看可访问 workspace；默认项标 `*`。
- `workspace switch <id|slug|prefix>` 校验访问权后写本机默认。
- 脚本与 headless 场景显式传 `--workspace-id` 或环境变量，不要依赖本机状态。
- 任务令牌绑定的 workspace 是权威值；客户端改标识不会扩大作用域。

## 输出与错误

- `--output json` 写 stdout；警告、确认、进程信息写 stderr。
- 不要把 stderr 合并进 stdout 解析。典型错误：写操作成功但 JSON 被警告污染，调用方以为失败并重试。
- 有些命令会在 stderr 给出关键提示，例如 `issue runs --siblings` 被截断时的告警；只读 stdout 会漏掉。
- 退出码非零表示失败；先读 stderr 的原因，不要立刻重复执行同一个写命令。
- 分页命令（`issue list`）按实际返回数量推进 `--offset`；服务端无法计数时返回错误，不要当作空列表或完整列表。

## run 内的 CLI 边界

daemon 会注入任务级 `mat_` 令牌与私有配置根。在受管任务内：

- `issue list/get/runs` 等 API 命令使用任务身份，不回落到本机人类 profile。
- `config show/set` 只操作任务私有状态；缺失配置根时 fail closed。
- `auth status` 可验证任务身份，但不输出令牌材料。
- `daemon status` 与 `daemon disk-usage` 只报告承载当前任务的 runtime。
- `login`、`logout`、`setup`、`workspace switch`、本地 runtime profile 路径修改、`daemon start/stop/restart`、`daemon logs`、`daemon probe-runtimes` 不可用。
- `daemon stop` 会终止当前任务与同机其他任务，任何情况下都不要尝试。

平台 instructions 与脚本里统一写 `"$MULTICA_CLI_PATH"`，不要写绝对路径或机器名。

## headless 约定

- 显式传 workspace，使用 `--output json`，检查退出码。
- 写操作前先用读命令确认对象存在且状态符合预期。
- 需要幂等时，先按业务键查重再创建；不要靠重复执行同一条 create 来“纠正”。
- 长时间命令带超时；daemon 与网络操作失败时区分「未执行」与「执行结果未知」，后者不要自动重试。
- 凭据只从环境变量或安全存储读取，不落命令行参数。
