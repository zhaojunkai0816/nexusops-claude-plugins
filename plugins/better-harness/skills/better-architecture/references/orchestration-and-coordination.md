# Harness 组合、加载与协作编排

设计或审查跨组件协作时读本参考：能力装配、Skill 组合、执行顺序、并行、交接、状态、门禁、失败恢复、权限与上下文成本。

## 目录

- Owner 与依赖关系
- 能力装配（设计层 + 规范层）
- 多 Skill 组合策略
- 组合与执行模式
- 专业 Skill 协作契约
- 运行时执行与隔离
- 上下文、权限与成本
- 失败恢复与协作验收

## Owner 与依赖关系

每项专业事实、规则、方法和契约只有一个权威 Owner。编排者负责选择、装配、安排顺序、整合结果和验收。专家 Skill 负责本领域判断，不争夺整个任务控制权。

| 关系 | 含义 | 关键约束 |
| --- | --- | --- |
| 知识引用 | 读取另一 Owner 的标准或方法 | 不等于已加载、调用或安装依赖 |
| 能力装配 | 任务需要专家方法参与 | 由编排 Owner 决定条件、顺序与结果整合 |
| 运行时调用或交接 | 一个执行单元实际加载或交接给另一个能力 | 明确加载或交接方式、输入输出、权限与失败语义 |
| 预加载 | Agent 启动时注入指定 Skill | 是加载声明，不自动证明执行 |
| 执行依赖 | 下游工作必须等待上游产物 | 明确依赖项与阻塞条件 |

引用与调用方向以职责清楚为准：

- Command 编排 Skill 与 Agent；Skill 可按需加载同插件或其他已声明依赖插件的 Skill；Agent 启动后可加载执行所需 Skill。
- 允许 Skill→Skill 显式交接。交接写明输入、输出、已完成阶段和下一能力的职责，避免重复提问与重复工作。
- Skill 不调用 Command：Command 是用户触发的入口，模型无法用工具调用；需要用户执行时给出明确命令提示。
- 避免循环依赖、多层嵌套委派和用隐式文字提及冒充加载。Hook 可调用确定性处理器，但不得成为用户任务工作流的隐式调度器。

## 能力装配（设计层 + 规范层）

Better Harness 负责组织任务与质量标准，官方 `plugin-dev` 负责 Claude Code 平台事实。两者是上下层关系，不是并列标准：

```text
设计层：better-architecture / better-skill / better-agent / better-hook / better-command / better-agent-md / better-rule
规范层：官方 plugin-dev Skills / Agents / 平台文档（AGENTS.md / rules 无对应官方 Skill）
执行层：Commands → 主会话 → 目标插件组件 / Scripts
```

### 装配矩阵

| 任务或组件 | 设计层 | 官方规范层 | 备注 |
| --- | --- | --- | --- |
| 插件结构、Manifest、组件发现、目录 | `better-harness:better-architecture`（Harness 结构部分） | `plugin-dev:plugin-structure` | 平台结构事实由官方规范层提供 |
| Skill 设计、实现、审查 | `better-harness:better-skill` | `plugin-dev:skill-development`、`plugin-dev:plugin-structure`（涉及结构时） | 新建或实质修改可按需调用 `plugin-dev:skill-reviewer` |
| Agent 设计、实现、审查 | `better-harness:better-agent` | `plugin-dev:agent-development`、`plugin-dev:plugin-structure`（涉及结构时） | 新建可按需调用 `plugin-dev:agent-creator` |
| Hook 设计、实现、审查 | `better-harness:better-hook` | `plugin-dev:hook-development`、`plugin-dev:plugin-structure`（涉及结构时） | Hook 验证可按需使用官方脚本 |
| Command 设计、实现、审查 | `better-harness:better-command` | `plugin-dev:command-development`、`plugin-dev:plugin-structure` | 编排跨组件流程仍由 `better-harness:better-architecture` 判断 |
| AGENTS.md 设计、审查 | `better-harness:better-agent-md` | 无对应 `plugin-dev` Skill | 宿主发现/加载以目标宿主文档、源码或实测为准 |
| `.claude/rules` 规则设计、审查 | `better-harness:better-rule` | 无对应 `plugin-dev` Skill | 同上；Codex `.rules` 与自然语言规则不同 |
| MCP 集成 | `better-harness:better-architecture` 做协作与权限判断 | `plugin-dev:mcp-integration` | 按实际涉及启用 |
| 插件设置 | 按任务 | `plugin-dev:plugin-settings` | 配置载体归团队规则 |
| 资产写作 | 通用表达与改写用 `better-harness:better-writing`；资产专属写法在对应组件 Skill | 对应组件官方规范 | 每个组件 Skill 自包含设计、写作与审查；通用写作由 better-writing 维护 |
| 插件平台验证 | 整体架构验收 | `plugin-validator`、`claude plugin validate` | 静态验证与运行时验证分层 |

### 装配算法

1. **任务识别**：确认目标、组件类型、任务意图（设计、审查、优化）、授权范围。
2. **确定能力清单**：列出本次涉及的组件类型与专业域。
3. **配对装配**：每种组件同时取设计层 Skill 与官方规范层 Skill。不要把两份知识合并复制到同一文件；无对应官方规范层时以宿主证据补足。
4. **可用性检查**：调用前确认 `plugin-dev:*` 可用。必需能力缺失时停止并说明缺失能力。仅辅助增强的缺失则记录并降级，不得把设计层规范冒充官方平台规范。
5. **分层加载**：
   - 先完成范围判定，不预加载设计层。
   - 单组件：只加载对应组件设计层与规范层 Skill，不加载 `better-harness:better-architecture`。
   - 多组件、整套 Harness、Manifest / 插件结构或跨组件协作：加载 `better-harness:better-architecture` 及其 Reference。
   - 设计阶段加载对应设计层与必要的规范层 Skill。
   - 不一次性加载全部 Skill，也不为形式完整加载无关组件知识。
6. **集成与验证**：主会话整合组件，检查调用关系、消费者与接线。平台检查由官方工具或目标仓库自身命令执行。

### 权威与冲突

- 平台能否支持、字段是否合法、事件与退出码语义：以官方规范层或目标版本文档为准。
- 组件职责如何划分、质量达标线、团队要求：以设计层为准。
- 同一设计决策出现分歧：主会话按职责与证据裁决。团队规范不能覆盖平台约束。
- 平台基线以官方规范层与当前版本文档为准。团队在目标版本上的实测校正由对应专业 Skill 的 reference 维护，标注目标版本与复核日期，不在多处复制。

### 不嵌套官方创建流程

官方 `plugin-dev:create-plugin` 是端到端创建编排入口。Better Harness 不调用完整的官方 `create-plugin`，避免两个主控重复 Discovery、设计与实施。它复用官方的专业 Skill、Reviewer Agent 与验证脚本。

## 多 Skill 组合策略

选择最轻且可验证的方式，优先级如下：

1. **用户显式调用**：用户清楚知道需要哪些能力，或操作必须由用户主动启动时。
2. **Skill 内交接**：Skill 完成本阶段后按名称加载下一个 Skill（同插件或已声明的依赖插件），交接时重述已确认结论与约束。
3. **单一编排入口**：用户只描述目标，由入口 Command 识别所需专家、按条件装配并整合结果。
4. **Skill stacking**：用户熟悉能力时的快捷方式；复杂多步任务仍需显式编排（Skill 正文或 Command）定义顺序与交接。

Claude Code 终端交互模式支持一条消息叠加多个用户可调用 Skill，但展开数量与适用条件有限。`-p` 与 Agent SDK 行为不同。复杂任务不能假设多个 Skill 同时加载就自动形成有序流程。多 Skill 同处一个上下文只代表知识可用，不代表执行顺序、责任归属或结果已整合。

## 组合与执行模式

| 模式 | 结构 | 适用条件 |
| --- | --- | --- |
| 单入口单执行者 | 一个入口组织并完成任务 | 单一主要产物、低协作复杂度 |
| 顺序流水线 | 阶段按依赖顺序交付产物 | 后续步骤依赖上游结果 |
| 并行只读分析与汇总 | 多个只读探索并行，由主会话汇总 | 工作可分割、输入稳定、结果可独立验收 |
| 专家咨询 | 主会话装配多个专业 Skill，统一综合 | 多领域判断但不需要独立执行上下文 |
| Skill 交接 | 当前 Skill 完成本阶段后加载下一个 Skill | 阶段边界清楚、上游产物可摘要交接 |
| 事件自动化 | Hook 响应生命周期事件，调用确定性脚本 | 必须在事件发生时自动处理 |

不要为了并行而并行。并行前确认共享文件、状态和副作用不会冲突。主会话或明确的 integration owner 负责冲突裁决与最终验收。

## 专业 Skill 协作契约

跨 Skill 组合时，每个参与者应能回答：

- **Ownership**：拥有哪类专业判断，哪些结论只有它负责。
- **Scope**：负责什么、不负责什么。
- **Inputs**：需要哪些上下文、文件、约束与上游结果。
- **Outputs**：交付什么结论、产物、证据与未决项。
- **Handoff**：如何交给编排者或下一个执行单元。
- **Conflict**：与其他 Owner 结论冲突时如何上报，不越权覆盖。

这些是协作契约的概念章节，不是 Claude Code frontmatter 字段。不要为每个 Skill 添加自定义元数据，除非宿主或团队工具确实消费它。

## 运行时执行与隔离

- 本插件不内置 Agent。分析和实施由主会话按 Skill 完成；目标插件需要 Agent 时由 `better-harness:better-agent` 设计。
- 如果宿主提供通用子代理能力，仅用于上下文隔离、只读并行探索或独立复核；它不是流程必需依赖，也不能把关键判断和最终验收外包。
- 使用隔离执行时，子代理拥有独立上下文，不继承主会话已加载的 Skill 或对话历史；它需要在运行时用 Skill 工具加载自己需要的 Skill。
- 只读任务不得授予写工具；写任务明确文件所有权，不同执行者不得同时改同一文件；有依赖的任务串行。
- 主会话必须读取关键文件并核验实际变更，不采信自报完成；评审者不得与实施者共享同一自我验收上下文。
- 并行只在输入稳定、输出可合并、无共享写入冲突时使用；控制并发数量，不重复派发同一件事。

## 上下文、权限与成本

- 不以文件行数推断 token 成本。区分常驻描述、已加载 Skill 正文、Agent 上下文、工具输出与运行时资源。
- 优先使用宿主诊断与真实会话数据。无法测量时标记 `UNKNOWN`，不编造估算。
- 子代理只获得完成任务所需的最小上下文与权限。加载知识不等于授予工具权限。
- 写入共享工作区前划分文件所有权或串行化。并行执行不得无协调地改同一文件。
- 不把秘密写入交接内容、报告或日志。副作用与外部调用必须在执行前说明。
- 主会话负责跨组件综合。执行者交付证据与产物路径。

## 失败恢复与协作验收

- 依赖缺失时区分必需与可选能力。必需能力缺失则 `BLOCKED`，条件能力缺失则说明降级。
- 上游产物失败时不得让下游继续消费残缺结果。
- 部分完成必须记录检查点、已完成产物、未完成工作与安全恢复条件。
- 重试前判断是否幂等，避免重复写入或外部副作用。

协作验收至少确认以下各项：

- Owner 唯一。
- 组合条件正确。
- 执行顺序与并行边界清楚。
- 输入输出契约完整。
- 状态与门禁可复验。
- 冲突与失败有恢复路径。
- 权限符合最小化。
- 最终结果由 integration owner 整合并验收。
