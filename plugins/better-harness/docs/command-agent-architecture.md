# Command 与 Agent 编排设计

- 状态：首批实现决策
- 适用范围：Better Harness 插件级工作流
- 基线：2026-12-21 的官方代码库样本与当前 dev 资产盘点
- 运行时状态：文件已定义；Claude Code 宿主发现、调用与权限边界仍待实测

## 1. 设计决策

Better Harness 采用“Command 主导编排、Skill 持有专业方法、Agent 承担必要的独立复核、Script 执行确定性检查”的结构。

Command 是用户主动发起完整任务的入口，不是 Skill 的转发包装。Skill 可以独立调用，也可以由 Command 按需装配。主会话负责任务状态、阶段门禁、证据整合和最终验收；不额外创建通用 Orchestrator Agent。

## 2. Command 划分

| Command | 用户任务 | 副作用等级 | 交付 |
| --- | --- | --- | --- |
| `/better-harness:harness-audit` | 对插件或项目 Harness 执行只读全面审计 | 只读；允许在目标 `.claude/reports/` 新建 Markdown 报告 | 资产/架构审计报告、证据、风险与整改建议 |
| `/better-harness:harness-optimize` | 根据审计结果设计并实施 Harness 优化 | 写入；每次实施必须确认目标分支、范围和授权 | 架构设计、分批变更、验证记录和实施报告 |

两者按风险和完成标准分离，而不是按内部阶段拆分。审计不能偷偷实施；优化不能跳过审计基线。简单组件问答和单项 Skill 任务仍直接使用 Skill，不进入重型 Command。

## 3. Agent 划分

| Agent | 独立价值 | 权限 | 方法装配 | 交付 |
| --- | --- | --- | --- | --- |
| `plugin-architecture-reviewer` | 大范围或高风险插件审查的独立只读第二视角 | Read / Grep / Glob | `better-harness:better-harness` | 架构复核意见 |
| `writing-reviewer` | 大范围表达审查的隔离执行 | Read / Grep / Glob | `better-harness:better-writing` | 写作审查意见 |

不新增通用编排 Agent，不为每个 Skill 配 Agent，不为每个 Command 阶段创建 Agent。Agent 仅返回独立证据和意见，主会话负责冲突处理、变更和最终验收。

## 4. 任务执行模型

```mermaid
flowchart TD
  U[用户目标与授权] --> C{任务入口}
  C --> A[/better-harness:harness-audit/]
  C --> O[/better-harness:harness-optimize/]
  A --> B[基线与资产盘点]
  B --> D[整体架构分析]
  D --> E[按需加载专业 Skill]
  E --> F{是否需要独立复核}
  F -->|是| R[plugin-architecture-reviewer]
  F -->|否| V[静态/运行时验证]
  R --> V
  V --> Q[主会话综合与验收]
  Q --> P[Markdown 审计报告]
  O --> A
  O --> T[目标架构与分批计划]
  T --> I[授权后实施]
  I --> X[每批验证与独立复核]
  X --> Z[实施报告]
```

## 5. 统一门禁

- **基线门禁：**目标、范围、分支/提交和授权明确；快照变化时刷新。
- **盘点门禁：**资产来源和覆盖范围明确；未检查不等于不存在。
- **分析门禁：**事实、推断和未知分离；每个问题有路径或证据。
- **专家门禁：**只加载命中问题域的 Skill；文字提及不等于调用。
- **委派门禁：**Agent 有独立目标、只读权限、明确输入和可验收输出。
- **实施门禁：**写入前确认分支、文件现状和 SHA；删除前完成知识迁移与消费者核对。
- **验证门禁：**静态、测试、宿主运行时证据分层记录；UNKNOWN 不得升级为 VERIFIED。
- **交付门禁：**主会话按用户目标验收；报告 Markdown 归档到目标项目 `.claude/reports/`，不覆盖已有文件。

## 6. 官方实践对照与架构决策

官方插件不是同一种模板。应比较其任务形态、知识复用、执行单元、状态与交付方式，而不是复制组件数量。

### 6.1 代表性样本

| 官方插件 | 静态结构 | 任务形态 | 主要设计取舍 |
| --- | --- | --- | --- |
| `feature-dev` | 1 Command、3 Agents、无 Skill | 一次完整的交互式功能开发 | 一个入口控制七阶段；探索、架构设计、代码审查是三种可复用的独立角色；阶段本身不各自成为 Command 或 Agent |
| `code-modernization` | 13 Commands、8 Agents、无 Skill，另有 Workflows、Scripts、Hooks、References | 长周期、跨会话、可分批、需审批和证明的遗留系统现代化 | Command 同时承担前门和可恢复的阶段入口；Agent 执行领域工作；Workflow 编排大规模并行/验证；产物文件承载跨会话状态；Hooks 提供进度和交互界面 |
| Better Harness（当前） | 2 Commands、6 Skills、2 Agents、6 Scripts；当前无 Hook/MCP 配置 | 插件级/项目级 Harness 的审计与受控优化，以及可独立调用的组件专业任务 | Command 控制风险不同的完整任务；Skill 持有可复用的专业方法；Agent 只提供可隔离的独立复核；Script 执行确定性检查 |

样本结构依据官方仓库当前文件树和 README；它们是实现观察，不是 Claude Code 平台强制配额。

### 6.2 Feature Dev 的可迁移经验

- 一个主 Command 可以完整承载多阶段任务，不必把阶段数映射为 Command 数。
- Agent 数量由独立工作视角决定：探索现有实现、提出架构、质量复核；而不是按七个阶段各建一个 Agent。
- 主会话先读取 Agent 指出的关键文件，再形成自己的理解；不能将 Agent 摘要当作完整代码库事实。
- 先澄清需求、再设计、获得批准后实施、最后独立复核，阶段门禁服务于用户决策而非形式化。
- 不配置 Skill 并不代表缺少架构：当专业方法只服务于这一个工作流时，Command 和 Agents 可以直接承载它。

### 6.3 Code Modernization 的可迁移经验

- 没有 Skill 是合理选择：现代化领域的任务方法可以由 Commands、Agents、Workflows 和 References 共同承载；Skill 不是插件结构的必选项。
- 多个 Command 并非单纯“入口过多”。该插件的阶段可独立启动、暂停、复核、恢复，并产生可由下一阶段消费的持久化产物；因此阶段级入口具有用户价值。
- Agent 扇出应由可分片的工作单元、明确预算、确定性交接、结果合并和独立复核支撑。不能只写“并行分析”就认为有编排能力。
- Workflow 负责确定的并行顺序、批次屏障、失败恢复和日志；Agent 负责单个专业判断；Script 负责分片、合并、比较等确定性工作。三者不是互相替代。
- 关键状态保存在文件产物中，使新会话和其他维护者可以继续；报告与证明基于当前证据重新计算，不盲目沿用历史 PASS。
- 人工审批放在高影响决策点，尤其是范围、规则确认、计划批准、差异接受和安全补丁应用。

### 6.4 对 Better Harness 当前数量的判断

**当前决策：保留 2 个 Command、6 个 Skill、2 个 Agent；本轮不增加、不删除组件。**

- **2 个 Command 合理。**`harness-audit` 是只读、可单独交付的完整审计；`harness-optimize` 有写入副作用，需要独立授权、分批实施和回退门禁。二者不是把同一工作流按阶段拆分，而是不同风险等级和完成标准的用户任务。简单专业任务仍可直接调用 Skill。
- **6 个 Skill 有职责依据。**`better-harness` 与 `better-project-harness` 对应不同审查对象；`better-skill`、`better-agent`、`better-hook` 是组件专业方法；`better-writing` 是跨资产且可独立使用的表达质量方法。后三类按需加载，不应每次全量装配。没有必要为了模仿 code-modernization 而移除 Skills。
- **2 个 Agent 目前够用。**`plugin-architecture-reviewer` 提供高风险架构的独立只读第二视角；`writing-reviewer` 在大规模文档审查时提供隔离执行。它们是可选复核角色，不是每个任务的固定步骤。当前没有证据证明需要额外的探索、实现或领域 Agent。
- **当前没有 Hook 是合理的。**插件的核心行为由用户主动发起，不需要为了组件对称而增加生命周期自动化。
- **6 个 Script 有确定性消费者。**它们不应该被改造成 Agent 或 Skill；语义决策也不能下沉成脚本启发式。

### 6.5 已识别的架构改进点

1. `harness-optimize` 的基线阶段原文要求“优先运行另一个 slash Command”。这会让跨 Command 的实际调用能力成为隐式前提。优化流程应复用同快照、同范围的有效审计报告；若没有，则在当前优化工作流内使用相同的审计方法完成基线，而不是假定可以嵌套调用另一个 Command。
2. 审计流程同时出现在 Command、整体 Skill 和审计 Reference 中，存在流程描述重复。后续应进一步明确：Command 只拥有阶段顺序、授权/停止门禁和交付控制；Skill 拥有架构判断标准；Reference 只深化专项方法。相同流程规则应只有一个权威定义。
3. 当前两个 Agent 都是复核角色，主会话承担探索、修改和综合。这是合理的单一结果负责人设计，但大规模任务的并行分析能力尚未通过宿主实测。只有出现真实的上下文瓶颈或独立工作域吞吐需求，才增加窄职责 Agent，并要求每个 Agent 有独立产物和验收标准。

### 6.6 组件准入规则

不设置“最佳 Command/Agent/Skill 数量”。每次新增或移除都回答：
- 删除它会使哪项真实用户能力或隔离边界消失？
- 它是否有独立用户入口、方法 Owner、执行目标或交付物？
- 是否已有更简单的机制能完成同一任务？
- 是否带来新的依赖、触发竞争、上下文成本、维护成本或恢复负担？
- 它的消费者、调用路径和验收证据是什么？

如果只能用“官方插件也有很多/没有这个组件”解释，则不足以通过准入。

官方样本提供工程实践证据，不自动构成平台契约。平台字段、工具权限、命令发现和 Agent 行为仍需以当前 Claude Code 官方文档及目标宿主实测为准。特别是只读 Agent 的工具声明不等于经过宿主验证的安全边界。

## 7. 尚待宿主验证

- Command 是否被目标 Claude Code 版本正确发现、命名和调用；
- Command 是否能够按预期调用插件内 Skill；
- Task 委派是否启动目标 Agent，Agent 的预加载 Skill 是否有效；
- Read / Grep / Glob 是否确实构成该 Agent 的只读可用工具集合；
- `${CLAUDE_PLUGIN_ROOT}` 在各组件和脚本调用位置的解析行为；
- 报告目录创建、权限和失败处理；
- 端到端审计及优化流程的停止、恢复和最终验收。

在上述验证完成前，Command / Agent 的实现状态为“静态定义完成，运行时 UNKNOWN”。


## 6.7 官方 Marketplace 全量盘点与多类型样本研究（2026-12-21）

本节把官方 Marketplace 作为样本池，而不是只用单个插件推导通用模板。对官方仓库 `anthropics/claude-plugins-official` 的 `main` 分支执行递归文件树盘点：**43 个插件目录、976 个文件条目**。统计按文件路径识别 Markdown Commands / Agents、`SKILL.md`、Hook 配置、常见脚本和 Workflow JavaScript；它反映静态资产分布，不代表运行时加载或质量评级。完整样本、口径和限制见仓库报告 `.claude/reports/2026-12-21-official-marketplace-plugin-pattern-study.md`。

代表性结构（C=Command，A=Agent，S=Skill，H=Hook 配置，WF=Workflow）：

| 官方插件 | 静态结构 | 代表的设计形态 |
| --- | --- | --- |
| `feature-dev` | C1 / A3 / S0 | 单入口、多阶段、角色型 Agent |
| `plugin-dev` | C1 / A3 / S7 | 端到端创建工作流 + 可独立复用的组件知识 + 验证脚本 |
| `pr-review-toolkit` | C1 / A6 / S0 | 单一审查入口 + 多个窄职责审查 Agent |
| `claude-security` | C0 / A17 / S6 / H1 / WF2 | 多种安全任务和流水线，领域执行者、脚本与工作流协作 |
| `code-modernization` | C13 / A8 / S0 / H1 / WF6 | 长周期阶段入口、批次并行、持久化产物、可恢复和独立证明 |
| `hookify` | C4 / A1 / S1 / H1 | 用户配置任务、行为分析、规则生成与生命周期执行 |
| `skill-creator` | C0 / A3 / S1 | Skill 本身是产品对象，Agent 承担分析、比较和评分 |
| `ralph-loop` | C3 / A0 / S0 / H1 | 极简用户入口 + 脚本初始化 + Hook 驱动循环 |
| `champion-kit` | C0 / A1 / S7 | 多个可独立使用的领域 Skill + 共享探索 Agent |
| LSP 类插件 | 多数 C0 / A0 / S0 | 外部工具集成型插件，成熟度来自安装/依赖/配置/故障说明，不依赖提示词组件数量 |

以上结构是文件树盘点结果。对 `feature-dev`、`plugin-dev`、`pr-review-toolkit`、`claude-security`、`hookify`、`skill-creator`、`ralph-loop` 和 `code-modernization` 的 README、入口或代表性组件进行了抽样阅读；不是对 43 个插件每个文件的逐行质量审计。

### 6.7.1 从样本中提炼的架构模式

1. **单工作流编排型：**一个 Command 负责端到端流程，Agent 按独立专业角色拆分。适合流程连续、最终结果需要统一综合、阶段本身不需要独立入口的任务。Feature Dev 是典型样本。
2. **专业工具箱型：**多个 Skill 提供可独立触发的专业知识，少量 Agent / Script 提供共享执行或验证能力。适合用户会提出多种相邻但独立的问题。Plugin Dev、Champion Kit 体现此类形态。
3. **多视角审查型：**一个入口委派多个窄职责 Agent，各自交付可比较的审查结果，由主会话合并。PR Review Toolkit 体现了“Agent 是工作角色而不只是最终复核者”的模式。
4. **长周期阶段型：**多个 Command 对应可独立启动、审批、暂停、恢复和交付的阶段；状态由项目文件保存。仅当阶段具有独立用户价值和稳定产物消费者时才拆 Command。Code Modernization 是典型样本。
5. **流水线 / 扇出型：**Workflow 负责确定性调度、批次屏障、预算、日志、重试和恢复；Agent 执行专业判断；Script 负责分片、合并、比较和可重复验证。没有这些控制机制的“并行 Agent”只是并行请求，不是可靠流水线。
6. **事件驱动型：**Hook 只在生命周期事件发生时执行，Command / Skill 仍可负责配置和解释。Ralph Loop、Hookify 说明 Hook 的价值来自事件时机，而不是作为通用流程入口。
7. **集成适配型：**LSP / MCP 类插件可能没有 Command、Agent 或 Skill；它们的产品能力来自正确的服务配置、依赖、环境检查、安装说明和故障处理。不能用提示词组件数量评估这类插件。

### 6.7.2 官方样本也需要批判性阅读

官方 Marketplace 是高价值实践来源，但不是每份文档都天然一致或适用于所有任务。例如当前 `plugin-dev` 的创建工作流在组件规划阶段将 `commands/` 描述为 legacy，并推荐把用户主动调用的动作优先设计为 Skill；但官方 Marketplace 同时保留 `feature-dev`、`code-modernization`、`pr-review-toolkit` 等 Command 工作流。合理结论不是“Command 已过时”或“Skill 永远优先”，而是必须结合目标宿主支持、入口语义、阶段独立性和风险门禁做选择，并把格式适配与架构职责分开。官方文档中的此类张力应记录为版本化平台实践，不应未经核对直接复制。

### 6.7.3 对 Better Harness 的重新判断

官方样本研究**没有提供理由去机械增加 Command、Skill 或 Agent**，但它暴露了当前设计需要进一步验证的重点：

- **Command 的职责边界需要收敛。**当前 `harness-audit` 不仅编排阶段，还包含大量资产清单、语义审查、验证方法和报告细则；这些内容与 `better-harness` Skill 及其 References 有重复。Command 应保留用户任务契约、阶段顺序、装配路由、授权门禁、失败分支和交付；领域判据与详细审查方法应由 Skill / Reference 持有。
- **专业 Skill 的加载必须成为可观察的执行行为。**不能只在 Command 中写“加载 Skill”就将装配视为完成。每个阶段需要说明命中条件、实际加载机制、加载失败后的降级边界，以及如何确认专家方法已进入执行上下文。宿主验证前保持 UNKNOWN。
- **Agent 不能只被定义成“必要时做第二意见”。**官方 Feature Dev、PR Review Toolkit 和 Code Modernization 均存在真正承担探索、分析、迁移或审查工作的 Agent。Better Harness 当前两个 Agent 都偏向只读复核；这不是数量缺陷，但意味着当前架构尚未证明具备可控的并行分析能力。先把审计工作单元、输入输出契约、证据引用、覆盖统计、失败状态和主会话合并规则设计清楚，再通过真实任务测量是否需要一个通用工作单元分析 Agent；不按 Skill 数量创建 Agent。
- **单一最终负责人必须与分区执行兼容。**主会话应持有全局目标、工作单元分配、冲突裁决和最终验收；子 Agent 只拥有有界分析范围和独立产物。不能让多个 Agent 共同编辑最终报告，也不能把 Agent 自报完成当作工作单元通过。
- **审计和优化的状态模型要有意区分。**审计通常是单次只读任务，可在内存中完成并生成报告；优化可能跨多个变更批次，必须保存可审查的 Markdown 检查点，明确已完成批次、当前快照、剩余工作和回退点。无需为了形式化而建立 JSON 状态库。
- **脚本与验证应从“文件存在”升级到“证据闭环”。**每个 Script 必须有明确消费者、参数/退出码契约、失败语义、测试和 CI 映射；验证必须区分静态结构、宿主发现/加载、实际执行和结果有效性。

**当前组件数量决策维持为暂定，不视为架构已证明成熟：**2 Commands、6 Skills、2 Agents 暂不增减。下一轮优先重构知识 Owner 与 Command 的边界，并验证真实 Skill 装配；再以完整审计任务做并行分区试验，记录上下文成本、遗漏率、重复分析、交接损失和综合耗时。只有测量结果证明并行执行带来净收益，才调整 Agent 角色或数量。

