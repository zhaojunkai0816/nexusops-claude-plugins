# Better Harness 官方架构样本研究与整体架构评估

- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 基线：`e6bb6ed6b9920cfdb94427dbd18c2f284760b4807b91c8bcda87f66d4aae532c`
- 日期：2026-12-21
- 研究对象：Anthropic 官方 `feature-dev`、`code-modernization` 与当前 Better Harness
- 范围：产品任务形态、Command/Agent/Skill 结构、编排、持久化、执行与验证边界
- 验证性质：官方当前仓库静态文件与 README 对照；未进行 Claude Code 宿主运行测试

## 1. 结论

官方两个样本代表两种不同的工作流架构，而不是两套组件配额：

- `feature-dev`：一个主 Command 组织七阶段任务，三个 Agent 分别提供探索、架构设计和质量复核。它证明一个 Command 可以控制复杂工作流，Agent 应按独立专业视角定义，而非按阶段定义。
- `code-modernization`：没有 Skill，但有 13 个 Command、8 个 Agent，以及 Workflow、Script、Hook、Reference 等协作机制。其多 Command 结构服务于可独立运行、暂停、复核和恢复的阶段；多 Agent 扇出有分片、预算、日志、合并和独立验证支撑。
- Better Harness：本质是一个跨任务的 Harness 专业工具集，不是单一领域工作流。其组件方法需要被独立调用和复用，因此保留 Skill 体系是合理的。

**架构决策：当前保留 2 个 Command、6 个 Skill、2 个 Agent，不为了贴近官方样本而增减数量。** 但修正优化流程对跨 Command 调用的隐式依赖，并把官方样本的适用经验纳入架构决策文档。

## 2. 官方样本结构与设计理念

### 2.1 Feature Dev

当前官方 Marketplace 页面列出 1 个 Command、3 个 Agent。仓库文件分别为 `commands/feature-dev.md`、`agents/code-explorer.md`、`agents/code-architect.md`、`agents/code-reviewer.md`，没有 Skill 目录。

它的七阶段包括需求澄清、代码库探索、澄清问题、架构设计、实施、质量审查和总结。探索阶段并行使用 2–3 个 explorer；设计阶段使用 2–3 个 architect 视角；审查阶段使用 3 个 reviewer 视角。主 Command 负责统一阶段顺序、用户确认和结果综合。

**可迁移经验：**
- Command 数量不等于阶段数量。
- Agent 数量不等于阶段数量；角色按独立的分析/执行视角定义。
- Agent 的输出必须指出关键源码文件，主会话仍需阅读原始文件。
- 高影响阶段应设置明确的人类确认门禁。
- 单一工作流专用的方法可以直接放在 Command/Agent 中，不必强制抽象成 Skill。

### 2.2 Code Modernization

当前官方仓库文件树包含 13 个 Command、8 个 Agent、5 个 Workflow JavaScript 文件、多个 Script、Hooks 和 References；没有 Skill 目录。README 描述其目标是从理解遗留系统、形成批准计划，到代码现代化和独立行为证明。

它不是“13 个入口 + 8 个 Agent”的简单堆叠：
- `modernize` 是前门，识别系统、目标和用户意图，并给出下一条确切命令。
- 后续 Command 对应可独立推进的阶段和用户可控操作；`status` 支持随时查看状态与下一步。
- 分析产物保存在项目工作目录中，后续命令从文件恢复上下文，不依赖历史聊天。
- Workflow 负责大规模 Agent 扇出、批次顺序、引用复核、失败恢复和预算约束。
- Agent 承担遗留代码分析、业务规则提取、架构批判、安全审计、测试、版本差异和迁移等独立专业工作。
- Script 承担分片、规则合并、差异比较、报告构建等确定性操作。
- Hooks 支持进度/交互体验，不是拿来替代核心工作流。
- 用户在范围、业务规则、计划、差异接受和安全补丁等高影响点作出决定。

**可迁移经验：**
- Skill 不是必选组件；如果方法高度绑定于一个长周期工作流，可以由 Command、Agent、Workflow 和 Reference 承载。
- 阶段级 Command 只有在阶段可独立启动、复核、恢复或有独立用户决策时才有价值。
- 大规模多 Agent 必须配套分片、预算、顺序确定性、失败/恢复策略、结果合并和独立验证。
- 长任务的跨会话连续性应依靠可读、可审查的持久化产物，而非聊天记忆或一个笼统的“继续”提示。

## 3. Better Harness 当前架构评估

### 3.1 当前结构

| 类型 | 数量 | 资产 | 判断 |
| --- | ---: | --- | --- |
| Command | 2 | `harness-audit`、`harness-optimize` | 保留 |
| Skill | 6 | `better-harness`、`better-project-harness`、`better-skill`、`better-agent`、`better-hook`、`better-writing` | 保留 |
| Agent | 2 | `plugin-architecture-reviewer`、`writing-reviewer` | 保留 |
| Script | 6 | 资产盘点、Agent 检查、manifest/引用验证、Hook 配置验证 | 保留 |
| Hook | 0 | 当前没有生命周期配置 | 合理 |
| MCP/LSP | 0 | 当前没有外部集成配置 | 合理 |

### 3.2 Command 数量：2 个合理

`harness-audit` 是只读、可独立交付的完整审计入口；`harness-optimize` 会写入资产，需要授权、分批实施、验证和回退门禁。它们是两类不同用户意图和副作用边界，不是将一个工作流按内部阶段切成两个命令。

不建议把二者合并成一个“review”入口，因为这会模糊只读审计与受控写入的边界；也不建议为资产盘点、Skill 审查、Agent 审查、Hook 审查分别创建 Command，因为这些是同一个完整审计中的专业判断域，已有 Skill 可以承载。

### 3.3 Skill 数量：6 个有理由

- 两个整体领域：插件级 Harness 与项目级 Harness。
- 三个组件专家：Skill、Agent、Hook。
- 一个跨组件横切能力：写作标准与表达质量。

这些 Skill 对应可复用知识和可独立任务，不是按文件类型机械创建。专业组件 Skill 按需加载，不应每次完整审计都全部载入。没有 Hook 资产不意味着应删除 Hook 专家方法：Better Harness 的用户任务本身包括设计、审查和创建 Hook。

官方 Code Modernization 没有 Skill，是因为它将现代化领域的方法封装在其特定工作流的 Commands/Agents/References 中；这不构成 Better Harness 也应移除 Skill 的理由。

### 3.4 Agent 数量：2 个目前合理

- `plugin-architecture-reviewer`：只在大范围审计或高风险跨组件重构时，提供独立只读架构复核。
- `writing-reviewer`：只在大规模表达审查需要隔离上下文时执行写作复核。

二者均不是主工作流的强制执行者。主会话保持唯一综合者和最终验收者，避免共享产物多头写入。

暂不新增 explorer/implementer 或每个 Skill 对应的 Agent。未来若实证发现完整插件审计频繁遇到上下文压力，或某类工作可稳定并行且有独立产物，再按独立工作目标创建窄职责 Agent。Feature Dev 的三个 Agent 不是“应该有三个”的依据；它们是该工作流三个独立角色的结果。

### 3.5 当前架构的真实改进项

**BH-ARCH-01：优化 Command 对审计 Command 存在隐式嵌套调用依赖。**
- 原文要求优先运行 `/better-harness:harness-audit`。
- 这会将跨 Command 调用能力当作未说明的执行前提。
- 修订后：复用同快照有效报告；没有时，在当前优化工作流内执行同一审计方法；只有用户明确要求独立审计时才结束当前流程并请求单独启动。
- 这保留两个用户入口，同时消除 Command 之间不必要的运行时耦合。

**BH-ARCH-02：Command、Skill 和 Reference 存在工作流方法描述重复。**
- 当前 Command 负责阶段流程，整体 Skill 也描述整体工作流程，审计 Reference 又描述完整审计方法。
- 这些内容的职责边界需要进一步收敛：Command 维护编排、授权和停止门禁；Skill 维护架构判据和任务方法；Reference 维护深度方法与案例。
- 本轮记录为下一步架构清理项，不以大范围重写文档的方式仓促处理。

**BH-ARCH-03：当前 Agent 结构以独立复核为主，缺少专用并行探索/执行角色。**
- 这不是当前缺陷，因为主会话可以承担探索和实施，且没有证据显示需要常态化扇出。
- 应记录真实任务规模、上下文成本、并行收益和交接质量；只有证据支持时才增加专用 Agent。

## 4. 架构原则修订

后续组件数量决策不采用固定配额，按以下标准：
1. Command：独立用户意图 + 多阶段流程/风险门禁/独立交付。
2. Skill：可复用且可独立加载的专业知识或稳定方法。
3. Agent：独立工作目标 + 独立产物 + 上下文隔离/权限差异/并行收益。
4. Workflow：确定性编排多个 Agent、批次、预算、恢复和合并时采用。
5. Script：确定性、可重复、可测试的检查和转换。
6. Hook：必须在宿主生命周期特定事件自动发生时采用。

**任何官方样本的数量都不能直接变成 Better Harness 的数量目标。**

## 5. 修改与验证

本轮变更：
- 更新 `docs/command-agent-architecture.md`，加入 Feature Dev 与 Code Modernization 的架构对照、适用边界和当前组件数量决策。
- 更新 `commands/harness-optimize.md`，消除对 Command 嵌套调用的隐式依赖。
- 新增本报告，记录整体架构评估和后续改进项。

未变更 Command/Skill/Agent 数量；未新增 Workflow、Hook 或 Script。未运行测试、CI 或 Claude Code 宿主验证。静态文件对照不能证明实际 Command 调用、Skill 装配或 Agent 委派行为。
