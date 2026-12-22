---
name: better-harness
description: 当需要设计、审查、重构或验证完整的 Claude Code 插件 Harness 时使用，涵盖产品边界、用户入口、Command 编排、Skills、Agents、Hooks、脚本、组件归属、组合、打包和运行时效果。
---

# Better Harness（插件级 Harness）

负责完整 **Claude Code 插件**的架构与质量。插件不是一组单独看似合理的组件目录，而是一个打包后的能力系统，其用户入口、任务编排、专业方法、执行角色、自动化和依赖必须协同工作。

本 Skill 是插件级架构与审计方法的知识 Owner。它定义整体设计原则和质量判断；复杂任务的用户入口与执行流程由 Command 承担，专业组件方法由对应 Skill 维护。**每次完整插件审查都必须覆盖全插件语义关系、端到端用户路径和跨资产一致性；主题聚焦不能替代整体审查。**

## 范围与职责归属

本 Skill 负责：
- 产品边界：插件为何存在、服务哪些用户、提供什么能力，以及分发单元是什么。
- 能力地图和面向用户的入口设计，包括 Command 的必要性与编排价值。
- Command、Skill、Agent、Hook、Script 的机制选择、职责归属、组合关系、依赖方向和交接。
- 整体插件审计、架构审查、重构、打包、manifest 与 Marketplace 集成。
- 跨组件重复、可发现性、加载和运行时效果。
- 统一组件评审方法与评分口径、Command 设计、组件编排与加载模型。

需要专业组件判断时，必须通过受支持的 Skill 机制显式调用相应专家：
- **better-harness:better-skill：**Skill 设计、激活、加载和参考资料。
- **better-harness:better-agent：**Agent 角色契约、权限、上下文和委派。
- **better-harness:better-hook：**生命周期与处理器设计。
- **better-harness:better-writing：**仅审查表达方式。
- **项目级 Harness：**不属于本插件的专业范围；由 `better-project:project-context` 负责项目上下文、Rules、项目组件治理和项目级验证。本 Skill 仅负责插件级架构与组件组合。

仅在文字中提及某个 Skill，不代表它已加载。除非确实调用了专家 Skill 或明确阅读了其方法，否则不得声称完成了专家审查。

## 不可妥协的区分

1. **能力不等于组件。**先从用户结果出发，再选择组件。
2. **Command 负责编排，Skill 负责专业方法。**Command 是用户主动发起复杂任务的入口，组织阶段、委派、资源装配和验收；不复制专业知识。
3. **Agent 是有边界的执行角色。**只有独立交付物、上下文隔离、权限差异或真实并行带来收益时才创建。
4. **提及不等于调用。**Markdown 提及、路径链接或正文中的组件名称，不能证明加载、预加载、委派或执行。
5. **静态有效不等于运行时有效。**文件存在且 frontmatter 合法，不代表组件已被发现、加载、触发或产生有用结果。
6. **投影不等于重复。**不同使用者可以看到同一权威事实的不同粒度视图。只有副本被独立维护或发生漂移时才构成缺陷。
7. **一项职责，一个所有者。**使用者可以引用所有者，但不应复制完整方法或契约。
8. **不要为了对称而增加组件。**插件没有 Hook、Agent、Script 或多个 Command，也可能是正确设计。

## 产品边界

插件是分发和能力组织边界；工作流是任务执行边界。一个插件可以包含多个独立能力，也可以包含一个复杂工作流。不要强制二者一一对应。

只有在以下至少一项有明确收益时才拆分插件：
- 可以独立安装；
- 可以独立演进并采用不同发布节奏；
- 权限或运行时依赖有实质差异；
- 服务对象明显不同；
- 维护责任更清晰。

拆分前必须计算安装、配置、版本兼容和跨插件依赖带来的协调成本。如果独立分发没有价值，反而增加协调，就应合并。只负责转发调用的空壳应删除。

## 组件选择与编排

| 需求 | 优先机制 | 判断问题 |
| --- | --- | --- |
| 用户需要主动启动、具有多个决策/执行阶段的任务 | Command | 是否提供清晰入口、真实编排和验收价值？ |
| 可复用知识或任务方法 | Skill | 模型是否需要可复用的方法或领域指导？ |
| 独立执行上下文、权限或并行 | Agent | 委派是否实质改善隔离、安全或吞吐？ |
| 生命周期绑定的自动行为 | Hook | 是否必须在宿主事件发生时执行，不能依赖用户主动发起？ |
| 确定性检查或转换 | Script | 代码能否可靠确定结果？ |
| 外部服务能力 | MCP | 是否确实需要外部系统或工具？ |
| 持久项目事实和约定 | 项目上下文/规则 | 信息是否必须在项目中持续存在或约束工作？ |

**默认编排方式：**Command 作为用户入口，在主会话中理解目标和控制阶段；按需加载专业 Skill；只有必要时才委派 Agent；通过 Script 完成确定性检查；Hook 仅响应生命周期事件；最终依据产物和证据验收。

Command 的创建必须证明入口和编排价值：用户任务明确、流程可重复、阶段/风险门禁需要统一控制，且不是简单转发。Agent 的创建必须证明独立执行价值：独立目标和交付物、上下文隔离、权限差异或真实并行至少满足一项。不要为每个 Skill 配 Agent，不要为每个阶段建 Command，也不要将简单任务强制放入重型流程。

## 能力地图与归属

从插件向用户承诺的能力出发。对每项能力记录：用户任务、预期结果、维护负责人、承载组件、用户入口、依赖，以及是否已有其他组件实现。不能根据目录名称或 README 数量推断职责。

当两个组件看起来相似时，比较：
- 是否解决同一个问题；
- 是否服务同一使用者；
- 是否在同一时机执行；
- 是否使用相同决策标准；
- 是否交付相同结果；
- 删除其中一个后，另一个能否完整满足任务。

多个答案相同可能意味着职责重复。仅共享格式、协议或可复用事实，并不能证明职责重复。

## 整体插件工作流程

本 Skill 定义插件级 Harness 的架构判据、组件选择、职责归属和整体质量标准；它不重复承载完整审计执行手册。

- 完整插件审计：读取 `references/plugin-audit-method.md`，由 Command 或当前任务主会话组织全局覆盖、场景推演、关系分析和问题归并。
- 工作流阶段、工作单元、交接、失败和恢复：读取插件级架构协议及 `references/orchestration-protocol.md`。
- 统一组件评审（结构盘点、五视角、阻断项、硬门、评分锚点与 scorecard）：读取 `references/component-review-method.md`；类型面与项目面横向核对读 `references/component-review-sweep.md`；行为验证与对照评测读 `references/behavior-and-runtime-validation.md`。专项类型判据由 `better-skill`、`better-agent`、`better-hook` 承担。
- Command 设计（入口、参数、交互、阶段与门控、输出契约）：读取 `references/command-design.md`；交互与门控细节读 `references/command-design.md`。
- 组件编排（四者边界、依赖方向、组合关系、编排模式、交接与失败）：读取 `references/orchestration-protocol.md`；编排模式落地细节读 `references/component-orchestration-patterns.md`。
- 加载模型、加载域判重与载体卫生：读取 `references/loading-model.md`；项目上下文、Rules 与项目知识载体准入归 `better-project:project-context` 的 `references/carrier-placement.md`。
- Skill / Agent / Hook 专项判断：调用对应组件 Owner 的 Skill，不复制其专业方法。
- 运行时证据：读取 `references/behavior-and-runtime-validation.md`，区分静态、发现、加载、触发和结果有效性。
- 报告组织：读取 `references/report-format.md`。
- 主会话始终负责跨组件综合、冲突裁决和最终验收；专家 Skill 提供判据，Agent 只承担明确委派的独立工作。

详细审计步骤、覆盖要求和场景矩阵只在 `plugin-audit-method.md` 维护；本 Skill 负责解释这些方法应如何服务于插件架构判断。

## 机器检查边界

脚本可以确认文件存在、JSON 有效、frontmatter 结构、路径引用、重复字面内容、声明的注册项和资产清单。脚本不能判断语义职责是否重叠、组件是否有价值、工作流设计是否合理或措辞是否专业。相似度分数只能提供线索，不能作为删除决定。

只阅读当前任务所需的参考资料：
- 整体编排架构、组件准入和阶段生命周期：../../docs/orchestration-architecture.md。
- 审计顺序和关系模型：references/plugin-audit-method.md。
- 工作流契约与阶段交接：references/orchestration-protocol.md。
- 统一组件评审方法与评分口径：references/component-review-method.md。
- Command 设计与门控：references/command-design.md。
- 组件编排与组合关系：references/orchestration-protocol.md。
- 加载模型与加载域判重：references/loading-model.md。
- 报告结构：references/report-format.md。
- 运行时证据：references/behavior-and-runtime-validation.md。

## 交付物

设计任务应交付：产品定位、能力地图、入口与编排方案、归属矩阵、依赖/组合关系图、目标目录结构、完整组件内容、打包细节和验证计划。

审计任务应交付：执行摘要、范围与证据、资产清单、架构分析、按优先级排序的问题、根因、目标设计、整改顺序、验证结果和未验证风险。

不得把空占位文件当成实现交付。不得仅凭静态文件就声称运行时行为已验证。
