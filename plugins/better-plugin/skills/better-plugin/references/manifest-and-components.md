# Manifest 与组件组织

本文件回答：Claude Code 如何识别和组织一个插件，Manifest、组件目录与资源路径如何保证声明和实际文件一致。它只覆盖插件结构和组件注册；Skill、Agent、Hook 等组件内部如何设计，由对应专业 Owner 维护。

## 1. 插件目录模型

插件根目录（Plugin Root）是安装和加载的单元。常见结构：

```text
my-plugin/
├── .claude-plugin/
│   └── plugin.json          # Manifest（可选）
├── skills/<name>/SKILL.md   # Skills
├── agents/<name>.md         # Agents
├── commands/<name>.md       # 平面命令文件
├── hooks/hooks.json         # Hooks
├── .mcp.json                # MCP Servers
├── .lsp.json                # LSP Servers
├── output-styles/           # Output Styles
├── workflows/               # Workflows
├── themes/                  # Themes
├── monitors/monitors.json   # Monitors
├── bin/                     # 可执行文件
├── scripts/                 # 约定目录，由组件显式引用
├── settings.json            # 插件默认设置
└── README.md
```

要点：

- 只有 `plugin.json` 放在 `.claude-plugin/` 内；`skills/`、`commands/`、`hooks/` 等组件目录放在插件根目录，放进 `.claude-plugin/` 不会被加载。
- Manifest 是可选的。没有 Manifest 时，Claude Code 加载标准布局中的组件，并从 Marketplace 条目或 `--plugin-dir` 的目录名取插件名。
- 需要元数据、组件位于非默认路径、`userConfig` 或内联组件定义时，才需要写 Manifest。
- 插件根目录下的 `CLAUDE.md` 不会作为上下文加载；需要进入上下文的说明放进 Skill。

标准布局：

| 组件 | 默认位置 | 说明 |
| --- | --- | --- |
| Manifest | `.claude-plugin/plugin.json` | 元数据与配置，可选 |
| Skills | `skills/` | 每个 Skill 一个 `<name>/SKILL.md` |
| Commands | `commands/` | 平面 `.md` 命令文件；新能力优先使用 Skills |
| Agents | `agents/` | Agent Markdown 文件 |
| Hooks | `hooks/hooks.json` | Hook 配置 |
| MCP Servers | `.mcp.json` | MCP 服务器定义 |
| LSP Servers | `.lsp.json` | LSP 服务器配置 |
| Output Styles | `output-styles/` | 输出样式 Markdown 文件 |
| Workflows | `workflows/` | Workflow `.js` 文件 |
| Themes | `themes/` | 主题 JSON 文件 |
| Monitors | `monitors/monitors.json` | monitors 数组 |
| 可执行文件 | `bin/` | 启用时加入 Bash 工具 `PATH` |
| 默认设置 | `settings.json` | 仅 `agent`、`subagentStatusLine` 生效 |

## 2. Manifest 设计

Manifest 位于 `.claude-plugin/plugin.json`。`name` 是唯一必需字段；其他字段按需设置。

| 字段 | 用途与设计要点 |
| --- | --- |
| `name` | 插件标识符，建议 kebab-case；同时是组件命名空间前缀，必须稳定 |
| `displayName` | UI 展示名；不用于命名空间和查找 |
| `version` | 版本字符串；设置后会将用户固定在该版本直到修改 |
| `description` | 用户看到的能力说明；与 Marketplace 条目保持一致 |
| `author` / `homepage` / `repository` / `license` / `keywords` | 元数据与发现字段；`homepage` 需可解析为 URL |
| `defaultEnabled` | 用户未显式设置时启用后是否默认启动 |
| `dependencies` | 必须启用的其他插件，语法与语义见 `dependency-and-integration.md` |
| `settings` | 插件启用时应用的设置，仅 `agent` 和 `subagentStatusLine` 生效 |
| `userConfig` | 启用时向用户收集的配置项；字段 schema 严格，未知键会加载失败 |
| `skills` / `commands` / `agents` / `hooks` / `mcpServers` / `lspServers` / `outputStyles` / `workflows` | 组件路径或内联定义；组合规则见第 4 节 |
| `channels` / `types` / `experimental` | 频道、Mod 类型声明与实验性字段，按目标版本核验 |
| `$schema` | 编辑器 schema 提示，加载时忽略 |

设计纪律：

- `name`、目录名和 Marketplace 条目名保持同一；组件命名空间、安装 ID 和设置键都依赖它。
- 不要把完整字段全集硬编码进文档；字段事实以目标 Claude Code 版本的官方 Manifest Reference 为准。
- 无法识别的顶级字段会被剥离并产生验证警告；`userConfig` 选项、`channels` 条目、`lspServers` 配置和 `monitors` 条目是严格对象，未知键会让插件加载失败。
- 用 `claude plugin validate <plugin-dir>` 验证 Manifest；CI 中可用 `--strict` 把警告当失败。
- 当前本地文档快照未列出 `optionalDependencies`、`engines` 等字段。若目标版本提供类似能力，先按该版本官方文档核验字段语义和解析行为，再写入设计；不要把未核验字段当作平台契约。

## 3. 组件类型与能力模型

插件只负责“组件在插件中的归属、注册和资源边界”；组件内部设计由对应 Owner 负责。

| 组件类型 | 插件级关注点 | 专业设计 Owner |
| --- | --- | --- |
| Skills | `skills/` 目录、发现、命名、资源和插件命名空间 | Better Skill |
| Agents | `agents/` 文件、注册、命名、预载与可用性 | Better Agent |
| Commands | `commands/` 布局、名称、参数入口与平台兼容 | Better Harness 的命令规范 |
| Hooks | `hooks/hooks.json` 位置、事件注册与脚本资源路径 | Better Hook |
| Hook Modules / Mods | 模块入口、注册文件、运行时兼容与资源组织 | Mod 专项规范；插件层只负责打包和注册 |
| MCP Servers | 配置入口、服务资源路径、`${CLAUDE_PLUGIN_ROOT}` 引用 | MCP 专项规范 |
| LSP Servers | 配置入口与语言服务资源 | 对应工程专业规范 |
| Output Styles | 注册文件与路径 | 对应表达规范 |
| Workflows / Themes / Monitors | 目录、注册、资源与版本兼容 | 对应领域规范 |
| Executables (`bin/`) | 可执行文件路径与启用时的 `PATH` 行为 | 对应实现规范 |
| Channels / `userConfig` | 配置入口、敏感值存储和引用方式 | 插件配置规范 |

这里只识别组件类型和插件级注册边界。不要在本文件复制 Skill、Agent、Hook 或 Mod 的编程与设计规范。

## 4. 组件目录与发现

- 组件路径相对于插件根目录；Manifest 中的组件路径必须以 `./` 开头（`skills` 还接受 `.` / `./`，`mcpServers` 还接受 `https://` 包 URL）。路径不能包含 `..`，不能逃逸插件根目录，目标必须存在。
- 每个组件键与默认目录的关系：

| 键 | 与默认位置的关系 |
| --- | --- |
| `skills` | 追加到默认 `skills/` 扫描；也可用 `"."` 指向插件根目录 |
| `commands` | 替换默认 `commands/` 扫描；使用路径、路径数组或对象映射 |
| `agents` | 替换默认 `agents/` 扫描；条目必须是 `.md` 文件 |
| `outputStyles`、`workflows`、`experimental.themes`、`experimental.monitors` | 替换默认扫描 |
| `hooks`、`mcpServers`、`lspServers` | 与默认文件合并；后声明同名项覆盖先声明项 |
| `experimental.evals` | 指定 eval 目录，不是组件路径键 |

如果 Manifest 设置了替换默认目录的键，Claude Code 会忽略默认目录并提示；需要保留默认内容时显式把默认路径列出来。`claude plugin validate` 会检查常见路径包含和存在性；完整校验以目标版本为准。

组件命名：

- 插件内组件以 `<plugin-name>:<component-name>` 命名空间暴露。
- 插件条目名、Manifest `name` 与安装 ID 保持一致；同名组件跨插件由命名空间隔离，但不要依赖命名空间掩盖重复职责。
- 组件类型支持与名称规则按目标 Claude Code 版本核验；不支持的类型不能写进插件说明冒充可用能力。

## 5. 路径、资源与配置

### 路径变量

| 变量 | 解析结果 | 使用纪律 |
| --- | --- | --- |
| `${CLAUDE_PLUGIN_ROOT}` | 当前已安装插件版本的绝对路径 | 用于捆绑脚本、二进制和配置；更新后会变化，不在这里写持久状态 |
| `${CLAUDE_PLUGIN_DATA}` | `~/.claude/plugins/data/<id>/` | 放依赖、生成代码、缓存等需要跨更新保留的数据 |
| `${CLAUDE_PROJECT_DIR}` | 当前项目根目录 | 项目本地脚本和配置 |

变量只在平台指定的组件字段中解析；在 Skill、Command、Agent 的 Markdown 正文里会被内联替换，但在 Claude 通过 Bash 工具运行的命令中不存在。涉及路径的 hook 命令要按目标版本的引用和引号规则处理。

### `userConfig`

`userConfig` 用于在启用时向用户收集配置：支持 `string`、`number`、`boolean`、`directory`、`file`。每个选项是严格对象，常用字段包括 `type`、`title`、`description`、`required`、`default`、`options`、`multiple`、`sensitive`、`min` / `max`。非敏感值保存到 settings，`sensitive` 值进入安全存储并在 UI 中遮盖；在支持的组件字段中以 `${user_config.KEY}` 引用。敏感值的数量保持精简，不要把秘密直接写进插件文件或配置模板。

### 默认设置

插件根目录的 `settings.json` 和 Manifest 的 `settings` 在启用时应用，但只有 `agent` 和 `subagentStatusLine` 两个键生效，其余键会被丢弃。插件根目录的 `settings.json` 优先于 Manifest 的 `settings`。

### 资源放置

- 插件自有脚本、模板、配置和静态资源放到插件根目录下的约定目录或明确路径，避免放在 `.claude-plugin/`。
- 单个组件的私有资源与组件放在同一插件内；多个插件共用契约时抽公共 Owner，不用相对路径跨插件引用。
- 产出的持久状态放 `${CLAUDE_PLUGIN_DATA}`，不要把运行状态写进 `${CLAUDE_PLUGIN_ROOT}`。

## 6. 元数据和命名

- `name` 使用 kebab-case，不能含空格、`@`、`:`、路径分隔符或控制字符；避免使用官方保留名称或以 `claude-`、`anthropic-` 等开头的名称，`claude plugin validate` 会给出错误或警告。
- `description`、`version`、`author` 等字段在 Manifest 与 Marketplace 条目中可能同时存在；按目标平台规则确定优先级，并在本仓保持 Manifest 与 Marketplace 条目逐字一致，避免版本和描述漂移。
- Marketplace 条目的显示字段（如 `displayName`、`description`）会覆盖 Manifest 中同名展示值；用户看到的是条目上的值。设计时选定唯一真相源并做校验。
- 组件名称、文件路径和插件名称都进入用户可见的命令、命名空间或安装 ID；改名属于兼容性变更，必须按发布规范处理。

## 7. 组件组合约束

- 声明与实际一致：Manifest 中声明的组件路径必须存在；存在但未被声明且不符合默认扫描的文件不应被假设为已加载。
- 空占位文件不算实现；不要为了结构对称保留不使用的目录。
- 不要让一个插件通过相对路径读取另一个插件的文件；跨插件依赖通过依赖契约或显式运行时调用。
- 一个组件只属于一个插件；需要跨插件复用的能力应成为被依赖插件的能力，而不是复制源文件。
- 不要将项目专属配置、凭据、本机路径或绝对路径写入插件组件与模板；凭据走 `userConfig` 或项目私有配置载体。
- 不支持的宿主组件类型、实验性字段或旧版本专有行为，必须标注适用版本和验证状态。
- 组件内部设计（Skill 触发、Agent 权限、Hook 事件、Mod 运行时行为、Command 编排）不在本文件判断；发现疑点转交对应 Owner。

## 8. 结构验证

静态结构验证与真实加载验证分开报告：

| 检查项 | 验证内容 | 常用证据 |
| --- | --- | --- |
| Manifest | JSON 可解析、必填字段、字段类型与未知字段 | `claude plugin validate <plugin-dir>` |
| 目录 | 插件根目录、`.claude-plugin/plugin.json`、标准目录和资源目录 | 目录清单、文件系统检查 |
| 组件 | 声明的组件存在且类型匹配 | `claude plugin validate`、组件清单 |
| 路径 | 相对路径、`./` 前缀、无 `..` 逃逸、目标存在 | 验证器、脚本检查 |
| 引用 | 脚本、配置、资源路径可解析 | 验证器、静态搜索 |
| 命名 | 插件名、组件名、命名空间不冲突 | 清单比对 |
| 默认目录 | Manifest 路径是否意外替换或忽略默认目录 | `claude plugin validate` 警告、目录核对 |
| 加载 | 目标 Claude Code 是否发现并加载组件 | 新会话或 `/reload-plugins`、`claude plugin details` |
| 行为 | 代表性任务是否产生预期结果 | 真实任务或 eval 证据 |

`claude plugin validate` 是 Manifest 的权威静态检查，`claude plugin details` 可以列出已加载或 `--plugin-dir` 副本的组件清单；它们不能替代安装、加载和运行验证。只做了静态检查时，只能报告静态检查通过。

## 9. 官方规范与示例

官方依据（以目标 Claude Code 版本为准）：

- Plugin 概览：https://code.claude.com/docs/en/plugins/overview
- 创建插件：https://code.claude.com/docs/en/plugins/create
- 组件目录：https://code.claude.com/docs/en/plugins/components
- Manifest Reference：https://code.claude.com/docs/en/plugins/manifest-reference

可用示例思路：

- 只有 Skill 的最小插件：`skills/<name>/SKILL.md` + 最小 `plugin.json`（含 `name`）。
- 多组件插件：`skills/`、`agents/`、`hooks/hooks.json`、`.mcp.json` 各自在标准目录，Manifest 只补充元数据与自定义路径。
- 组件路径覆盖：`skills` 追加额外目录；`commands` / `agents` 覆盖默认扫描时显式包含所需目录。

## 平台核验

- 本文件依据本地 Claude 文档快照（Plugin manifest reference、Components、Create plugins）与 `claude-code-plugin-manifest.json`（schema 生成日期 2026-04-23）整理。
- 平台事实：Manifest 位置、字段、目录默认位置、路径规则、组件覆盖规则、`userConfig` 与变量解析、验证命令。
- 使用前按目标 Claude Code 版本核对官方文档与 `claude plugin validate`；schema 字段和组件类型可能变化。
- 当前快照未列出的字段（例如 `optionalDependencies`、`engines` 等，若目标版本已支持）不在本文件中假定语义，先核验后使用。
