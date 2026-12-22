# 插件端到端开发工作流与官方能力映射

本 Reference 是 Better Plugin 的工作流 Owner，定义 Design、Implement、Audit、Refactor、Release 五种模式的阶段、官方 plugin-dev 能力调用、Better 专业能力装配、门禁和交付契约。插件产品边界见 `plugin-ecosystem-architecture.md`；插件依赖和生命周期见 `plugin-dependency-and-lifecycle.md`。

## 1. 架构原则

Better Plugin 是唯一工作流集成 Owner。官方 plugin-dev 是 Claude Code 平台专业知识与开发能力上游；Better Harness 是跨组件 Harness 架构和编排 Owner；Better Harness 内的 better-skill / better-agent / better-hook / better-writing 是团队专业标准 Owner。

不要把三者串成 `better-plugin → better-harness → plugin-dev`。Better Plugin 直接依赖 Better Harness 和官方 plugin-dev；Better Harness 不依赖 plugin-dev。工作流根据任务直接装配所需能力。

## 2. 官方 plugin-dev 资产映射

上游：Marketplace `claude-plugins-official`，插件 `plugin-dev`。实施基线核验版本为 `0.1.2`，来源为 Anthropic 官方仓库 `anthropics/claude-plugins-official/plugins/plugin-dev`。上游版本变化时重新核对资产和触发条件。

| 官方资产 | 上游职责 | Better Plugin 中的使用阶段 |
| --- | --- | --- |
| `plugin-structure` Skill | 插件目录、Manifest、组件发现与结构模式 | 所有创建/修改插件任务的基础平台方法 |
| `skill-development` Skill | Skill 结构、触发、渐进披露与资源组织 | Skill 组件实现 |
| `agent-development` Skill | Agent 文件、角色、权限、触发和生成方法 | Agent 组件实现 |
| `hook-development` Skill | Hook 事件、输入输出、配置、安全和测试 | Hook 组件实现 |
| `command-development` Skill | Slash Command 格式、参数、权限和组织 | Command 组件实现 |
| `mcp-integration` Skill | MCP Server 配置、连接和认证 | MCP 集成 |
| `plugin-settings` Skill | 插件设置与本地状态文件模式 | 插件配置与持久设置 |
| `agent-creator` Agent | 辅助创建 Agent | Agent 新建或实质修改 |
| `skill-reviewer` Agent | 独立审查 Skill | Skill 新建或实质修改后 |
| `plugin-validator` Agent | 插件结构和规范验证 | 实现完成、审查和发布前 |
| `create-plugin` Command | 官方八阶段通用创建流程 | 作为 Better Command 的上游流程参考，不作为并行入口 |
| Examples / Scripts | 工作示例与确定性验证工具 | 仅在任务涉及对应能力时使用 |

官方七个 Skill 必须按需显式加载；不得将其全文复制到 Better Reference。官方 Agent 由上游维护，Better Plugin 不复制其实现。

## 3. 入口与模式

### 3.1 统一入口

- Skill：`/better-plugin:better-plugin`，支持所有五种模式。
- Command：`/better-plugin:create-plugin <需求描述>`，负责新插件从发现到验证和文档交付的固定工作流。
- 官方 `/plugin-dev:create-plugin` 不与 Better Command 嵌套执行，避免两个编排 Owner 竞争。其阶段设计、官方 Skills、Agents、Examples 和 Validator 能力由 Better Command 选择性复用。

不为 Design、Audit、Refactor、Release 机械创建独立 Command；这些模式由主 Skill 直接路由。只有出现独立用户任务、独立权限边界和稳定重复流程时才新增入口。

### 3.2 模式分工

| 模式 | 主要产物 | 默认写入策略 |
| --- | --- | --- |
| Design | 插件设计、组件清单、依赖图、验证计划 | 只读分析；用户要求时输出方案文件 |
| Implement | 可运行插件及验证证据 | 明确目标和授权后写入 |
| Audit | 有证据的问题、根因、风险和修复建议 | 只读 |
| Refactor | 迁移映射、分批变更、兼容与回滚证据 | 按授权写入 |
| Release | 版本、依赖、安装、加载、行为和兼容验收 | 默认不发布 |

## 4. 官方与 Better 专业能力装配矩阵

| 工作对象 | 官方必需能力 | Better 团队能力 | 其他条件 |
| --- | --- | --- | --- |
| 插件目录、Manifest、自动发现 | `plugin-dev:plugin-structure` | `better-plugin` | 跨组件时调用 Better Harness |
| Skill | `plugin-dev:plugin-structure`、`plugin-dev:skill-development` | `better-harness:better-skill` | 评审调用 `plugin-dev:skill-reviewer` |
| Agent | `plugin-dev:plugin-structure`、`plugin-dev:agent-development` | `better-harness:better-agent` | 创建时调用 `plugin-dev:agent-creator` |
| Hook | `plugin-dev:plugin-structure`、`plugin-dev:hook-development` | `better-harness:better-hook` | 按风险验证事件和失败语义 |
| Command | `plugin-dev:plugin-structure`、`plugin-dev:command-development` | Better Harness 编排标准 | 新建固定工作流入口时审查权限和阶段门禁 |
| MCP | `plugin-dev:plugin-structure`、`plugin-dev:mcp-integration` | Better Plugin 依赖与安全治理 | 认证和权限必须明确 |
| Plugin Settings | `plugin-dev:plugin-settings`、必要时 `plugin-structure` | Better Plugin 生命周期治理 | 本地数据和敏感配置不得提交 |
| Bundle / Marketplace / 依赖 | `plugin-dev:plugin-structure` | Better Plugin | 以目标宿主官方依赖文档为准 |
| 全插件验证 | `plugin-dev:plugin-validator` | Better Plugin 架构审查 | 真实宿主行为仍需单独测试 |

任务只加载命中行的能力，不全量加载七个 Skills。对同一组件，官方 Skill 和 Better 专业 Skill 都是必需的互补方法，不允许用一个替代另一个。

## 5. Better Harness 介入条件

Better Plugin 的硬依赖确保 Harness 能力可用，但不代表每个任务都要全量加载 Better Harness。

出现以下任一情况时显式调用 `better-harness:better-harness`：

- 多个 Skill / Agent / Hook / Command 之间存在调用或交接；
- 需要决定组件选择、加载顺序、并行、预加载或状态管理；
- 存在多执行者、多个产物或冲突裁决；
- 需要跨组件 L2 协作评审或 L3 整体验收；
- 需要设计复杂任务的入口、门禁、失败恢复和集成 Owner。

简单单组件修改只加载该组件的官方与 Better 专业 Skill，不为形式完整而增加 Harness 流程。

## 6. 五种模式的执行阶段

### 6.1 Design

1. 定义用户目标、目标用户、成功结果和非目标。
2. 判断能力是否需要独立 Plugin；对比项目内资产、单 Skill 和现有插件扩展方案。
3. 确定插件边界、唯一 Owner、生命周期和分发价值。
4. 始终加载官方 `plugin-dev:plugin-structure` 核对平台结构和 Manifest。
5. 建立组件清单；按类型加载官方 Skill 和 Better 专业 Skill。
6. 多组件协作时调用 Better Harness，形成加载、执行、交接和验收方案。
7. 设计依赖分类、Bundle、Marketplace、版本和缺失处理。
8. 定义验证、兼容、迁移和发布计划。

完成判据：边界、非目标、组件归属、依赖图、平台依据、风险和验收标准均明确。未核实的平台事实标记 UNKNOWN。

### 6.2 Implement

1. 确认设计基线、目标仓库、分支、提交、目标路径和写入授权。
2. 盘点现有文件和消费者；不覆盖未知资产。
3. 加载官方 `plugin-dev:plugin-structure`。
4. 按组件类型加载官方 Skill 与对应 Better 专业 Skill。
5. 对多组件任务调用 Better Harness，明确阶段和唯一集成 Owner。
6. 先实现 Manifest / 目录骨架，再按依赖顺序实现组件。
7. 新建或实质修改 Agent 时按需调用 `plugin-dev:agent-creator`；Skill 质量复核时调用 `plugin-dev:skill-reviewer`。
8. 执行静态检查、官方 Validator、组件专项验证和真实宿主测试。
9. 对照设计逐项验收，修复失败项并记录未验证事项。
10. 更新 README、版本、迁移和交付说明。

完成判据：实现与设计一致；官方与 Better 方法均已装配；静态和适用行为验证有证据；未完成项和风险公开。

### 6.3 Audit

1. 固定仓库快照、范围、宿主版本和审查授权。
2. 读取 README、Manifest、Marketplace、全部组件、References、Scripts、Tests 和 CI。
3. 按审查范围加载官方平台 Skill；不以团队旧文档替代官方事实。
4. 审查产品边界、Owner、依赖、组件声明和生命周期。
5. 多组件目标按 Better Harness L2/L3 方法建立端到端链路。
6. 调用官方 `plugin-dev:plugin-validator`；Skill 变化时可调用 `plugin-dev:skill-reviewer`。
7. 按需调用 `plugin-architecture-reviewer` 独立复核。
8. 输出问题 ID、优先级、路径、原始证据、影响、根因、修复建议和 UNKNOWN。

默认只读。静态校验通过不代表加载或行为通过。

### 6.4 Refactor

1. 建立现状资产、消费者、依赖和版本基线。
2. 明确目标架构及能力迁移映射。
3. 检查官方平台能力变化和 Better Owner 迁移。
4. 设计分批迁移、兼容窗口、回滚和验证。
5. 先迁移权威 Owner，再迁移消费者和入口。
6. 每批完成静态、依赖、安装、加载和行为验证。
7. 前后执行架构复核，确认无死链、重复 Owner、循环依赖和丢失能力。

未获授权不得删除、发布或做不可逆迁移。

### 6.5 Release

1. 核对版本、Manifest、Marketplace 条目和依赖。
2. 核对官方 plugin-dev 与目标宿主兼容性。
3. 运行 `claude plugin validate` 和官方 Validator。
4. 在隔离环境验证依赖解析、安装和组件发现。
5. 验证 Skills、Agents、Commands、Hooks 和 MCP 的代表性行为。
6. 验证升级、回滚、禁用和卸载影响。
7. 核对发布说明、迁移说明、版本标签和 Marketplace 可发现性。
8. 形成发布验收；只有用户明确授权才执行实际发布。

## 7. Command 设计契约

`commands/create-plugin.md` 是新插件创建的唯一固定工作流入口。它吸收官方创建 Command 的八阶段主线：Discovery、Component Planning、Detailed Design、Structure Creation、Component Implementation、Validation、Testing、Documentation，并增加 Better 插件边界、依赖治理、Harness 编排、专业评审和证据门禁。

Command 只维护本流程的阶段、执行顺序、输入输出、权限、门禁、委派和失败处理；不得复制官方组件实现规范或 Better 专业 Skill 内容。组件平台规范由官方 Skill 提供，团队组件质量由对应 Better Skill 提供。

Command 必须识别用户自然语言参数；缺少关键输入时只追问必要问题。默认不覆盖现有文件、不安装到用户环境、不发布、不推送。跨阶段必须保持同一目标仓库和 revision 基线；基线变化时刷新受影响证据。

## 8. Agent 设计契约

Better Plugin 自有 Agent 仅保留 `plugin-architecture-reviewer`，负责独立只读审查插件产品架构和生命周期。它不实现插件、不写文件、不替代官方 Validator，也不替代 Better Harness 的协作架构审查。

官方三个 Agent 由官方 plugin-dev 维护，按组件类型和审查阶段调用。不得复制为 Better Plugin 的同名 Agent。

## 9. 交付契约与状态

每个模式都要报告：

- 目标、模式、仓库、分支、提交和覆盖范围；
- 使用的官方 Skill、Better Skill 和 Agent（区分实际加载与仅提及）；
- 变更路径或审查范围；
- 阶段状态与验证命令、退出码、宿主版本和证据；
- 未验证事项、UNKNOWN、阻塞和恢复条件；
- 下一步和需要用户决策的事项。

状态使用 PASS、FAIL、BLOCKED、SKIP。必需能力缺失、官方 Skill 无法加载或依赖不可用时，对受影响阶段标记 BLOCKED；不得用旧记忆替代上游知识，也不得静默降级。

插件 README 内容契约：

- 回答是什么、解决什么问题、给谁用、前置条件、怎么装、怎么开始、有哪些限制、去哪查配置和排障。
- 组件列表和目录、manifest 保持一致；不复制全部 skill 内容，用引用指路。
- 命令、路径、组件与能力承诺和仓库现状一致。
- 写清权限、外部依赖、副作用和限制。

迁移说明内容契约：

- 写清原资产和新资产各管什么、内容是保留 / 合并 / 拆分 / 替代 / 退役、原有知识去向、用户要做的兼容动作，以及没迁的内容和理由；不能把文件迁过去当成知识完整保留。

交付总结内容契约：

- 列实际改动的文件或功能、验证命令和真实结果，区分计划执行、已修改和已验证；没跑测试直接说明。

## 10. 官方上游变更治理

每次 Better Plugin 发布前核对官方 Marketplace 条目、plugin.json 版本、七个 Skill 名称和触发条件、三个 Agent、创建 Command、示例与验证脚本。记录核验日期、上游 commit、版本、影响和回归结果。

官方更新不意味着 Better 标准自动更新。先识别平台行为变化，再判断 Better 工作流是否需要调整；不要把官方全文复制到本地作为缓存。

## 11. 验收清单

- [ ] 五种模式有清晰输入、执行、产物、门禁和失败路径。
- [ ] 创建流程由 Better Command 唯一编排，不嵌套官方创建 Command。
- [ ] 涉及的平台能力已显式加载对应官方 Skill。
- [ ] 涉及的组件已装配 Better 专业标准。
- [ ] 复杂多组件任务由 Better Harness 负责编排。
- [ ] 官方 Agent 与 Better 自有 Agent 的职责不重复。
- [ ] 官方 Validator 与团队架构审查分别执行。
- [ ] 依赖缺失时阻断，不静默降级。
- [ ] 静态、安装、发现、加载、行为和升级证据分开。
- [ ] 未验证事项标记 UNKNOWN，交付结论与证据一致。
