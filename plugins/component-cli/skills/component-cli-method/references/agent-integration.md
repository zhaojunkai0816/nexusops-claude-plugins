# Agent 接入：skill / MCP / setup

本文件是 Phase 4（agent 接入）的实现细节。CLI 能查只是基础；让 agent **想到用、用得对、装得上**，才是知识 CLI 的价值兑现。

## 一、三层接入

| 层 | 形态 | 解决 | 何时做 |
| --- | --- | --- | --- |
| skill | `skills/<name>/SKILL.md` | agent 知道「何时查、查哪条、别凭记忆」 | 与 CLI 同步首发 |
| MCP | `<cli> mcp` stdio server | IDE 原生调用，省掉 shell 解析 | 有 IDE 用户时 |
| setup | `<cli> setup` | 一键写入客户端配置/技能/工作流 | 对外分发时 |

三层不是重复：skill 管「时机与纪律」，MCP 管「调用通道」，setup 管「安装摩擦」。

## 二、Skill 文件

### 目标

让 agent 在写组件代码前先查 API，而不是靠训练记忆猜。skill 不是 CLI 文档的副本。

### 必备内容

1. **安装检查**：`which <cli> || <安装命令>`；缺失时自动安装或明确引导。
2. **核心纪律**：写码前先查；用 `--format json`；`--version` 对齐项目实际版本；改完代码跑 `lint`。
3. **场景 → 命令映射**：

| 场景 | 命令 |
| --- | --- |
| 写组件/页面 | `info` → `demo` →（定制）`semantic`/`token` |
| 查完整文档 | `doc` |
| 排障 | `env` → `doctor` → `info --version X` → `lint` |
| 升级 | `changelog` / `migrate` |
| 看项目用量 | `usage` |
| 选组件 | `list` |
| 反馈问题 | `bug` / `bug-cli`（先预览再提交） |

4. **全局参数**：`--format`、`--version`、`--lang`、`--detail`、`-V`。
5. **边界**：本 CLI 只读知识查询/分析，不直接改业务代码；迁移 `--apply` 只产提示。

### frontmatter

```yaml
---
name: <cli-name>
description: >
  Use when the user's task involves <component library> — writing components,
  querying props/demos/tokens, debugging usage, or migrating versions.
  Triggers on imports from '<package>' or explicit questions about <library>.
allowed-tools:
  - Bash(<cli> *)
  - Bash(which <cli>)
  - Bash(npm install -g <package>*)
---
```

`allowed-tools` 只放本 CLI 命令与安装命令，不要给宽泛 shell 权限。

### 写作纪律

- 只写触发条件与工作流，不总结 CLI 内部实现。
- 每个场景给 2–5 条命令，不要把所有 flag 列一遍。
- 明确「不要凭记忆写 API」——这是 skill 存在的核心理由。
- 双语：如果组件库有中文用户，skill 可以给中文说明，但命令与参数保持英文。

## 三、MCP server

### 进程模型

`<cli> mcp` 启动 stdio server；`--version` / `--lang` 在启动时解析一次，所有工具复用，不在每次调用时重新探测。

### 工具设计

- 与知识命令 **1:1 映射**，不要另造语义。
- 工具名带前缀：`<lib>_list`、`<lib>_info`、`<lib>_doc`、`<lib>_demo`、`<lib>_token`、`<lib>_semantic`、`<lib>_changelog`。
- 描述写「什么时候用」，而不是「返回什么」。
- 参数最小化：大多数工具只需要 `component`，可选 `detail` / `name`。
- 返回统一 JSON 文本；错误用 `isError: true`，内容仍是标准错误对象。

```ts
{
  name: '<lib>_info',
  description: 'Get component API information including props, types, and default values.',
  inputSchema: {
    type: 'object',
    properties: {
      component: { type: 'string', description: 'Component name (e.g. Button, Table)' },
      detail: { type: 'boolean', description: 'Include full detail' }
    },
    required: ['component']
  },
  annotations: {
    title: 'Get Component Info',
    readOnlyHint: true,
    destructiveHint: false,
    idempotentHint: true,
    openWorldHint: false
  }
}
```

注解必须如实：只读、无副作用、无外部访问。如果工具有网络/写文件行为，不要标 `readOnlyHint`。

### 复用命令层

工具 handler 调用与 CLI 相同的业务函数（`getComponentInfo(...)`），不要复制一份逻辑。命令层返回 `data | CLIError`，MCP 层只做 `toMcpResult`：

```ts
function toMcpResult(data: unknown) {
  if (isCliError(data)) {
    return { content: [{ type: 'text', text: JSON.stringify(data) }], isError: true };
  }
  return { content: [{ type: 'text', text: JSON.stringify(data) }] };
}
```

### Prompts（可选）

1–2 个即可：

- `<lib>-expert`：专家工作流——先查再写、别重复调用、按版本查。
- `<lib>-page-generator`：页面生成——先拉相关组件的 info/demo/token，再写代码。

prompt 文本要短，引用工具名，不要复制整份 skill。

## 四、`setup` 命令

### 目标

把 agent 接入变成一条命令，且**幂等**：重复执行不重复追加、不覆盖用户已有配置。

### 客户端矩阵

| 客户端 | MCP 配置 | Skill 位置 | 指令文件 | 备注 |
| --- | --- | --- | --- | --- |
| Claude | `.mcp.json`（`mcpServers`） | `.claude/skills/<name>/` | `CLAUDE.md` | 原生 project skill |
| Cursor | `.cursor/mcp.json`（`mcpServers`） | `.agents/skills/<name>/` | `AGENTS.md` | 共享 skill |
| VS Code | `.vscode/mcp.json`（**`servers`**） | `.agents/skills/<name>/` | `AGENTS.md` | key 不同，别写错 |
| Codex | — | `.agents/skills/<name>/` | `AGENTS.md` | 只支持 skill |
| GitHub Actions | — | — | — | 写 `.github/workflows/<name>.yml` |

### 模式

| 模式 | 行为 |
| --- | --- |
| `mcp`（默认） | 只写 MCP 配置 |
| `skill` | 只装 skill + 写托管指令块 |
| `both` | 两者都做 |
| `ci` | 只写 GitHub Actions 工作流（仅 `github-actions` 客户端） |

### 幂等规则

1. 读现有配置；JSON 解析失败时不要覆盖——报错退出或让用户确认。
2. 合并 `mcpServers`/`servers`：只增/替换本库条目，保留其他 server。
3. 指令文件用托管块：

```md
<!-- <cli> setup start -->
...生成的说明...
<!-- <cli> setup end -->
```

重复执行时替换块内容，不追加第二份。用户手写内容在块外，不得删除。
4. `--dry-run`：只打印将要写入的内容，不落盘。
5. `--check`：对比期望配置与实际配置，输出 `configured`/`problems`，不写文件。
6. 路径可移植：配置里的命令用 `npx -y <package>` 或全局命令，不要写本机绝对路径。

### 生成参数

- 传了 `--version`：把版本 pin 进 MCP args。
- 传了 `--lang zh`：把语言 pin 进 args；默认英文省略。
- 不要生成互相矛盾的配置（例如同时写两个不同版本的 server）。

### GitHub Actions

可选产出 advisory 工作流：checkout → setup node → install → build → `doctor --format json` → `lint ./src --format json`。不要在默认流程里自动提交/发布。

## 五、更新检查与自升级

### 更新检查

- 命令完成后异步检查 npm registry；**最多每 24h 一次**，本地缓存 `{ lastChecked, latestVersion }`。
- 超时 3s；失败静默。
- 提示只写 **stderr**，绝不污染 stdout 的 JSON。
- `CI=1` 或 `NO_UPDATE_CHECK=1` 跳过。
- 检查不得阻塞命令退出（fire-and-forget 或短超时）。

### 自升级

- 从 `process.argv[1]` / 可执行文件路径推断包管理器。
- 执行对应的全局安装命令；失败给手动命令。
- 版本未变化 → `VERSION_UNCHANGED`，不算失败。

### 问题反馈

- `bug` / `bug-cli` 先预览，用户确认后再提交。
- `gh` 不可用时给安装链接或预填 URL。
- 支持 opt-out 环境变量，设置后不再自动建议。

## 六、agent 接入验收

- [ ] skill 能在「写组件前」被触发；`allowed-tools` 只含本 CLI。
- [ ] skill 场景表覆盖：写码、查文档、排障、升级、用量、选组件。
- [ ] MCP 工具与知识命令 1:1；注解如实；启动时解析版本/语言。
- [ ] MCP 错误返回 `isError`，内容仍是标准错误对象。
- [ ] setup 支持 Claude/Cursor/VS Code/Codex/GitHub Actions 中至少 Claude + 一个共享 skill 客户端。
- [ ] setup 幂等：重复执行不重复追加、不删用户内容、保留其他 server。
- [ ] `--dry-run` 不落盘；`--check` 能指出漂移。
- [ ] 更新提示只走 stderr；CI 跳过；失败静默。
- [ ] 生成的配置路径可移植，无本机绝对路径。
