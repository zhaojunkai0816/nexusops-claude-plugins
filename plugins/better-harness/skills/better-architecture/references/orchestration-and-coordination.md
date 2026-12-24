# Harness 组合、加载与协作编排

设计或审查跨组件协作时读本参考：能力装配、Skill 组合、执行顺序、并行、Agent 委派与预载、交接、状态、门禁、失败恢复、权限与上下文成本。

## 目录

- Owner 与依赖关系
- 能力装配（设计层 + 规范层）
- 多 Skill 组合策略
- 组合与执行模式
- 专业 Skill 协作契约
- Agent 委派、加载与并行
- Command 作为入口的设计
- 上下文、权限与成本
- 失败恢复与协作验收

## Owner 与依赖关系

每项专业事实、规则、方法和契约只有一个权威 Owner。编排者负责选择、装配、安排顺序、整合结果和验收。专家 Skill 负责本领域判断，不争夺整个任务控制权。

| 关系 | 含义 | 关键约束 |
| --- | --- | --- |
| 知识引用 | 读取另一 Owner 的标准或方法 | 不等于已加载、调用或安装依赖 |
| 能力装配 | 任务需要专家方法参与 | 由编排 Owner 决定条件、顺序与结果整合 |
| 运行时调用或委派 | 一个执行单元实际调用另一个能力 | 明确调用机制、输入输出、权限与失败语义 |
| 预加载 | Agent 启动时注入指定 Skill | 是加载声明，不自动证明执行 |
| 执行依赖 | 下游工作必须等待上游产物 | 明确依赖项与阻塞条件 |

引用方向原则上单向：入口或编排者装配专业 Skill。专业 Skill 不任意互相路由，也不反向依赖消费它的入口。Agent 可在启动后用 Skill 工具加载执行所需 Skill。只有编排角色才可派发工作单元。Hook 可调用确定性处理器，但不得成为用户任务工作流的隐式调度器。

## 能力装配（设计层 + 规范层）

Better Harness 负责组织任务与质量标准，官方 `plugin-dev` 负责 Claude Code 平台事实。两者是上下层关系，不是并列标准：

```text
设计层：better-architecture / better-skill / better-agent / better-hook / better-writing
规范层：官方 plugin-dev Skills / Agents / 平台文档
执行层：Commands → 主会话 → Agents → 工具 / Scripts
```

### 装配矩阵

| 任务或组件 | 设计层 | 官方规范层 | 备注 |
| --- | --- | --- | --- |
| 插件结构、Manifest、组件发现、目录 | `better-harness:better-architecture`（Harness 结构部分） | `plugin-dev:plugin-structure` | 平台结构事实由官方规范层提供 |
| Skill 设计、实现、审查 | `better-harness:better-skill` | `plugin-dev:skill-development`、`plugin-dev:plugin-structure`（涉及结构时） | 新建或实质修改可按需调用 `plugin-dev:skill-reviewer` |
| Agent 设计、实现、审查 | `better-harness:better-agent` | `plugin-dev:agent-development`、`plugin-dev:plugin-structure`（涉及结构时） | 新建可按需调用 `plugin-dev:agent-creator` |
| Hook 设计、实现、审查 | `better-harness:better-hook` | `plugin-dev:hook-development`、`plugin-dev:plugin-structure`（涉及结构时） | Hook 验证可按需使用官方脚本 |
| Command 设计、实现、审查 | `better-harness:better-architecture`（编排设计） | `plugin-dev:command-development`、`plugin-dev:plugin-structure` | 主会话负责写 Command |
| MCP 集成 | `better-harness:better-architecture` 做协作与权限判断 | `plugin-dev:mcp-integration` | 按实际涉及启用 |
| 插件设置 | 按任务 | `plugin-dev:plugin-settings` | 配置载体归团队规则 |
| 资产写作 | `better-harness:better-writing` | 对应组件官方规范 | 只判写作与改写质量、组织与行为契约，不承担组件设计 |
| 插件平台验证 | 整体架构验收 | `plugin-validator`、`claude plugin validate` | 静态验证与运行时验证分层 |

### 装配算法

1. **任务识别**：确认目标、组件类型、任务意图（设计、审查、优化）、授权范围。
2. **确定能力清单**：列出本次涉及的组件类型与专业域。
3. **配对装配**：每种组件同时取设计层 Skill 与官方规范层 Skill。不要把两份知识合并复制到同一文件。
4. **可用性检查**：调用前确认 `plugin-dev:*` 可用。必需能力缺失时停止并说明缺失能力。仅辅助增强的缺失则记录并降级，不得把设计层规范冒充官方平台规范。
5. **分层加载**：
   - 主会话先加载 `better-harness:better-architecture`。
   - 设计阶段加载对应设计层与必要的规范层 Skill。
   - 实施阶段由专业实施 Agent 用 Skill 工具加载设计层与规范层 Skill。
   - 不一次性加载全部 Skill，也不为形式完整加载无关组件知识。
6. **集成与验证**：主会话整合组件，检查调用关系、消费者与接线。平台检查由官方工具或 Agent 执行。

### 权威与冲突

- 平台能否支持、字段是否合法、事件与退出码语义：以官方规范层或当前版本文档为准。
- 组件职责如何划分、质量达标线、团队要求：以设计层为准。
- 同一设计决策出现分歧：主会话按职责与证据裁决。团队规范不能覆盖平台约束。
- 平台基线以官方规范层与当前版本文档为准。团队在目标版本上的实测校正由对应专业 Skill 的 reference 维护，标注目标版本与复核日期，不在多处复制。

### 不嵌套官方创建流程

官方 `plugin-dev:create-plugin` 是端到端创建编排入口。Better Harness 不调用完整的官方 `create-plugin`，避免两个主控重复 Discovery、设计与实施。它复用官方的专业 Skill、Reviewer Agent 与验证脚本。

## 多 Skill 组合策略

选择最轻且可验证的方式，优先级如下：

1. **用户显式调用**：用户清楚知道需要哪些能力，或操作必须由用户主动启动时。
2. **单一编排入口**：用户只描述目标，由入口 Command 识别所需专家、按条件装配并整合结果。
3. **Agent 运行时加载**：某个隔离执行单元需要稳定的一组专业知识时，在 Agent 正文第 1 步用 Skill 工具加载所需 Skill。宿主支持的 `skills:` 字段只作可选补充，不作为必需前提。
4. **并行 Subagent**：只有工作可独立、输入边界清楚、写入冲突可控且结果可分别验收时并行。
5. **Skill stacking**：仅作为用户熟悉能力时的快捷方式，不作为复杂工作流的唯一编排机制。

Claude Code 终端交互模式支持一条消息叠加多个用户可调用 Skill，但展开数量与适用条件有限。`-p` 与 Agent SDK 行为不同。复杂任务不能假设多个 Skill 同时加载就自动形成有序流程。多 Skill 同处一个上下文只代表知识可用，不代表执行顺序、责任归属或结果已整合。

## 组合与执行模式

| 模式 | 结构 | 适用条件 |
| --- | --- | --- |
| 单入口单执行者 | 一个入口组织并完成任务 | 单一主要产物、低协作复杂度 |
| 顺序流水线 | 阶段按依赖顺序交付产物 | 后续步骤依赖上游结果 |
| 并行 fan-out 与 fan-in | 多个独立 Worker 并行，入口汇总 | 工作可分割、输入稳定、结果可独立验收 |
| 专家咨询 | 主会话装配多个专业 Skill，统一综合 | 多领域判断但不需要独立执行上下文 |
| 隔离执行 | Agent 加载专业 Skill 后执行 | 权限、上下文隔离或并行收益明确 |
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

## Agent 委派、加载与并行

### 平台事实

- 子代理拥有独立上下文，不继承主会话已加载的 Skill 或对话历史。
- 子代理可用 Skill 工具在运行时加载 Skill。宿主另支持 `skills:` 字段预加载 Skill 全文（上限 32 个，`disable-model-invocation: true` 的 Skill 不能被预载）。
- 本插件当前统一采用正文运行时加载（第 1 步「加载 `插件:skill`」），不依赖 `skills:` 字段。后续实施如要改用预载，先确认宿主行为并以证据为准。
- 插件 Agent 支持 `skills`、`tools`、`disallowedTools`、`model`、`effort`、`maxTurns`、`memory`、`background`、`omitClaudeMd`、`isolation` 等字段。`permissionMode`、`hooks`、`mcpServers`、`initialPrompt` 在插件 Agent 中被忽略。

### 角色分工

- 分析：`better-harness:harness-analyst`，只读。按任务范围或策略可启动多个实例。
- 实施：`better-harness:skill-implementer`、`better-harness:agent-implementer`、`better-harness:hook-implementer`。按组件专业域加载设计层与规范层 Skill。
- 评审：`better-harness:harness-architecture-reviewer`（设计门禁与重大变更复核）、`better-harness:component-reviewer`（实施后组件质量）、`better-harness:writing-reviewer`（跨文件写作）。
- Command、Manifest 与跨组件接线由主会话统一负责，不拆给专门实施 Agent。

### 委派规则

- 委派写清：目标、输入路径与范围、输出契约、完成判据、停止条件、允许改动范围。
- 评审类与只读任务允许改动范围为空。只读角色工具面不得包含写工具。
- 不同 Agent 不得同时拥有同一文件写入权。有依赖的任务串行，独立任务可并行。
- 主会话必须读取关键文件并核验实际变更，不采信 Agent 自报完成。
- 评审者不得与实施者共享同一自我验收上下文。

### 并行与成本

- 按可独立验收的工作单元分片。不按阶段机械启动固定 Agent 集合。
- 并行前确认输入稳定、输出可合并、无共享写入冲突。
- 控制并发实例数量。同一分析目标不重复派发多个做同一件事的实例。
- 主会话保留关键证据的阅读与最终判断，不把全局决策外包给单个 Agent。

## Command 作为入口的设计

- 查询型：参数理解、取证、结论、下一步。不套多阶段门控。
- 动作型：前置检查、执行、验证、回滚或停止条件。
- 编排型：阶段、执行者、输入、产物、完成判据、失败去向与收尾契约。

Command 设计规则：

- 只有确实需要多阶段门控、委派或固定交付时才创建 Command。已有双角色 Skill 可直接人工调用时，不再套一层薄转发 Command。
- 用户入口按任务意图组织，不按组件类型或内部阶段组织。
- 正文只写任务意图、范围判定、授权、增量阶段、特殊门禁与交付，不重复通用流程协议。
- 参数以用户自然语言为主，缺关键输入才追问。不可逆、敏感或超范围动作必须停下确认。
- 派发 Agent 时明确六项交接。状态统一表达 `PASS`、`FAIL`、`BLOCKED`、`SKIP`。
- 收尾给出可直接使用的下一步命令或确认点。

## 上下文、权限与成本

- 不以文件行数推断 token 成本。区分常驻描述、已加载 Skill 正文、Agent 上下文、工具输出与运行时资源。
- 优先使用宿主诊断与真实会话数据。无法测量时标记 `UNKNOWN`，不编造估算。
- 子代理只获得完成任务所需的最小上下文与权限。加载知识不等于授予工具权限。
- 写入共享工作区前划分文件所有权或串行化。并行 Worker 不得无协调地改同一文件。
- 不把秘密写入交接内容、报告或日志。副作用与外部调用必须在执行前说明。
- 主会话负责跨组件综合。Worker 交付证据与产物路径。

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
