---
name: better-architecture
description: 当需要设计、审查或优化插件 Harness 的架构、组件职责、加载组合与协作编排，或说「体检一下这个插件的 skills/agents/hooks」「这些 skill 和 command 是不是重复了」「出架构优化方案」时使用。
allowed-tools: Read, Grep, Glob, Skill
user-invocable: false
---

# Better Architecture（Harness 架构与组件编排）

Better Architecture 是插件级与混合 Harness 的架构设计与组件编排方法层。它从用户任务出发组织能力模型、组件职责、加载与组合、协作交接和验收方式；专业组件方法由 `better-skill`、`better-agent`、`better-hook`、`better-writing` 分别持有，平台事实由官方 `plugin-dev` 持有。

本 Skill 可直接处理单组件或方法层面的问题；目标覆盖整套 Harness 或多组件协作时，建议用户改用 `/better-harness` 下的 create / audit / optimize 命令。

## 核心原则

1. 任务结果优先于组件：先定义用户目标、成功结果与风险，再选择组件。
2. 每项专业知识只有一个 Owner；编排者负责装配、裁决冲突、整合与验收，专家负责领域结论。
3. 用户入口是任务意图，不是对象类型：一个 Skill、一组组件或整套 Harness 由内容分析决定范围与复杂度。
4. 设计层与规范层同时参与：设计层决定怎么设计，官方 `plugin-dev` 约束平台如何实现；平台事实以官方为准。
5. 只在隔离、权限、并行或独立交付有明确收益时使用 Agent；评审者独立于实施者。
6. 静态声明不等于运行时加载、调用或有效执行；未知必须标记 UNKNOWN。
7. 不因文件数量或目录对称增加 Skill、Agent、Command、Hook 或 Reference。
8. 面向任务的入口接受最简目标：用户只说明要做什么，组件自行判定对象、范围、方法与修改边界；仍需用户拍板的信息用 AskUserQuestion 问。

## 任务路由

按当前任务加载 Reference，不默认全量读取：

| 任务 | 必读 Reference | 追加条件 |
| --- | --- | --- |
| 工作负载建模、能力分解、组件选择、架构推导与方案权衡 | `references/architecture-method.md` | 涉及协作执行时读 `references/orchestration-and-coordination.md` |
| 多 Skill 组合、能力装配、入口编排、Agent 加载、顺序/并行、依赖、交接、状态与门禁 | `references/orchestration-and-coordination.md` | 需要评审证据时读 `references/validation-and-review.md` |
| 单组件评审、L1/L2/L3 整体审查、运行时/行为验证、上下文成本与验收 | `references/validation-and-review.md` | 按风险读取 `references/architecture-method.md` 或 `references/orchestration-and-coordination.md` |
| 命令执行契约、范围判定、复杂度分级、状态与门禁、授权、交接与交付 | `references/workflow-protocol.md` | 按任务意图追加对应方法论 Reference |

## 组件分工

- **Command**：用户任务入口，拥有任务意图、范围判定、授权、阶段门禁与交付物；不承载专业方法。
- **Agent**：隔离上下文中的分析者、专业实施者或独立评审者；按任务动态调用，不固定每次全开。
- **Skill**：专业知识与方法层；由 Command 显式加载或由 Agent 用 Skill 工具加载，不作为不完整的用户独立入口。
- **Script**：确定性检查与结构化处理；输出是证据，不自动等于语义结论。
- **Hook**：仅在生命周期事件必须自动发生且不能依赖模型记住时使用；本插件不设 Hook。

协作契约：每个被装配的专业能力应明确 Ownership、Scope、Inputs、Outputs 与 Handoff；正文提及 Skill 或写入路径链接，不代表已经加载或调用。

## 完成标准

目标任务、能力边界与 Owner 明确；组件与加载/调用关系有证据；多 Skill 组合有明确的 integration owner 与验收方式；跨组件协作无未解释的循环、冲突或交接断裂；静态与运行时验证分开报告；未验证事项和剩余风险明确；范围与复杂度判定有依据，没有为「看起来完整」扩张资产。
