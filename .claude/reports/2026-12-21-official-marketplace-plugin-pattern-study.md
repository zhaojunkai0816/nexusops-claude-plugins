# 官方 Claude 插件市场设计模式研究与 Better Harness 架构再评估

- 日期：2026-12-21
- 官方样本仓库：`anthropics/claude-plugins-official`
- 官方分支：`main`（本次读取快照）
- 目标仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 目标分支：`dev`
- 目标基线：`305af0d1d5017b5536164565da9463a4d3d3ae8d121f5012f987548161efe8e1`
- 研究方式：官方 Marketplace 文件树全量盘点 + 多类型插件代表性文件抽样阅读 + Better Harness 全插件静态语义复核
- 验证边界：静态研究；未运行 Claude Code 宿主端到端测试

## 1. 研究目标与结论

本轮不以官方插件的组件数量作为目标，而是研究官方 Marketplace 中不同插件为何采用不同架构，并用这些实践重新审视 Better Harness 的产品任务、组件边界、编排、执行、状态、验证和用户体验。

核心结论：

1. 官方 Marketplace 没有统一插件模板。成熟设计首先匹配产品任务形态，再决定 Command、Skill、Agent、Hook、Script、Workflow 和外部集成的组合。
2. 官方插件的成熟度不来自组件多，而来自组件之间有清晰的用户任务、输入输出、状态/交接、失败处理和结果证明。
3. Better Harness 当前 2 Commands、6 Skills、2 Agents 的数量没有明显的机械性错误，但现有文档并未证明这些组件已经形成可靠的运行时编排链路。
4. 当前最重要的架构问题不是增减组件，而是收敛 Command / Skill / Reference 的知识所有权，证明 Skill 装配真实发生，并明确审计分区、Agent 执行、证据合并和最终验收协议。
5. 下一步应先重构执行模型与知识归属，再根据实际 dogfooding 测量决定是否增加工作单元分析 Agent。不要提前创建一组对称的 Agent。

## 2. 官方 Marketplace 全量结构盘点

本次从官方仓库递归 Git Tree 读取 `main` 分支，得到：

- 插件目录：43
- 文件条目：976
- 其中包含 README、manifest、Commands、Agents、Skills、Hooks、Scripts、References、Workflow 等文件。

统计口径：
- Command：`commands/*.md`
- Agent：`agents/*.md`
- Skill：`skills/**/SKILL.md`
- Hook：`hooks/hooks.json`
- Script：位于 `scripts/` 且扩展名为 py/js/sh/ts 的文件
- Workflow：位于 `workflows/` 的 JavaScript 文件
- Reference：位于 `references/` 的 Markdown 文件

这些数字是静态文件树计数，不代表功能质量、运行时可达性或实际加载次数。43 个插件均被纳入目录结构统计，但并未对每个插件的全部源文件逐行审查。

### 2.1 代表性插件结构

| 插件 | C | A | S | H | WF | 设计形态 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| feature-dev | 1 | 3 | 0 | 0 | 0 | 单入口多阶段 + 角色 Agent |
| plugin-dev | 1 | 3 | 7 | 0 | 0 | 创建工作流 + 组件知识工具箱 + 验证脚本 |
| pr-review-toolkit | 1 | 6 | 0 | 0 | 0 | 单入口 + 多视角专业审查 Agent |
| claude-security | 0 | 17 | 6 | 1 | 2 | 多任务安全工具集 + 自动化扫描/工作流 |
| code-modernization | 13 | 8 | 0 | 1 | 6 | 长周期阶段命令 + 持久化状态 + 扇出与独立证明 |
| hookify | 4 | 1 | 1 | 1 | 0 | 用户配置工作流 + 规则生成 + 生命周期执行 |
| skill-creator | 0 | 3 | 1 | 0 | 0 | Skill 专业对象 + 分析/比较/评分 Agent |
| ralph-loop | 3 | 0 | 0 | 1 | 0 | 极简 Command + Script 初始化 + Hook 循环 |
| champion-kit | 0 | 1 | 7 | 0 | 0 | 多个独立领域 Skill + 共享探索 Agent |

LSP 插件通常没有 Command、Agent 或 Skill。它们的能力来自外部语言服务配置和安装说明，说明提示词组件并不是插件成熟度的必要指标。

### 2.2 样本覆盖说明

本轮重点阅读了以下官方材料：
- `feature-dev`：README、主 Command、角色 Agent 说明。
- `plugin-dev`：README、manifest、创建 Command、Agent 和组件开发 Skill。
- `pr-review-toolkit`：README、review Command、code-reviewer Agent。
- `claude-security`：README、代表性 Agent、Threat Model Skill。
- `code-modernization`：README、modernize 前门 Command、extract-rules Workflow。
- `hookify`：README 和规则生成流程。
- `skill-creator`：README 与核心 Skill。
- `ralph-loop`：主循环 Command。
- `champion-kit`：文件树结构。

抽样策略覆盖单工作流、工具箱、多 Agent 审查、安全扫描、长周期现代化、事件驱动、Skill 创建和极简循环等不同任务类型。它不是 43 个插件的逐文件质量排名。

## 3. 官方实践经验：按任务形态选架构

### 3.1 单工作流编排型：Feature Dev

官方 Feature Dev 使用一个 Command 控制 Discovery、Codebase Exploration、Clarifying Questions、Architecture Design、Implementation、Quality Review、Summary 七个阶段。三个 Agent 分别承担代码探索、架构设计和质量审查。

可迁移经验：
- Command 数量由用户任务决定，不由阶段数量决定。
- Agent 应按独立专业视角/工作目标定义，不按流程阶段机械创建。
- Agent 输出关键文件和证据；主会话必须读取重要原始材料并综合。
- 需求澄清、实施批准和质量复核是用户决策门禁。
- 单一工作流专用方法可以直接存在于 Command / Agent 中，不必强制抽象成 Skill。

### 3.2 专业工具箱型：Plugin Dev / Champion Kit

Plugin Dev 用一个端到端创建工作流串联多个组件开发 Skill，同时提供示例、References 和验证脚本。Champion Kit 则以多个可独立调用的 Skill 为主，并由共享 Agent 辅助探索。

可迁移经验：
- Skill 适合跨多个用户请求复用的专业知识和方法。
- Skill 应渐进披露：简洁触发描述、核心方法、按需 Reference / Example / Script。
- 一个 Agent 可以服务多个相关 Skill，不要求一对一配置。
- 工具脚本应提供确定性验证，不把所有质量判断交给模型。
- 专业工具箱需要清晰说明“何时直接调用单个 Skill”以及“何时启动完整工作流”。

### 3.3 多视角审查型：PR Review Toolkit

该插件采用一个审查入口和多个窄职责 Agent，围绕不同缺陷类别提供独立审查视角。

可迁移经验：
- Agent 可以是真正的并行工作角色，而不只是最后的二次复核者。
- 每个 Agent 必须有不重叠或可解释的审查边界。
- 主会话负责合并、去重、冲突处理和最终报告。
- 多视角的价值来自覆盖面和独立判断，不是简单增加调用数量。

### 3.4 长周期阶段型：Code Modernization

官方 Code Modernization 使用多个可独立调用的 Command、8 个 Agent、6 个 Workflow 文件、脚本、Hook 和文件化分析产物。其 README 明确说明阶段可以停止和复核，后续命令从产物恢复；独立 Verify 不信任实施阶段的自我报告，而是重新执行证据检查。

可迁移经验：
- 阶段 Command 只有在独立启动、审批、暂停、恢复或交付有价值时才成立。
- 长任务的状态应存入可读、可审查的项目产物，不依赖聊天记忆。
- Workflow 负责批次、并发、预算、日志、失败恢复和结果合并。
- Agent 负责专业判断；Script 负责分片、转换、比较和证据计算。
- 关键人工决策点必须明确；未获批准的阶段不能继续产生高影响副作用。
- 独立验证应重新检查当前证据，不能沿用旧 PASS 或执行者的“完成”声明。

### 3.5 事件驱动型：Hookify / Ralph Loop

Hookify 把用户行为分析、规则确认和规则文件生成，与 Hook 运行时分开；Ralph Loop 用 Command 启动、Script 初始化、Hook 在生命周期事件中继续循环。

可迁移经验：
- Hook 不是通用任务入口，而是生命周期自动行为。
- Command/Skill 可以负责配置 Hook，Hook 只处理事件发生时的执行。
- Hook 规则要有明确事件、匹配条件、动作、用户可控性和测试方式。
- 生命周期机制的副作用、循环条件和停止条件必须清楚。

### 3.6 Skill 专项型：Skill Creator

Skill Creator 的产品对象本身就是 Skill；多个 Agent 分别承担分析、比较、评分等工作。

可迁移经验：
- 专业方法可以成为独立产品能力，不需要外层 Command 包装。
- 对内容质量的分析、候选比较和评分可以分离为独立工作角色。
- Agent 的职责应围绕输出和判据，不是围绕资产目录。

### 3.7 集成适配型：LSP 插件

多个 LSP 插件几乎不依赖提示词组件。

可迁移经验：
- 插件价值可以来自外部工具集成，而非自然语言工作流。
- 成熟度要看依赖声明、安装/配置、环境兼容、健康检查、故障提示和升级路径。
- 不应将所有插件强制套用 Command + Skill + Agent 架构。

## 4. 官方文档的批判性结论

官方样本也会出现文档策略张力。当前 `plugin-dev` 的创建工作流在组件规划阶段把 `commands/` 称为 legacy，并推荐用户主动调用的动作优先使用 Skill；但 Marketplace 同时仍维护 Feature Dev、Code Modernization 和 PR Review Toolkit 等 Command 工作流。

因此：
- 不能把“官方某个 Skill 写了推荐”提升为全局架构定律。
- 应区分平台文件格式的演进建议与产品架构职责。
- 需要对照当前宿主文档、Marketplace 真实实现和版本变更。
- Better Harness 保留 Command 作为独立编排职责是合理的，但必须持续验证目标 Claude Code 版本的兼容性。

## 5. Better Harness 整体语义复核

### 5.1 当前资产基线

目标 `dev` 在本轮起始时的 HEAD 为 `305af0d1d5017b5536164565da9463a4d3d3ae8d121f5012f987548161efe8e1`。静态资产包括：
- 2 Commands：`harness-audit`、`harness-optimize`
- 6 Skills：`better-harness`、`better-project-harness`、`better-skill`、`better-agent`、`better-hook`、`better-writing`
- 2 Agents：`plugin-architecture-reviewer`、`writing-reviewer`
- 6 Scripts
- 0 Hook 配置、0 MCP/LSP 配置
- 测试、CI、README、架构文档、References 和历史报告均纳入静态盘点

### 5.2 需要保留的设计

- 插件级与项目级 Harness 是不同审查对象，两个整体 Skill 有清晰边界。
- 审计与优化分成只读和受控写入两个入口，有真实风险边界。
- Skill 专家方法按需装配，适合专业工具箱产品。
- 写作质量作为跨组件能力有独立使用价值。
- 主会话作为最终综合者，避免多个 Agent 同时维护最终报告。
- 不创建 Hook / MCP / Workflow 以追求目录对称是正确的。

### 5.3 当前架构的关键缺口

**缺口 A：Command、Skill、Reference 之间存在知识所有权与流程重复。**

`harness-audit` 包含完整审计阶段、资产范围、场景推演、验证矩阵、报告结构和停止条件；`better-harness` Skill 也描述整体审计流程；`plugin-audit-method` 等 Reference 进一步承载方法细则。当前文档虽然声明 Command 只负责编排，但实现内容仍包含大量专业方法。这会导致同一判据修改时多处漂移。

建议目标边界：
- Command：入口契约、用户意图、阶段顺序、Skill 路由、授权/停止门禁、委派条件、失败分支、交付控制。
- Skill：任务分析方法、架构判据、审查维度、问题分类和综合方法。
- Reference：具体清单、案例、平台细节、验证步骤和深度专项知识。
- Script：可确定性计算或检查的规则。
同一规则只允许一个 Owner，其他位置用引用或简短摘要表达。

**缺口 B：Skill 装配当前主要是静态指令，尚无运行时证据。**

Command 和 Skill 说明“加载/调用专业 Skill”，但当前没有目标 Claude Code 宿主证据证明 Skill 工具调用、预加载、上下文生效及失败降级。文档必须把预期关系与已验证关系分开，建立可复现的端到端验证场景。

**缺口 C：Agent 角色偏向复核，尚未形成工作单元执行模型。**

两个 Agent 均为只读复核角色。对于大规模完整审计，Command 允许按判断目标分区，但没有明确的标准工作单元输入/输出契约、覆盖统计、证据格式、失败状态和合并规则。此时直接增加多个领域 Agent 会扩大维护面，却未必改善结果。

建议先定义一个通用工作单元契约：
- 固定仓库与提交快照；
- 有界判断目标和文件/能力范围；
- 必查的跨组件关系；
- 证据引用与事实/推断区分；
- 发现、正向设计、未知、覆盖和失败状态；
- 不修改共享报告；
- 主会话的去重、冲突裁决和二次验收。
再通过完整审计任务进行对照试验，判断是否需要专用工作单元分析 Agent。

**缺口 D：优化任务的跨批次恢复需要更明确。**

审计通常可在一次运行中完成；优化有写入、验证、回退和多批次交付，跨会话时必须能够识别当前快照、已完成批次、失败批次、回退点和剩余工作。Markdown 检查点足够，不需要 JSON 状态数据库，但必须是可审查且被后续流程真实消费的产物。

**缺口 E：Script 的消费者与验证闭环仍需逐项核验。**

脚本文件存在和 CI 中有调用不等于用户工作流一定会调用。需要逐项建立脚本的调用者、参数、退出码、失败语义、单元测试和 CI 门禁映射，并验证脚本失败是否阻止依赖它的阶段继续。

### 5.4 组件数量重新判断

本轮不建议增删当前组件，但不再将“数量合理”描述成“架构已经成熟”：

| 类型 | 当前 | 本轮决策 | 后续判断条件 |
| --- | ---: | --- | --- |
| Command | 2 | 暂时保留 | 继续验证两个入口的任务差异、职责收敛和宿主兼容 |
| Skill | 6 | 暂时保留 | 清理知识 Owner 重复，验证按需加载和独立调用价值 |
| Agent | 2 | 暂时保留 | 先定义工作单元契约并做并行试验，再决定是否新增执行型 Agent |
| Script | 6 | 暂时保留 | 建立消费者、退出码、测试、CI 闭环 |
| Hook | 0 | 保持 0 | 只有明确生命周期自动行为需求才创建 |
| Workflow | 0 | 保持 0 | 只有需要确定性多 Agent 调度、批次/预算/恢复时才引入 |

## 6. 目标插件设计成熟度标准

后续 Better Harness 及其他 NexusOps 插件的设计评估，应统一从以下维度判断，而不是检查目录是否齐全：

1. **产品定义：**目标用户、真实任务、输入、结果、非目标和边界清楚。
2. **任务可达：**每项承诺能力有入口、触发条件和可理解的使用说明。
3. **组件经济性：**每个组件都有明确消费者和独立价值，没有为对称而创建的资产。
4. **知识所有权：**每项专业方法只有一个权威 Owner，渐进披露且无长期漂移副本。
5. **编排正确性：**阶段顺序、条件分支、授权门禁、装配、委派和最终责任明确。
6. **交接完整性：**每个执行单元都有输入、输出、证据、范围、失败状态和验收条件。
7. **状态与恢复：**长任务能从可审查产物恢复，不依赖聊天记忆或猜测。
8. **确定性与可验证性：**可计算的事项使用脚本；脚本有测试、退出语义和 CI 消费者。
9. **安全边界：**最小权限、路径约束、副作用、人工确认和停止条件明确。
10. **结果证明：**独立验收基于当前证据，不信任执行者自报完成。
11. **用户体验：**入口易懂、提问克制、进度透明、错误可操作、复杂度与任务匹配。
12. **发布维护：**manifest、Marketplace、依赖、版本、兼容性、安装、升级和故障说明一致。

成熟度必须通过真实任务和宿主验证证明。静态结构和文档完整度只构成初步证据。

## 7. 后续重构顺序

### 第一批：知识 Owner 和编排边界
- 全量对照 `harness-audit`、`harness-optimize`、`better-harness` Skill、全部相关 References。
- 为每项流程规则和专业判据确定唯一 Owner。
- 缩减 Command 中重复的专业方法，保留流程控制与门禁。
- 更新所有消费者引用，检查知识迁移没有遗漏。

### 第二批：Skill 装配与宿主验证
- 建立最小可复现插件 fixture。
- 在目标 Claude Code 版本验证 Command 发现、参数、Skill 调用/预加载、Agent 委派和权限。
- 记录每个关系的实际证据，不将文档描述当作运行时事实。

### 第三批：工作单元与 Agent 模型
- 定义通用审计工作单元契约和主会话合并规则。
- 用同一完整审计任务比较单上下文与分区执行。
- 记录覆盖、遗漏、重复、交接损失、耗时和上下文压力。
- 有实证收益后再决定是否新增一个通用执行型 Agent；不要按组件类别创建多个 Agent。

### 第四批：优化恢复与确定性验证
- 明确批次检查点、快照、回退点和恢复策略。
- 建立 Script—消费者—测试—CI 映射。
- 失败必须传播到工作流门禁。

### 第五批：产品化体验
- 对照官方插件 README 的用户路径、安装、使用示例、依赖、边界和故障排查。
- 使用真实用户任务检查从安装到结果验收的完整体验。
- 维护兼容性矩阵和宿主验证记录。

## 8. 本轮变更与验证状态

本轮计划更新：
- `plugins/better-harness/docs/command-agent-architecture.md`：加入官方 Marketplace 多类型样本盘点、设计模式和架构再评估。
- `README.md`：增加本轮研究报告入口。
- 新增本报告。

未增加或删除 Command、Skill、Agent、Script、Hook、Workflow。未运行测试、CI 或 Claude Code 宿主验证。官方研究基于静态 Git Tree 和抽样源码；不能据此宣称所有官方插件的运行时成熟度均已验证。

## 9. 官方一手研究入口

- 官方插件仓库：<https://github.com/anthropics/claude-plugins-official>
- 官方 Plugin Dev：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev>
- 官方 Feature Dev：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/feature-dev>
- 官方 PR Review Toolkit：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit>
- 官方 Claude Security：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-security>
- 官方 Code Modernization：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-modernization>
- 官方 Hookify：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify>
- 官方 Skill Creator：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator>
- 官方 Ralph Loop：<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop>
