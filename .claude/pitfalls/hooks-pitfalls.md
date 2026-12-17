# Hook 反模式完整判例（hooks-pitfalls）

> 本文件是 hook 开发的**完整判例层**：每条给反例 → 为什么错 → 正例 → 边界，正反成对。
> **不自动加载**（放 `.claude/pitfalls/` 而非 `.claude/rules/`）：写/改 hook、判断某条边界时按需 Read。
> 条目编号 `H01`–`H30` 稳定；仓库内引用「H01」即指这里。
> 每个 hook 的阶段与执行路径见 [docs/hooks/hook-lifecycle.md](../../docs/hooks/hook-lifecycle.md)。

## 一、触发与过滤

### H01 用多个 handler 代替脚本内过滤

**反例**

```json
{ "matcher": "Edit|Write", "hooks": [
  { "type": "command", "if": "Edit(**/*.ts*)", "command": "bash lint.sh" },
  { "type": "command", "if": "Edit(**/*.js*)", "command": "bash lint.sh" }
] }
```

**为什么错**

- Claude Code 会按 `if` 只跑匹配的 handler；ZCode 不识别 `if`，两个 handler 都会跑。
- 一次编辑触发多次相同 lint，进程数翻倍，输出重复。

**正例**

保持一个 handler，在启动器里读 stdin 做扩展名预检：

```bash
payload="$(cat)"
printf '%s' "$payload" | grep -Eq '"file_path".*\.(ts|tsx|js|jsx)"' || exit 0
printf '%s' "$payload" | "$node_bin" adapter.mjs
```

**边界**

单端插件可以放心用多个 `if`；跨 Claude Code / ZCode 的插件必须考虑 `if` 被忽略后的行为。

### H02 给非工具事件加 `if`

**反例**

```json
{ "SessionStart": [{ "hooks": [
  { "type": "command", "if": "Bash(git *)", "command": "bash doctor.sh" }
] }] }
```

**为什么错**

- `if` 只在 `PreToolUse`、`PostToolUse`、`PostToolUseFailure`、`PermissionRequest`、`PermissionDenied` 上评估。
- 其他事件设置 `if` 后 handler 永远不会运行，而且失败静默让问题很难发现。

**正例**

非工具事件用 `matcher` 或脚本内判断；`SessionStart` 只看 `source`，不要写 `if`。

**边界**

`Stop`、`SessionStart` 等需要条件时，把判断放进脚本，并保持失败静默。

### H03 把 `if` 当硬权限或安全边界

**反例**

```json
{ "type": "command", "if": "Bash(rm *)", "command": "bash block-rm.sh" }
```

**为什么错**

- Bash 的 `if` 匹配是尽力而为：无法确定命令内容时仍会运行 hook；也可能漏掉复杂写法。
- 安全检查若只靠 `if`，会出现「以为拦住了、实际没跑」的缺口。

**正例**

- `if` 只做性能过滤。
- 硬拦截放在脚本内做完整解析，或交给权限系统。
- 安全门禁保持 fail-open 以外还要有独立体检。

**边界**

权限系统的 allow/deny 规则才是强制边界；hook 只做补充。

### H04 一个 `if` 里写多条规则

**反例**

```json
{ "if": "Edit(**/*.ts)|Edit(**/*.tsx)" }
```

**为什么错**

- `if` 恰好接受一条权限规则，没有 `&&`、`||` 或列表语法。
- 写了也不会按预期组合，容易变成静默失效。

**正例**

- 一条规则一个 handler；跨工具场景改用 H01 的脚本预检。

**边界**

确需多条规则且只服务 Claude Code 时，拆 handler 并接受多进程成本。

### H05 混淆 `matcher` 与 `if`

**反例**

```json
{ "matcher": "Edit(**/*.ts)", "hooks": [...] }
```

**为什么错**

- `matcher` 过滤的是工具名或事件来源，不是文件路径。
- 把路径写进 matcher 不会按预期过滤，可能整个 handler 不触发。

**正例**

- `matcher` 写工具名：`Edit|Write|NotebookEdit`、`Bash`。
- 路径与参数过滤写 `if`，或放进脚本预检。

**边界**

`SessionStart` 的 `matcher` 匹配 `source`；`SubagentStart` 匹配 agent 类型。

## 二、性能与阻塞

### H06 把维护任务挂在 Stop

**反例**

```json
{ "Stop": [{ "hooks": [
  { "type": "command", "command": "bash prune.sh" }
] }] }
```

**为什么错**

- Stop 每轮都触发，`project --fix`、索引重建这类维护任务会反复跑。
- 大多数轮次没有新产物，纯浪费进程与 I/O。

**正例**

- 维护任务放 `SessionStart`，或按天/按状态文件节流。
- Stop 只做与「本轮结果」直接相关的事。

**边界**

确实需要每轮收尾的检查保留在 Stop，但要先做廉价早退。

### H07 节流放在重进程内部

**反例**

```python
# nexusops-observability distill
if now - last < 3600:
    return
```

**为什么错**

- 节流判断在 Python 内，意味着每次 Stop 都先启动 Python。
- 高频事件下，启动成本远大于判断本身。

**正例**

- 在 shell 或轻量入口先看状态文件 mtime，命中直接 `exit 0`。
- 重进程内部保留同一节流作为兜底。

**边界**

状态文件不可读或 `find` 不可用时，继续走原链路，不因节流失败阻塞。

### H08 每个栈各跑一次全量 Stop 复查

**反例**

json/java/react/vue/autotest 的 stop-review 全部无条件启动，各自跑 `lint --changed`。

**为什么错**

- 一次 Stop 起多个 Node + CLI，且多数栈本轮没有相关改动。
- 重复的 `nexusops-plugins env` 与 git 查询叠加。

**正例**

- 启动器先按 `git status` 的扩展名早退；无关栈直接 `exit 0`。
- 有共享文件改动流后，读改动流代替各自跑 git。

**边界**

非 git 仓库或 git 不可用时继续走原链路，保持原行为。

### H09 SessionStart 的 doctor 重复探测

**反例**

7 个插件各有一个 doctor，每次会话都跑 `nexusops-plugins env` + `node --version`。

**为什么错**

- 同一台机器、同一会话，CLI/node 可用性只需要确认一次。
- 并行 hook 让每个 doctor 都重复探测，启动延迟叠加。

**正例**

- 共享就绪缓存（如 `~/.nexusops/state/doctor-ready`，24h）。
- 缓存命中时只做廉价存在性检查，不做版本探测。

**边界**

工具升级或卸载后缓存可能短暂过期；缓存要有 TTL，且 CLI/node 缺失时仍能重新检查。

### H10 observe-only hook 同步阻塞

**反例**

`PostToolUse` 的观测采集脚本没有 `async`，每次工具调用都等它写完。

**为什么错**

- 观测不参与决策，却增加了每次工具调用的延迟。
- 高频事件下阻塞成本累积明显。

**正例**

- 纯 observe hook 设 `"async": true`。
- 需要注入上下文或拦截的 hook 保持同步。

**边界**

`Stop` 的事件落盘若对会话收尾重要，不要盲目 async；先确认进程不会被提前终止。

### H11 把 `async` 当普通 hook 用

**反例**

```json
{ "type": "command", "async": true, "command": "bash deny.sh" }
```

**为什么错**

- 异步 hook 无法阻止或控制行为，`decision`、`permissionDecision`、`continue` 都无效。
- `async: true` 的命令 hook 不受 timeout 约束，可能长期挂着。

**正例**

- 只有 observe 型工作用 `async`。
- 需要决策、注入、拦截的 hook 保持同步。
- 异步脚本自带超时与清理。

**边界**

`asyncRewake` 可以在退出码 2 时把结果送回 Claude，但仍不是同步拦截。

### H12 预检读了 stdin 却没把 payload 传给下游

**反例**

```bash
payload="$(cat)"
grep -q pytest <<<"$payload" || exit 0
exec "$node_bin" adapter.mjs   # stdin 已空
```

**为什么错**

- `exec` 后 Node 读到的 stdin 是空的，解析必然失败。
- 失败静默时表现为「hook 不生效」，很难排查。

**正例**

```bash
payload="$(cat)"
grep -q pytest <<<"$payload" || exit 0
printf '%s' "$payload" | "$node_bin" adapter.mjs
```

**边界**

payload 可能很大（Write 全文）；必要时用临时文件而不是 shell 变量，并确保清理。

## 三、协议与数据

### H13 `eval "$(nexusops-plugins env)"` 没有 `set -a`

**反例**

```bash
eval "$("$rules_bin" env 2>/dev/null)" || true
exec "$node_bin" adapter.mjs
```

**为什么错**

- CLI 输出是裸赋值 `KEY='value'`，不是 `export`。
- 不 `set -a` 时变量只存在于当前 shell，exec 的 Node 读不到 `*_FAILURE_MODE` 等配置。

**正例**

```bash
set -a
eval "$("$rules_bin" env 2>/dev/null)" || true
set +a
```

**边界**

bash-only 脚本不需要导出；只有要传给子进程时才必须 `set -a`。

### H14 取错路径字段

**反例**

```js
const file = payload.tool_input.changedFiles
```

**为什么错**

- `NotebookEdit` 用 `notebook_path`，不是 `file_path`。
- Bash 改动文件在 `tool_response.bashEditDiff.changedFiles`，不在 `tool_input`。
- 取错字段通常静默为空，文件改动记录永远不增长。

**正例**

```js
const file = input.file_path || input.notebook_path || input.path || input.file
const changed = payload.tool_response?.bashEditDiff?.changedFiles
```

**边界**

`bashEditDiff` 是尽力而为（v2.1.269+，可能截断或遗漏），不能当审计依据。

### H15 把脆弱解析当硬门

**反例**

解析测试输出的正则命中失败就直接 `exit 2` 阻止 Stop。

**为什么错**

- 测试输出格式随 runner/版本/语言变化，正则误判会打断正常收尾。
- 解析不到时最安全的动作是静默跳过，不是拦截。

**正例**

- 解析型 hook 只注入摘要，失败静默。
- 硬门只做确定性判断（文件存在、退出码、规则命中）。

**边界**

规则引擎本身可判定的红线性检查仍可 `exit 2`；不要把它和「解析外部输出」混为一谈。

### H16 跨插件兄弟目录软依赖

**反例**

A 插件的 hook 直接 `join(pluginRoot, '..', 'B-plugin', 'scripts', 'tool.sh')` 取兄弟插件脚本执行（曾实例：guardian 取 agile-dev 的交接脚本，机制归位自家后消失）。

**为什么错**

- 兄弟插件可能未安装、目录重命名或 marketplace 布局变化。
- 取不到时若直接执行会失败；失败静默又让功能悄悄消失。

**正例**

- 机制与脚本同插件闭环（guardian 交接模板/脚本在自家 `scripts/`、`references/`）。
- 确需跨插件时先 `existsSync` 判断，取不到就降级为「提示用户手动续接」。
- 依赖不可用时给明确但非阻塞的降级路径。

**边界**

同 marketplace 的兄弟插件可以软依赖，但必须允许缺失并保持主流程可用。

### H17 在 hook 内下载或安装

**反例**

hook 首次运行时下载引擎二进制，然后执行。

**为什么错**

- 下载可能很慢或失败，违反 hook 不阻塞与失败静默。
- 网络不可用时每次会话都重试，拖慢启动。

**正例**

- hook 只做本地预检；引擎缺失时静默跳过。
- 安装/预热交给用户主动调用的 command 或 skill。

**边界**

插件缓存目录里已有二进制的快速检查可以保留；不要在 hook 内触发网络安装。

## 四、上下文与注入

### H18 无预算注入

**反例**

`SessionStart` 把整篇知识文档或几十条检查结果塞进 `additionalContext`。

**为什么错**

- 注入内容进入常驻上下文，挤占后续任务预算。
- 用户无法快速抓住重点，后续每轮都背负这份成本。

**正例**

- `SessionStart` ≤6 行，`PostToolUse` ≤1 行，`Stop` ≤5 行。
- 只给结论、文件路径与可执行命令，详细内容留给对应 skill/command。

**边界**

一次性排障信息可以略长，但仍应给出「跑哪个命令看全量」的指针。

### H19 Stop 不检查 `stop_hook_active`

**反例**

Stop hook 注入提醒并阻止结束，但没有检查 `stop_hook_active`。

**为什么错**

- Claude Code 会因 Stop hook 续跑；下一轮 Stop 再次触发，可能无限重复注入。
- 用户看到同一条提醒反复出现。

**正例**

```js
if (payload.stop_hook_active) process.exit(0)
```

**边界**

ZCode 侧另有连续续跑上限兜底，但双端共用脚本仍应检查该字段。

### H20 hook 自动写 memory / rules / docs

**反例**

Stop hook 把检测到的模式直接写进 `MEMORY.md` 或项目 rules。

**为什么错**

- hook 的判定是启发式，自动写会把误判固化成长期知识。
- 记忆与规则是团队真相源，必须有人确认。

**正例**

- hook 只产候选（文件或提醒），确认与落盘交给 skill/用户。
- 候选文件标明来源、时间与证据。

**边界**

确定性状态（计数、改动记录、缓存）可以自动写；知识类内容不行。

## 五、跨工具与边界

### H21 依赖 ZCode 不支持的 handler / 事件

**反例**

插件 hooks.json 使用 `prompt` / `agent` / `http` / `mcp_tool` handler，或只挂在 ZCode 没有的事件上。

**为什么错**

- ZCode 文档只保证 `matcher` 与进程型命令 hook；高级 handler 可能被忽略。
- 单端能力被当成双端契约，ZCode 侧功能悄悄缺失。

**正例**

- 双端插件用 `command` + `matcher` 承载确定性逻辑。
- 高级 handler 只作 Claude Code 增强，文档写明降级行为。
- 事件只用双端共有的事件（`PostToolUse` / `SessionStart` / `Stop` 等）。

**边界**

只服务 Claude Code 的插件可以放开能力，但 README 要标明基线。

### H22 MCP tool hook 在启动期不可用

**反例**

用 `mcp_tool` handler 挂在 `SessionStart`，指望启动时查知识库。

**为什么错**

- 启动时的 SessionStart（包括 `--continue` / `--resume`）在 MCP 服务器连接前触发。
- Claude Code 会跳过该 hook，调试日志里才看得到。

**正例**

- 启动期需要的能力走 `command` + CLI。
- `mcp_tool` 留给会话中后段的事件。

**边界**

`/clear` 或压缩后的 SessionStart 可能 MCP 已连接，但不能假设启动期一定可用。

### H23 Worktree 下拿 `CLAUDE_PROJECT_DIR` 当工作目录

**反例**

hook 用 `${CLAUDE_PROJECT_DIR}` 找当前正在编辑的文件。

**为什么错**

- `CLAUDE_PROJECT_DIR` 固定为会话启动的主检出，进入 worktree 后不跟着变。
- 读到的是主检出的旧文件，不是 worktree 里的实际改动。

**正例**

- 需要知道 Claude 当前工作目录时读 stdin 的 `cwd`。
- 需要引用插件内脚本时用 `${CLAUDE_PLUGIN_ROOT}`。

**边界**

需要稳定项目根（配置、日志）时仍可用 `CLAUDE_PROJECT_DIR`，但要明确语义。

### H24 以为 `once` 在所有 hook 上都生效

**反例**

在 settings 或 agent frontmatter 的 hook 上写 `"once": true`。

**为什么错**

- `once` 只在 skill frontmatter 声明的 hooks 上生效；其他位置被忽略。

**正例**

- 一次性初始化放 skill frontmatter hook 并设 `once: true`。
- settings hook 用状态文件自己控制只执行一次。

**边界**

skill hook 注册后会持续到会话结束；`once` 只是首次成功后移除。

### H25 把 `prompt` / `agent` handler 挂到高频工具事件

**反例**

每次 `PostToolUse(Edit)` 都跑一次 `prompt` hook 做语义检查。

**为什么错**

- 每次工具调用都产生模型调用，token 与延迟成本高。
- 高频事件下极易拖慢主流程，且误判会不断打断。

**正例**

- 语义检查只挂 `Stop` / `SubagentStop` 等低频事件。
- 每轮最多一次，失败放行。
- 高频事件用确定性 `command` hook。

**边界**

`agent` handler 仍是实验性能力，不用于关键路径。

## 六、平台运行时（Node / OS）

### H26 用 `readSync` 循环读 hook stdin

**反例**

```js
const buf = Buffer.alloc(1024)
while (readSync(0, buf) === 0) { /* 等待数据 */ }
```

**为什么错**

管道模式下 `readSync` 可能立即返回 0，读到空 payload，hook 静默失效——症状与「事件没触发」完全一致，极难定位。

**正例**

`JSON.parse(readFileSync(0, 'utf8') || '{}')`，解析失败按空对象放行。

**边界**

超大载荷才需要流式读取；hook payload 本身有宿主上限，整读足够。

### H27 用 `os.tmpdir()` 定位跨进程缓存

**反例**

`join(tmpdir(), '.cache.json')` 承载跨事件状态。

**为什么错**

Git Bash 等环境会把 `TEMP` 改成 `/tmp`，Node 照抄后可能写到 `<盘符>:\tmp\`（通常不存在，写入静默失败）；排查时只看到「文件不存在」。

**正例**

跨事件状态写插件部署目录下（`os.homedir()` 派生）或显式绝对路径；临时文件用 `tmpdir()` 前确认目录存在。

**边界**

纯 scratch（失败可重来）可以用 tmpdir；承载状态的不行。

### H28 把「write 返回成功」当「已送达」

**反例**

Windows 上 `writeFileSync('CONOUT$', data)` 后直接认为终端已显示。

**为什么错**

Node 先把相对路径 resolve 成 `<cwd>\CONOUT$`，创建普通文件并返回成功——多通道回落链被短路，数据永远到不了目标。

**正例**

传输函数返回 true 必须代表对方真的收到；设备路径 / 命名管道用只写、非 create 语义打开，失败返回 false 交给上层回落。

**边界**

写普通文件与 JSONL 不受影响；涉及设备路径、管道、终端序列时必查。

### H29 无界等待锁或 IO

**反例**

hook 里 `while (exists(lock)) sleep(1)` 一直等。

**为什么错**

hook 阻塞主流程，违反失败静默 / 不阻塞红线；并发一高直接拖垮工具调用。

**正例**

有界等待 + 分级：观测类（开始 / 提示）等 ~100ms 拿不到就丢；门禁 / 用户决策类等数秒，超时仍执行或明确降级。

**边界**

只有毫秒级临界区（读-改-写状态）才需要锁；纯追加日志不需要。

### H30 包装器预检与引擎检查脱节

**反例**

```bash
# 引擎里有 specs 只读提示，包装器预检却只放行 delivery 与 docs
printf '%s' "$payload" | grep -Eq '\.claude[/\\]+delivery[/\\]+|[/\\]+docs[/\\]+' || exit 0
```

**为什么错**

- 预检为省进程只放行部分路径，引擎里对应路径的检查在真实 hook 链路上永远跑不到。
- 单测直接调引擎函数，不经包装器，一直是绿的；README 写了会提示，实际静默。

**正例**

引擎每加一类检查，包装器预检同步加分支，脚本头注释写明两者一一对应：

```bash
printf '%s' "$payload" | grep -Eq '\.claude[/\\]+delivery[/\\]+|\.claude[/\\]+specs[/\\]+|[/\\]+docs[/\\]+' || exit 0
```

README 每条声称的 hook 行为配一条经过包装器的用例：喂 payload 给 `.sh`，断言退出码与输出。

**边界**

- 预检扫整个 payload 时，Write 的 `content` 也会被匹配，命中关键词会白起一次引擎。这是性能问题不是正确性问题，热路径再收窄到 `tool_input.file_path`。

### H31 为提醒去重自造控制状态文件

**反例**

四个「防重复提醒」hook 各自把节流戳写成独立状态文件，三处散落、字段残缺：

```json
{"updated_at":"2026-12-05T14:25:58.935Z","issue_count":0}
{"at":"2026-12-05T10:02:11.000Z"}
```

文件名 `harness-memory-fresh.json`（藏在 `state/` 二层）、`doctor-env-cli.json`、`obs-cli.json`、隐藏点文件 `.knowledge-reminder-state`（还落在别人的来源目录 `logs/observation/`）——打开任何一个都看不出是谁写的、干啥用、删了会怎样；时间字段三套写法（`updated_at` / `at` / `ts`）；schema 文档漏登一半。

**为什么错**

- 控制状态（「我今天弹过没」）不是日志，混进 `logs/` 日志目录语义错位；人打开完全不可读，维护者要翻代码才知道用途。
- 同一信息跨文件重复（时间戳三套写法）、死字段（写不读的 `issue_count`）只增漂移面。
- 为了 nudge 造载体是给噪音配基建：提醒真正该跟的是问题状态——问题在就每会话直注，修好即静默，天然零状态。

**正例**

提醒类 hook 不落任何控制状态文件，直接按问题现状直注（与 doctor-env 缺失项注入同模式）；确需持久状态（跨会话摘要、租约、改动流）才落文件，命名与字段按规范：`<插件>-<hook 或域>-<语义后缀>`（`-summary` / `-state` / 流水 `.jsonl`），键用常用英文名词（`description` / `time` / `issues` / `updated_at`），同一信息只存一处，全量登记进 hook-log-schema。

**边界**

- 确实每轮都触发（如 Stop 事件）的注入需要去重时，优先改触发面（挪到 SessionStart）或按会话目录内容去重，不新建顶层状态文件。
- 跨进程读-改-写状态用 guardian 的 `withLock`（hook-log 库），不各造原子写。

## 通用红线复用

以下约束已在 rules 层，不在此重复：

- hook 失败静默、不阻塞：`.claude/rules/plugin-authoring.md` 失败静默节。
- 不解析 YAML、统一走 CLI：`.claude/rules/plugin-development.md`。
- 不写真实凭据：`.claude/rules/plugin-development.md`；不写死绝对路径：`.claude/rules/plugin-authoring.md`。
- Windows 解释器解析链与 shell 形式：`.claude/rules/plugin-authoring.md`。