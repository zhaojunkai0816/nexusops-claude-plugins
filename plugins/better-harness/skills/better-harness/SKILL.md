---
name: better-harness
description: 当用户要设计、审查、体检或重构插件级与混合 Harness 的架构、组件分工与协作关系，或说「体检一下这个插件的 skills/agents/hooks」「帮我审这个插件的 harness」「这些 skill 和 command 是不是重复了」「出架构优化方案」时使用。
user-invocable: true
---

# Better Harness（插件级与混合 Harness 架构）

Better Harness 是插件级与混合 Harness 架构、组件协作与整体验收的入口 Owner。它从用户任务出发组织组件职责、加载、组合和协作，并负责跨组件综合与最终验收。专业组件方法由对应 Owner 维护。

## 职责边界

负责插件级与混合 Harness 的能力建模、组件选择、职责分配、Skill 组合与调用策略、加载边界、跨组件依赖与交接、整体评审和运行时验证；混合仓库只覆盖插件部分。

项目级 Harness 的设计、审计与治理由 `better-project:project-harness` 持有。Skill/Agent/Hook 内部全部专业标准、插件 Manifest/Marketplace/插件间安装依赖、项目初始化与工程标准落地不在本 Skill 范围，需要时按任务装配对应 Owner，不复制其规范。

## 核心原则

1. 任务结果优先于组件：先定义用户目标、成功结果和风险，再选择组件。
2. 每项专业知识只有一个 Owner；编排者负责装配和整合，专家负责领域结论。
3. 面向用户的 Skill 默认支持人工调用；人工调用与模型自动调用是两个独立维度。
4. 多 Skill 同时加载不自动形成工作流；复杂任务必须有组合条件、执行顺序、integration owner 和验收。
5. 只在隔离、权限、并行或独立交付有明确收益时使用 Agent。
6. 静态声明不等于运行时加载、调用或有效执行；未知必须标记 UNKNOWN。
7. 不因文件数量或目录对称增加 Skill、Agent、Command、Hook 或 Reference。
8. 面向用户的入口接受最简目标：用户只说明要做什么，组件自行判定范围、方法与修改边界；仍需用户拍板的信息用 AskUserQuestion 问，不要求用户复述组件内部规则。

## 任务路由

按当前任务加载 Reference，不默认全量读取：

| 任务 | 必读 Reference | 追加条件 |
| --- | --- | --- |
| Harness 形态、任务能力模型、组件选型、Owner、加载层与 Reference 分层 | `references/harness-architecture.md` | 涉及协作执行时读 `references/orchestration-and-coordination.md` |
| 多 Skill 组合、入口编排、Agent 预载、顺序/并行、依赖、交接、状态与门禁 | `references/orchestration-and-coordination.md` | 需要评审证据时读 `references/harness-validation.md` |
| 单组件评审、L1/L2/L3 整体审查、运行时/行为验证、上下文成本和验收 | `references/harness-validation.md` | 按风险读取 `references/harness-architecture.md` 或 `references/orchestration-and-coordination.md` |

## 工作模式

- **Design**：定义任务和结果 → 建立能力模型 → 选择组件与 Owner → 设计加载/组合/交接 → 给出验证计划。
- **Audit**：确认范围与 revision → 盘点资产和关系 → 按 L1/L2/L3 取证 → 定位根因 → 输出整改顺序与未验证项。
- **Optimize**：先识别真实瓶颈 → 设计最小变更 → 保留必要知识和验证 → 对照验证改进效果；不以文件数减少作为唯一目标。

## 协作契约

每个被装配的专业能力应明确 Ownership、Scope、Inputs、Outputs 和 Handoff。编排者负责选择专家、裁决冲突、整合产物和最终验收。正文提及 Skill 或写入路径链接，不代表已经加载或调用。

## 完成标准

目标任务、能力边界和 Owner 明确；组件与加载/调用关系有证据；多 Skill 组合有明确的 integration owner 和验收方式；跨组件协作无未解释的循环、冲突或交接断裂；静态与运行时验证分开报告；未验证事项和剩余风险明确。
