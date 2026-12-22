---
name: project-context
description: 当需要初始化、设计、审计、重构或治理软件项目的 AI 上下文与项目级 Harness 时使用，涵盖 CLAUDE.md / AGENTS.md、Rules、项目组件、加载关系、脚本、CI 和运行时验证。
---

# Project Context（项目上下文与 Harness 治理）

负责软件项目**本地 AI Harness**的架构与质量。审查完整系统，而不是孤立的某个文件：项目上下文、作用域规则、任务方法、委派角色、生命周期自动化、确定性脚本、测试、CI，以及它们与真实仓库的匹配情况。

## 归属边界

本 Skill 是 `better-project` 中项目上下文与项目级 Harness 的唯一统一治理入口；不再维护独立的项目级 Harness 专家 Skill。

| 相邻能力 | 唯一职责 | 本 Skill 的边界 |
| --- | --- | --- |
| `project-scaffold` | 工程骨架、技术栈、版本基线、工程工具链与质量门禁 | 只治理 AI 上下文、Rules 与项目级 Harness，不接管工程脚手架 |
| `project-knowledge` | 长期项目知识库的结构、内容、审计与保鲜 | 只定义上下文与 Harness 的载体边界；不接管 docs 知识库生命周期 |
| `better-plugin` | 插件产品架构、Manifest、组件组织、依赖、Bundle、Marketplace 与版本发布 | 需要插件设计或审查时使用其规范，不复制插件产品知识 |
| `better-harness` | 项目级、插件级与混合 Harness 的系统架构、组件协作、加载与整体评审 | 使用其协作架构和审查方法；不把 Skill / Agent / Hook 专业标准归给 Harness |
| `better-skill` / `better-agent` / `better-hook` | Skill、Agent、Hook 各自内部的专业设计标准 | 按需调用，不维护各自标准副本 |
| `better-writing` | Harness 资产表达质量 | 按需调用，不负责项目专业内容判断 |
| `project-init` / `project-new` / `project-sync` | 项目初始化、增量同步和流程编排 | Command 执行具体流程；本 Skill 提供设计判据、治理方法和验收标准 |

项目级 Harness 的初始化、组织、迁移与持续治理均归 `better-project`。本 Skill 维护方法论，Commands 负责用户触发的执行流程；不得另建平行的项目 Harness 专家入口。

## 范围

本 Skill 吸收原 `better-agent-md` 和 `better-rule` 的职责。它们关于内容放置、优化和反模式的详细指导仍保留在专门 references 中；不要重新创建独立入口 Skill。

负责：
- 根目录和目录级项目上下文，例如 CLAUDE.md 与 AGENTS.md。
- 规则准入、全局/项目作用域、优先级、所有权、冲突和加载。
- 项目级 Harness 的目标形态、载体分工、协作契约与置信度路由。
- 项目资产架构诊断、维度审查、重构动作与迁移策略。
- 知识载体准入、加载域判重与投影声明。
- 将项目 Skills、Agents、Hooks 和 Scripts 作为一个组合系统审查。
- 自动化优先决策，以及与实际构建、测试、lint、格式化和 CI 工具的对齐。
- 项目整体审计、整改和验收验证。

需要组件专项判断时，显式调用 `better-harness:better-skill`、`better-harness:better-agent` 或 `better-harness:better-hook`。只审查 Harness 资产表达时调用 `better-harness:better-writing`；项目知识库文档表达由 `better-project:project-knowledge` 的 `prose-audit.md` 负责。需要插件产品架构、Manifest、依赖或发布判断时，使用 `better-plugin:better-plugin` 的规范。文字提及不代表专家方法已加载。目标是可分发插件架构时，使用 `better-harness:better-harness` 分析其内部 Harness，使用 `better-plugin:better-plugin` 判断其产品架构。

## 核心归属模型

| 资产 | 应负责的内容 | 不应演变成 |
| --- | --- | --- |
| 根上下文 | 项目地图、关键常驻事实、导航、构建/测试入口 | 完整工程手册或全部团队标准 |
| 目录上下文 | 唯一的局部事实和约束 | 根文件的复制品 |
| Rules | 带作用域和例外的持久约束 | 通用知识库或工作流 |
| Skills | 可复用方法和任务知识 | 持久项目事实仓库 |
| Agents | 有边界的执行角色和委派契约 | 重复的方法库 |
| Hooks | 生命周期绑定自动化 | 通用工作流编排器 |
| Scripts / CI | 确定性检查和操作 | 语义设计裁判 |

资产类型本身不能决定内容放在哪里。应考虑事实来源、使用者、作用域、加载时机，以及删除副本是否会导致信息不可达。

## 工作流程

1. 明确仓库、分支/提交、技术栈、宿主及版本、目标 AI 任务和修改授权。
2. 盘点所有上下文文件、规则、Skills、Agents、Hooks、脚本、包/构建配置、格式化器、lint、类型检查器、测试、CI、生成器和相关自动化。
3. 建立资产职责表：路径、目的、使用者、作用域、加载/触发方式、负责人、独有事实、依赖和处置意见。
4. 将指令与当前源码、配置、可执行脚本、测试和 CI 对照。文档写了不代表事实成立。
5. 审查作用域和放置、过期事实、重复归属、矛盾、过度文档化、自动化缺失、组件不可达和错误加载假设。
6. 组件设计决策需要专家方法时，加载对应 Skill。
7. 将发现分类为 Harness 架构、组件设计、写作风格、工程质量或 Harness/项目不匹配。
8. 给出有证据支持的目标设计和按优先级排序的迁移计划。
9. 分批实施。每批之后检查信息丢失、引用损坏、重复副本、加载作用域变化和新依赖环。
10. 重新运行确定性检查和代表性工作流。诚实报告尚未验证的行为。

## 项目上下文放置

根上下文应回答：这是一个什么项目、主要模块在哪里、重要架构事实是什么、如何启动/构建/测试、哪些约束必须始终知晓，以及更多细节维护在哪里？

目录上下文应包含该目录独有的事实：模块结构、局部架构、特殊构建/测试入口、接口或局部约束。如果一条规则适用于多个不连续路径，应优先使用路径作用域规则，而不是在多个目录上下文文件中复制。

不要假设不同宿主对 CLAUDE.md 和 AGENTS.md 的发现或继承行为完全相同。必须验证实际宿主和版本。

完整放置与迁移方法见 `references/context-placement.md` 和 `references/context-optimization.md`。

## Rules（规则）

Rules 负责在适用任务中持续生效的约束。新增前先问：
1. 它确实是约束，而不是知识或流程吗？
2. 它是否必须跨多个任务持续生效？
3. 它是否有稳定的适用范围？
4. 它是否表达团队/项目决策，或模型无法安全推断的信息？

全局规则必须适用于不同项目，不能依赖某个仓库的路径、技术栈或工具。项目规则可以合理定义本地构建门禁、模块边界、迁移约束和团队约定。不要用全局准入标准否决项目专属规则。

每条约束应写清场景、对象、动作、完成状态和相邻例外。区分 MUST/MUST NOT、SHOULD 和 MAY。一条约束只有一个权威所有者；使用者可以引用它，但不应各自维护副本。

准入、全局/项目作用域、写作和集合治理见 `references/rule-design-and-governance.md`；rules 写法、frontmatter 与载体分工见 `references/rules-writing.md`。重构大型规则集前先阅读 `references/rule-antipatterns.md`。

## 自动化优先

客观要求优先交给确定性工具：格式化、lint、类型检查、编译、测试、schema 校验、生成文件新鲜度、依赖检查和命名不变量。上下文相关的决策、原因说明和导航使用文字表达。

如果工具已经强制执行某项行为，应记录执行机制、调用方式、配置负责人和保证范围，而不是把完整策略复制进 AI 指令。不要声称一条文字规则会被自动执行。

## 区分问题类型

- **Harness 架构：**重复归属、指令矛盾、没有使用者、交接链路损坏。
- **组件设计：**Skill、Agent 或 Hook 违反其专项设计契约。
- **插件产品设计：**插件边界、Manifest、依赖、Bundle 或发布问题；交由 `better-plugin`。
- **写作风格：**Harness 资产表达不清、冗余或不一致；已装时交由 `better-harness:better-writing`；项目知识库文档表达归 `better-project:project-knowledge`。
- **工程质量：**测试、CI、构建、lint 或运行时行为损坏，归项目工程体系负责。
- **Harness/项目不匹配：**指令与实际源码或工具相矛盾。

有必要时可以合并报告相关问题，但不要把所有工程缺陷都误分类为 Harness 缺陷。

## 证据与验收

每项发现都必须标明路径和证据：源码/配置、命令输出、测试结果、宿主追踪或可复现行为。区分观察事实与推断。静态结构通过不能证明运行时加载。只有目标归属清晰、引用可解析、确定性检查通过，并且在宿主可用时代表性任务展示预期行为，迁移才算完成。

完整审计与验收协议见 `references/project-review.md`；项目审计报告结构见 `references/project-report-format.md`；项目专项宿主/运行时验证方法见 `references/project-runtime-verification.md`；统一六层验证模型与证据结论由 `better-harness:better-harness` 的 `references/behavior-and-runtime-validation.md` 维护。

## 知识路由

- 项目 Harness 目标形态、载体分工与设计判定：`references/project-harness-target.md`。
- 协作契约、置信度路由、8 阶段 SOP 与自我提升：`references/collaboration-contract.md`。
- 架构诊断八维、重复与缺口归档：`references/project-architecture-audit.md`。
- 重构动作目录、迁移顺序、回滚与报告写法：`references/project-redesign-playbook.md`。
- 载体准入门、加载域判重、投影与引用方向：`references/carrier-placement.md`。
- Rules 写法、frontmatter 与 rules/pitfalls/ADR 分工：`references/rules-writing.md`。
- 加载层模型的唯一 Owner 在 `better-harness:better-harness` 的 `loading-model.md`；本 Skill 不复制。
