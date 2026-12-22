# Claude Code Skill 平台机制参考

本文件用于审查 Claude Code Skill 的平台兼容性。平台字段、目录发现、调用控制和加载行为会随版本演进；不要把本文件当成永久 schema。每次审查都应记录目标 Claude Code 版本、核验日期和官方文档依据。

官方文档：<https://code.claude.com/docs/en/skills>

## 1. 先区分标准与平台扩展

Claude Code Skills 基于 Agent Skills 开放标准，并提供额外的 Claude Code 功能。审查时区分：

- **开放标准字段与约定：**可能用于跨工具分发。
- **Claude Code 扩展：**依赖 Claude Code 的调用控制、上下文、动态注入或其他宿主行为。
- **项目自定义元数据：**仅供项目自己的工具读取，不代表平台会执行该字段。

如果目标不仅是 Claude Code，还包括 claude.ai、Skills API 或其他 Agent Skills 宿主，应逐项检查字段兼容性。Claude Code 接受的扩展字段不一定被其他宿主接受。

## 2. Frontmatter 核验

Frontmatter 必须位于 `SKILL.md` 文件开头，使用 YAML 分隔线包围。字段名必须与平台文档一致；未知字段可能被忽略，YAML 解析失败也可能导致元数据不按预期生效。

当前 Claude Code 官方文档列出的字段包括：

| 字段 | 主要作用 | 审查重点 |
| --- | --- | --- |
| `name` | Skill 命令名称；未设置时可由目录名提供 | 检查命名、目录和插件命名空间 |
| `description` | 说明能力和适用任务，供模型判断何时使用 | 任务具体、触发边界清楚、避免过宽 |
| `when_to_use` | 补充触发场景和示例请求 | 与 description 合并后的展示长度和语义一致性 |
| `argument-hint` | 提示调用时需要的参数 | 与实际参数和调用方式一致 |
| `arguments` | 声明具名位置参数，供正文变量替换 | 参数顺序、名称和引用位置一致 |
| `disable-model-invocation` | 禁止模型自动调用 | 不要误认为它只是隐藏菜单入口 |
| `user-invocable` | 控制是否显示为用户可调用的斜杠入口 | 不要误认为它会禁止模型调用 |
| `allowed-tools` | Skill 调用后可预先授权使用的工具 | 不要将其描述成完整安全沙箱 |
| `disallowed-tools` | Skill 活跃期间禁止调用的工具 | 核验作用范围和当前版本行为 |
| `model`、`effort` | 指定模型或推理力度 | 检查目标版本和模型是否支持 |
| `context`、`agent`、`background` | 控制分叉上下文和 Agent 执行方式 | 仅在对应执行模式下核验 |
| `hooks` | 在 Skill frontmatter 中定义 Hook | 按 Hook 官方文档核验事件、格式和限制 |
| `paths` | 指定与文件路径相关的激活范围 | 检查 glob、工作目录和适用版本 |
| `shell` | 指定动态命令注入使用的 shell | 核验操作系统、shell 和工具可用性 |
| `metadata` | 项目或作者自定义的键值元数据 | 不要假设 Claude Code 会解释自定义值 |
| `license`、`compatibility` | 许可证和环境兼容信息 | 区分标准字段与 Claude Code 实际执行行为 |

以上是核验入口，不是要求每个 Skill 都填写的字段清单。字段是否必需、支持哪些值、是否仅对特定模式有效，必须以目标版本官方文档为准。

## 3. 调用控制不能混淆

重点区分以下行为：

- `user-invocable: false`：隐藏用户斜杠菜单入口；不等于禁止模型自动使用。
- `disable-model-invocation: true`：阻止模型自动调用，保留用户显式调用；适用于有副作用或需用户决定启动时机的 Skill。手动 Slash Command 不使用该字段。
- 默认调用方式：根据描述和任务匹配情况，模型可能自动使用；用户也可能显式调用。

选择时先问：是否希望用户手动启动？是否允许模型在任务匹配时主动调用？是否有副作用或必须由用户发起的步骤？不要把“是否显示在菜单”和“是否允许模型调用”混为一谈。

Agent 预加载、显式调用、模型自动匹配、运行时读取 reference 是不同机制。必须按目标版本验证，不得从正文中的文字提及推断加载已发生。

## 4. Description 与上下文预算

Description 应先表达最重要的任务和触发场景，避免把整个工作流塞进元数据。多个 Skill 的描述过于相似时，应检查职责重叠和路由竞争。

Claude Code 官方文档说明 `description` 与 `when_to_use` 会合并进入 Skill 列表，并受展示长度限制；单条与合计硬限以当前官方文档与目标版本实测为准。该预算和截断行为属于平台实现细节，可能变化；不要将历史数字写成永久保证。核验时记录目标版本和官方文档。

版本敏感事实（v2.1.x 观察，按目标版本复核）：所有 skill 的 name 与 description 常驻上下文，默认总量约占上下文窗口 1%；超出时保留 name，从调用最少的 skill 开始删 description。设计侧对策：description 只写触发、关键用例前置；项目按栈启用插件；低频 skill 用 `skillOverrides` 的 `name-only` 只留名字；用 `/context` 看 Skills 占用、`/doctor` 看预算告警；`skillListingBudgetFraction` 按需调整，不默认调高。

## 5. Supporting files 与路径

Skill 可包含 `references/`、`scripts/`、`assets/` 等支持文件。审查时确认：

- 每个文件都有明确用途和真实消费者。
- 主文件说明何时读取 reference，以及读取后要完成什么。
- 引用路径相对于 Skill 目录组织，不依赖作者机器上的绝对路径。
- 脚本调用路径、执行权限、解释器和依赖在目标环境中成立。
- 资产文件确实用于输出或操作，不是无意义的上下文堆积。
- 对动态上下文注入、变量替换和 shell 命令，按官方文档核验具体语法和执行环境。
- 路径变量：`${CLAUDE_SKILL_DIR}` 是 skill 目录，`${CLAUDE_PROJECT_DIR}` 是项目根，`${CLAUDE_PLUGIN_ROOT}` 是插件安装目录。变量在插件 skill、command、agent 的内容里被替换，经 Read 读到的 reference 不替换，需要变量替换的命令行写在会被替换的位置。
- 每个版本有自己的缓存目录，插件更新后安装路径会变；状态不写进插件安装目录。

不要把“文件存在”当作“资源已加载”，也不要把 reference 被读取当作完整 Skill 运行验证。

## 6. 加载与生命周期

审查时分别记录：

1. **发现：**宿主是否能找到 Skill 及其元数据？
2. **匹配/调用：**用户能否显式调用，模型是否能根据描述选择？
3. **加载：**主文件是否进入当前上下文？
4. **资源访问：**references、scripts、assets 是否按预期访问？
5. **执行：**脚本、动态命令或分叉上下文是否实际运行？
6. **结果：**输出是否满足任务要求？

不要将静态解析、列表可见、主文件加载和任务成功合并成一个“已验证”结论。Skill 内容在会话中的保留和压缩行为也应按当前官方文档确认。

版本敏感加载事实（v2.1.x 观察，按目标版本复核）：

- 调用后正文作为单条消息留在会话中，不重读文件；skill 写常设指令，不写一次性步骤。
- 自动压缩后重挂最近调用的 skill，每个保留前 5,000 tokens，合计 25,000 预算，最近优先；skill 过大时较早的调用会被裁掉。
- frontmatter 解析失败时静默降级：正文照常加载、元数据为空，`/名字` 仍可调用，但模型没有 description 可匹配、永不自动触发；`--debug` 可见解析错误。

## 7. 版本与兼容性记录

对关键平台行为记录：

- 目标 Claude Code 版本和安装方式；
- 官方文档 URL 与核验日期；
- 使用的字段、功能和最低版本要求（若文档有明确说明）；
- 实际测试的操作系统、shell、工作目录和运行模式；
- 未测试的组合及已知限制。

不要假设字段、占位符、Hook 类型或执行模式在所有版本和宿主中存在。未测试的兼容组合标记为未知，不填假想成功。

## 8. 常见排障顺序

1. 确认 Skill 目录和 `SKILL.md` 文件位置符合目标安装方式。
2. 检查 frontmatter 是否从文件第一行开始、YAML 是否可解析、字段名和值是否正确。
3. 检查目录名、frontmatter `name`、插件命名空间和实际命令是否一致。
4. 检查 description 是否具体、是否与相邻 Skills 竞争。
5. 检查调用控制是否符合预期：菜单可见性与模型调用权限分别验证。
6. 检查主文件长度、核心规则位置和 reference 路由。
7. 逐个检查资源路径、脚本依赖、执行权限和运行环境。
8. 使用目标版本实际调用 Skill，查看调试日志或平台诊断信息，确认加载与执行阶段。

## 9. 官方资料

- Claude Code Skills：<https://code.claude.com/docs/en/skills>
- Claude Code Hooks：<https://code.claude.com/docs/en/hooks>
- Claude Code Subagents：<https://code.claude.com/docs/en/sub-agents>
- Agent Skills 标准：<https://agentskills.io/>
