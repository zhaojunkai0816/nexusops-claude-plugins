# Command 与 Agent 架构决策记录

- 状态：当前决策；随真实任务和宿主验证结果复审
- 适用范围：Better Harness 插件自身的任务入口与 Agent 组合；其中组件协作原则适用于项目级和插件级 Harness
- 当前实现基线：`dev` 分支；详见本轮架构审计报告
- 权威架构：`orchestration-architecture.md`
- 专业执行契约：`../skills/better-harness/references/orchestration-architecture.md`
- 官方样本依据：`../../../.claude/reports/2026-12-21-official-marketplace-plugin-pattern-study.md`
- 本轮整体审计：`../../../.claude/reports/2026-12-21-better-harness-end-to-end-semantic-audit-and-refactor-round-6.md`

## 1. 核心决策

采用 Command 主导任务编排、Skill 持有专业知识、Agent 承担有边界的独立执行、Script 执行确定性操作、Hook 处理必要生命周期事件的组合方式。

主会话是最终结果负责人，持有全局目标、范围、授权、快照、跨单元冲突裁决和最终验收。不得为了组件对称或模仿官方插件数量而创建资产。

## 2. 当前资产与决策

| 类型 | 当前数量 | 决策 | 理由 |
| --- | ---: | --- | --- |
| Command | 2 | 保留 | `harness-audit` 是只读审计入口；`harness-optimize` 有写入副作用，必须独立授权和分批验收 |
| Skill | 5 | 保留 | 插件级/项目级 Harness、Skill、Agent、Hook 和跨资产写作各有独立专业任务 |
| Agent | 3 | 保留 | 架构复核、写作复核与组件评审各有独立隔离价值；尚无测量证据证明新增执行型 Agent 有净收益 |
| Script | 6 | 保留 | 资产盘点、静态检查和验证有确定性消费者 |
| Hook | 0 | 保持 0 | 当前核心任务由用户主动启动，没有必须生命周期自动发生的行为 |
| Workflow | 0 | 保持 0 | 尚未证明需要独立调度引擎、批次屏障或自动恢复 |

数量判断是当前决策，不是质量结论。静态资产存在不证明运行时关系成立。

## 3. Command 的边界

Command 只拥有：
- 用户任务入口和输入契约；
- 阶段顺序与分支；
- Skill / Agent / Script 的装配路由；
- 授权、停止、失败和恢复门禁；
- 结果汇总、交付位置和验收责任。

专业审计判据由 Harness Skill 及其 Reference 持有。Command 不复制完整审计方法、组件配置规范或报告模板。

当前两个 Command 都是需要用户主动启动的完整工作流。手动入口不带 `disable-model-invocation`（v2.1.332 实测该键连用户 `/` 菜单一并藏掉）；用户主动调用后，写入仍受各阶段授权门禁约束。

## 4. Skill 的边界

- `better-harness`：跨组件架构、组合编排和整体质量；项目/插件是适配形态。
- `better-project:project-context`：项目级上下文、规则和工程 Harness（专业方法由 better-project 插件持有）。
- `better-skill`：Skill 专项设计与验证。
- `better-agent`：Agent 角色、权限、上下文与委派。
- `better-hook`：生命周期 Hook 专项设计与验证。
- `better-writing`：跨资产写作标准和表达审查。

每项详细方法只有一个 Owner。Reference 只承载有独立加载场景的深化内容。Command 和 Agent 只保留必要的调用契约，不复制方法正文。

## 5. Agent 的准入与当前缺口

现有 Agent：
- `harness-architecture-reviewer`：项目级、插件级或混合 Harness 高风险架构的只读独立复核。
- `writing-reviewer`：大范围文档表达质量的隔离只读审查。
- `component-reviewer`：组件质量评审，按统一评审方法出 scorecard 与返工清单。

当前没有专用的并行审计分析 Agent。这不是自动缺陷：主会话可以在同一上下文中执行探索、分析和综合。若需要分区，应先按独立判断目标定义工作单元、证据要求、失败状态和主会话验收协议，再测量单上下文与并行执行的覆盖率、遗漏率、重复分析、交接损失、上下文压力和总耗时。只有实证证明并行有净收益，才新增通用或窄职责 Agent。

## 6. 设计依据与复审条件

官方 Feature Dev、Plugin Dev、PR Review Toolkit、Code Modernization、Hookify、Skill Creator 和其他样本采用不同组合，证明架构应由任务形态决定。具体样本与经验见官方研究报告；不要在本文件复制样本清单。

出现以下情况时复审组件数量和职责：
- 用户任务出现稳定的新入口需求；
- 阶段需要独立启动、审批、暂停或恢复；
- 主会话上下文无法可靠完成全局分析；
- 存在可独立验收且可并行的工作单元；
- 宿主版本变化导致组件发现、加载或调用方式变化；
- 组件没有消费者或长期无法证明独立价值。

宿主发现、Skill 装配、Agent 委派、权限边界和端到端行为在实际验证前均保持 UNKNOWN。
