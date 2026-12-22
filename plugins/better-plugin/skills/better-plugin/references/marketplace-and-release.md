# Marketplace、版本与发布

本文件回答：插件如何被用户发现、安装、更新、发布、升级和退役。它维护分发与生命周期规范，不规定插件内部 Harness 组件如何设计；插件能力边界见 `plugin-architecture.md`。

## 1. Marketplace 模型

必须区分以下概念：

- **Marketplace**：包含 `.claude-plugin/marketplace.json` 的目录或仓库，是插件目录和分发入口。
- **Plugin**：可独立安装、启用、更新和管理的能力单元。
- **Bundle Plugin**：由 `dependencies` 组成的组合安装入口，本身不是专业能力插件。
- **Plugin Source**：Marketplace 条目指向的插件获取来源。
- **Release**：某个插件可被解析和分发的版本快照。
- **Install Scope**：user、project、local 三种作用域，决定启用记录写入哪个设置文件以及谁可见。

一个 Marketplace 可以收录多个独立插件和 Bundle，但 Marketplace 不拥有这些插件的专业知识，也不复制插件组件。安装范围、启用和安装状态属于宿主 / 用户设置，不等于插件产品授权。

## 2. Marketplace 目录设计

Marketplace 文件位于 Marketplace 根目录的 `.claude-plugin/marketplace.json`。相对路径插件源从 Marketplace 根目录解析，不是从 `.claude-plugin/` 解析。

顶层关键字段：

| 字段 | 设计要点 |
| --- | --- |
| `name` | Marketplace 标识符；用户安装时会出现在 `<plugin>@<marketplace>` 中；不得使用官方或保留名称 |
| `owner` | 维护者信息，`name` 必需 |
| `plugins` | 插件条目数组；`name` 与 `source` 为必需 |
| `description` / `version` | Marketplace 描述与清单版本 |
| `metadata.pluginRoot` | 插件源使用裸名称时的解析目录；需按目标版本支持情况使用 |
| `allowCrossMarketplaceDependenciesOn` | 允许作为依赖安装的其他 Marketplace 名称列表；仅根 Marketplace 的列表生效 |
| `renames` / `forceRemoveDeletedPlugins` | 插件重命名与删除后的迁移、清理治理字段 |

插件条目除 `name`、`source` 外可设置 `description`、`version`、`category`、`tags`、`strict`、`relevance`、`dependencies`、`defaultEnabled`、`displayName`、`metadata`、`headers`、`headersHelper` 等；也可以承载与 `plugin.json` 同名的元数据和组件字段，但必须理解条目与 Manifest 的组合和优先级：

- 插件有 `plugin.json` 时，Manifest 是权威来源；`strict`（默认 `true`）决定条目组件字段是附加还是冲突；条目中的 `hooks` 只接受内联对象，文件路径 hook 不会运行。
- 插件没有 `plugin.json` 时，条目本身就是 Manifest。
- 展示字段优先使用条目上的值，条目未设置时回退到 Manifest；`plugin.json` 的 `version` 优先于 Marketplace 条目的 `version`。
- 保持 Marketplace 条目名与插件 Manifest 的 `name` 一致；不一致会导致按安装名或清单名查找失败。

## 3. 插件来源与分发

常用来源：

| 来源类型 | 何时使用 | 关键约束 |
| --- | --- | --- |
| 相对路径 | 插件位于 Marketplace 仓库内 | 以 `./` 开头，从 Marketplace 根目录解析，不能包含 `..`，目标必须存在 |
| `github` | 插件是独立 GitHub 仓库 | `owner/repo`，可指定 `ref` / `sha` |
| `url` | 其他 git 仓库 | 完整 git URL，可指定 `ref` / `sha` |
| `git-subdir` | 插件位于其他仓库子目录 | `url` + `path`，可按需部分克隆 |
| `npm` | 通过 npm registry 或 tarball 分发 | 不执行包安装脚本；受 registry 和 URL 规则约束 |
| `archive` | HTTPS zip 存档 | 可指定 `sha256` 完整性校验 |
| `command` | 由命令生成目录 | 永远不会被 Claude Code 自动安装；用户必须先安装，且限制 `headersHelper` |

选择来源的原则：

- Marketplace 仓库内的插件用相对路径，不要写指向仓库外的路径或使用 `..`。
- 插件在远端独立仓库时用 `github` 或 `url`，并固定 `ref` / `sha` 以保留可追溯来源。
- Monorepo 子目录用 `git-subdir`；跨平台或非 git 服务按字段能力选择。
- 不要混用 Marketplace 条目与 Manifest 的组件声明造成双重真相源；有 `plugin.json` 时让 Manifest 成为组件权威。
- 来源与版本发布标签要匹配，确保依赖版本约束能够解析。

## 4. 插件版本治理

NexusOps 团队策略采用 SemVer：

| 变化 | 适用情况 |
| --- | --- |
| Major | 不兼容的能力、接口、配置、依赖或行为变化 |
| Minor | 向后兼容的新能力 |
| Patch | 向后兼容的缺陷修复 |

版本设计纪律：

- `plugin.json` 的 `version` 与 Marketplace 条目的 `version` 保持同步；发布检查必须核对两者和实际标签。
- 设置 `version` 会把用户固定在缓存版本直到修改；发布新版本时要更新版本并确保更新流程能获取它。
- 每次发布说明至少包含：新增、变更、删除、依赖变化、兼容性变化、迁移要求和已知问题。
- 发布可被其他插件依赖的版本时，确保目标仓库有对应 `<plugin-name>--v<version>` 标签；相对路径插件的标签打在其 Marketplace 仓库上。
- 不要发布无版本说明的破坏性变更；不要用强制移动标签掩盖已发布版本的变化。

## 5. 发布流程

建议六阶段：

1. **发布准备**：确定版本、变更范围、依赖变化、兼容性和回滚方案。
2. **静态检查**：Manifest、目录、路径、frontmatter、引用、配置和依赖声明；运行 `claude plugin validate`，CI 用 `--strict`。
3. **安装验证**：从实际 Marketplace 或测试来源安装，确认作用域、依赖安装和启用状态。
4. **运行验证**：确认组件发现、加载、触发、核心行为、权限和失败路径。
5. **升级验证**：从上一版本升级或安装到旧版本之后更新，检查迁移、配置兼容和依赖变化。
6. **发布与发布后检查**：更新版本与 Marketplace 条目，确认用户能发现、安装并加载新版本。

发布前必须确认 `plugin.json` 与 Marketplace 条目的 name / version / description 一致；发布后在目标环境检查 `claude plugin list`、`claude plugin details` 或等价宿主诊断记录。

## 6. 安装与升级

设计与文档需要考虑用户实际会遇到的流程：

- 安装范围：user（`~/.claude/settings.json`）、project（`.claude/settings.json`）、local（`.claude/settings.local.json`）；project 范围需要协作者各自安装副本，不是自动下载。
- 安装前：Marketplace 注册、来源可信度、插件详情与组件清单可检查；隐私、权限和副作用可说明。
- 安装时：依赖按第 `dependency-and-integration.md` 的规则安装、启用或被拒绝；`defaultEnabled: false` 的插件安装后可能保持关闭，需要用户显式启用。
- 更新时：自动更新由 Marketplace 设置和插件条目策略决定；版本固定、标签解析和缓存版本会影响用户收到什么内容。
- 会话生效：更新后需要重启会话或运行 `/reload-plugins`；`claude plugin update` 不保证运行中的会话已经加载新内容。
- 卸载时：默认删除最后一个安装范围的持久数据目录，缓存文件会按宿主策略保留或清理；数据保留可用 `--keep-data` 等平台能力处理，按目标版本文档说明。
- 升级后检查：旧配置是否兼容、依赖约束是否仍满足、是否需要重新配置 `userConfig`。

不要凭经验编造安装、缓存和自动更新行为；按目标 Claude Code 版本的安装、加载和 CLI 参考核验。

## 7. 兼容性和弃用

- 插件应声明或记录支持的 Claude Code 版本基线、依赖版本范围和必要的宿主特性。
- 删除或重命名组件、改变 Manifest 字段含义、改变默认行为、改变依赖或配置格式，都属于兼容性变更，按发布版本策略处理。
- 弃用插件时先给出迁移路径：替代插件、替代组件、迁移命令或人工步骤；存在 `renames` 等 Marketplace 治理能力时按平台规则维护。
- 移除插件前确认 Marketplace 注册项、依赖方、文档引用和用户配置的迁移；不要留下已删条目或指向空目录的来源。
- 平台行为变化时记录版本、核验日期和影响范围；不把单一版本观察推广为所有版本。

## 8. 安全与信任

插件是可执行扩展，不是只有 Markdown。

- 插件可以包含 hooks、monitors、Mod、MCP/LSP 服务器、`bin/` 可执行文件、脚本和会进入上下文的 Skill / Command / Agent；这些内容可能以用户权限运行或影响 Claude 的工具调用。
- 安装前应让用户能看到插件来源、组件清单、权限、网络访问和外部副作用；不要让用户只能通过“安装成功”判断可信。
- 凭据、令牌和本机路径不得写进插件仓库、Manifest 或示例；使用 `userConfig` 的 `sensitive`、项目私有配置载体或宿主安全存储。
- Hook、MCP、脚本和 Mod 的权限、输入输出、失败静默或阻止策略由对应专业 Owner 设计；发布检查只验证其资源存在、声明可信和风险披露。
- 自动更新会改变磁盘上的插件内容；发布方应把自动更新和版本固定策略纳入兼容性说明。

## 9. 发布验证

发布结论必须带证据，且区分层级：

| 检查层级 | 证据 | 不能替代 |
| --- | --- | --- |
| 静态结构 | `claude plugin validate`、目录与引用检查 | 安装、加载、运行 |
| Manifest / 配置 | JSON 解析、字段检查、`--strict` | 宿主发现与加载 |
| 依赖解析 | 依赖声明核对、缺失/冲突测试、版本标签核对 | 业务行为 |
| 安装 | 实际安装、依赖安装、作用域与启用状态 | 组件加载 |
| 加载 | `claude plugin details`、`/reload-plugins`、宿主诊断 | 用户任务结果 |
| 行为 | 代表性任务、eval 或验收用例 | 公开发布可达性 |
| 升级 | 旧版本到新版本迁移和兼容性检查 | 新用户安装体验 |
| Marketplace 发布 | 条目可发现、来源可解析、版本正确 | 运行时行为 |

只完成静态检查时只能报告“静态检查通过”；没有执行的测试标 UNKNOWN，不用“应当通过”替代。`claude plugin validate` 帮助验证 manifest 和组件结构，但不替代真实安装、加载和行为测试。

## 10. 故障处理

按症状定位层级，不直接猜原因：

- **安装失败**：检查 Marketplace 是否注册、来源路径是否存在、相对路径是否以 `./` 开头、是否包含 `..`、跨 Marketplace 依赖是否在允许列表、`command` 源是否需要先安装。
- **依赖错误**：检查依赖名称、版本范围、标签是否存在、多个插件约束是否冲突、依赖是否被禁用、Marketplace 当前副本是否满足范围。
- **插件未加载**：检查项目/用户/本地作用域的启用设置、`defaultEnabled`、依赖是否安装、是否需要 `/reload-plugins`、组件路径是否被忽略。
- **组件缺失**：检查组件是否放在插件根目录的默认位置、Manifest 路径是否 `./` 开头、是否指向 `.claude-plugin/` 内、组件类型是否被目标版本支持。
- **更新后不生效**：检查版本固定、缓存版本、自动更新策略和运行中会话是否重载。
- **发布不可发现**：检查 Marketplace 条目与 Manifest 名称/版本一致性、来源是否可访问、是否发布标签、校验字段是否正确。

故障处理记录目标、宿主版本、命令、实际输出和修复验证；不要把未复现的推断写成事实。

## 平台核验

- 核验日期：2026-12-22。
- 官方依据：Claude Code Plugins 文档的 Marketplace reference、Create a marketplace、Plugin dependencies、Install plugins、Loading plugins、Security、Publish。
- 本文件依据本地 Claude 文档快照整理；版本固定、版本解析、缓存、自动更新和安装作用域行为可能随 Claude Code 版本变化。
- 当前快照核验要点：Marketplace 文件位置和条目字段、相对路径规则、条目名与 Manifest 名一致性、来源类型与限制、`allowCrossMarketplaceDependenciesOn`、依赖版本标签解析、安装作用域与启用文件、`--strict` 验证。
- 使用前按目标 Claude Code 版本官方文档和实际 CLI 行为核验；未验证的平台细节标 UNKNOWN。
