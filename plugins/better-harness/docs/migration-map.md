# 迁移映射：旧版 Better Harness 到当前架构

本映射记录原始 31 文件导出包如何体现在重新设计后的插件中。原导出包含组件专项方法；新架构调整知识归属，但不会把合并当成丢弃知识的许可。

**迁移方式：**内容经过审阅并在新的所有者位置重新编写，而不是逐字节复制。目标是在移除过时组件假设、明确插件/项目边界的同时，保留决策标准、失败经验、示例和验证边界。本文件是语义迁移映射，不是校验和级别的归档副本。

## 包元数据

| 旧来源 | 当前归属 | 处理方式 |
| --- | --- | --- |
| .claude-plugin/plugin.json | plugins/better-harness/.claude-plugin/plugin.json | 将 manifest 身份、版本、描述和作者元数据带入 Marketplace 插件清单；当前包元数据遵循当前插件 schema。 |

## 保留的专项方法

| 旧来源 | 当前归属 | 处理方式 |
| --- | --- | --- |
| better-agent/SKILL.md | skills/better-agent/SKILL.md | 保留并重组角色契约、必要性测试、Skill 预加载、权限/上下文检查、协作和优化 |
| better-agent/references/agent-configuration.md | skills/better-agent/references/agent-configuration.md | 保留并扩展逐字段配置和宿主验证指导；增加当前插件 Agent 字段限制 |
| better-agent/references/review-cases.md | skills/better-agent/references/review-cases.md | 保留十个审查案例 |
| better-hook/SKILL.md | skills/better-hook/SKILL.md | 保留并重组五种工作模式和跨模式工程原则 |
| better-hook/references/design.md | skills/better-hook/references/design.md | 保留机制选择、事件语义、matcher 和生命周期标准 |
| better-hook/references/implementation.md | skills/better-hook/references/implementation.md | 保留执行契约、注册、脚本工程和红线 |
| better-hook/references/optimization.md | skills/better-hook/references/optimization.md | 保留并扩展性能、状态、锁、去重和缓存准入 |
| better-hook/references/review.md | skills/better-hook/references/review.md | 保留生命周期、契约、安全威胁模型和反模式审查 |
| better-hook/references/verification.md | skills/better-hook/references/verification.md | 保留四级验证、失败案例、兼容性和结论等级 |
| better-skill/SKILL.md | skills/better-skill/SKILL.md | 扩展并保留；详细编写步骤移入独立 reference |
| better-skill/references/design-criteria.md | skills/better-skill/references/design-criteria.md | 保留 |
| better-skill/references/loading-and-patterns.md | skills/better-skill/references/loading-and-patterns.md | 保留 |
| better-skill/references/platform.md | skills/better-skill/references/platform.md | 作为版本敏感指导保留 |
| better-skill/references/review-cases.md | skills/better-skill/references/review-cases.md | 保留七个审查案例 |
| better-skill/references/writing-style.md | skills/better-writing/references/writing-standard.md | 从 Skill 写作风格泛化为跨组件风格 |

## 合并后的项目级方法

| 旧来源 | 当前归属 | 处理方式 |
| --- | --- | --- |
| better-agent-md/SKILL.md | project-context | 整合上下文所有权、作用域和优化 |
| better-agent-md/references/content-placement.md | project-context/references/context-placement.md | 保留 |
| better-agent-md/references/optimization-method.md | project-context/references/context-optimization.md | 保留 |
| better-rule/SKILL.md | project-context | 整合规则准入、作用域、写作、所有权和集合治理 |
| better-rule/references/rule-antipatterns.md | project-context/references/rule-antipatterns.md | 保留十四种反模式 |
| better-harness/SKILL.md | project-context 与 better-harness | 项目级盘点、所有者、组合、审计和验收职责迁入 project-context；插件产品边界、能力地图、包架构和分发职责归 better-harness |
| better-harness/references/report-format.md | better-harness/references/harness-review-method.md；project-context/references/project-report-format.md | 通用审查报告基线归 Harness Review；项目专属字段由 project-context 维护 |
| better-harness/references/behavior-and-runtime-validation.md | better-harness/references/runtime-verification.md；project-context/references/project-runtime-verification.md | 六层验证模型与证据结论由通用 Reference 唯一维护；项目级 Reference 只保留项目上下文、规则继承、脚本、测试和 CI 的专项验证方法 |
| better-plugin/SKILL.md | better-harness | 整合产品边界、能力地图、组件选择、所有权、组合和依赖接线 |
| better-plugin/references/audit-method.md | better-harness/references/harness-review-method.md | 通用化为 L3 整体 Harness 审查方法；插件交付仅作条件适配 |
| better-plugin/references/contract-design.md | better-harness/references/orchestration-architecture.md | 通用化组件协作、执行单元与交接契约 |

## 已退役的 Command 材料

原 `better-command` Skill 和其三个参考文件不会恢复为当前组件或入口。处置方式如下：

| 旧来源 | 处置 |
| --- | --- |
| better-command/SKILL.md | 退役；可复用的任务入口、编排、授权和失败原则分散到当前 Harness 方法中 |
| better-command/references/command-configuration.md | 不作为当前指导保留，因为命令专属路径和字段已不适用于当前架构 |
| better-command/references/invocation-and-arguments.md | 可复用的参数到决策映射、参数最小化、解析、路径和输入不完整原则保留在 docs/retired-command-lessons.md |
| better-command/references/review-cases.md | 可复用的失败即停止、无空转发层、无虚假参数、禁止盲目重试和避免僵化仪式等经验保留在 docs/retired-command-lessons.md |

Command 专属文件位置、frontmatter、可见性和调用方式主张，刻意不作为当前平台指导保留。

## 新增材料

- project-context：统一项目级治理入口，包含独立审计报告和运行时验证。
- better-writing：跨组件写作风格审查，与领域正确性分离。
- agents/writing-reviewer.md：用于大范围风格审查的隔离只读执行角色。
- 确定性脚本和测试：资产盘点、Agent 检查、插件整体检查、Hook 配置结构检查，以及 frontmatter/引用验证。

## 已知源材料限制

原始导出文档提到了辅助脚本，但没有包含实际 `scripts/` 目录内容。因此本实现提供的是新编写的确定性脚本，不声称迁移了无法取得的旧脚本实现。


## 2026-12-22：Reference 收敛与知识 Owner 调整

本节记录当前 dev 分支的后续收敛，不改变上文对原始 31 文件导出包的历史说明。

| 原 Reference | 当前归属 | 处理 |
| --- | --- | --- |
| better-writing/references/style-guide.md、chinese-technical-writing.md | better-writing/references/writing-standard.md | 合并通用表达基准与中文技术表达要求；不再维护第二套通用风格规范 |
| better-writing/references/component-writing.md、operational-writing.md | better-writing/references/harness-asset-writing.md | 合并组件资产写法与 AI 执行型文档规范；文体偏好不作为全局硬门 |
| better-writing/references/user-facing-writing.md、readme-and-report-writing.md | better-writing/references/human-facing-writing.md | 合并用户可见文本、README 与报告表达；报告 schema 仍归领域 Owner |
| better-writing/references/operational-writing-examples.md、user-facing-writing-examples.md、review-examples.md | better-writing/references/writing-examples.md | 合并案例，保留来源、边界和正反例 |
| better-writing/references/project-context-writing.md | project-context/references/context-placement.md、carrier-placement.md、rules-writing.md | 项目上下文、载体和规则写作归项目 Harness；通用表达留在 Better Writing |
| better-harness/references/component-orchestration.md、composition-contracts.md | better-harness/references/orchestration-architecture.md | 合并并通用化组件协同、工作单元、交接、状态、门禁和恢复协议 |
| better-harness/references/command-design-gates.md | better-harness/references/command-design.md | 合并 Command 入口、交互、门控与交付规范 |
| better-harness/references/component-review-evaluation.md、runtime-verification.md | better-harness/references/behavior-and-runtime-validation.md | 合并行为评测与运行时验证；证据结论保持独立于静态评分 |

上述为 2026-12-22 早期收敛时的历史快照，不代表当前 Reference 清单。当前 Better Harness 的 Reference 以 `skills/better-harness/SKILL.md` 的路由表为准。

本次变更只调整 Better Writing、Better Harness 与 Better Project Harness 的知识组织和引用；不改变 Agile Dev 的工作流、角色、状态机或门禁。


## 2026-12-22：Harness 通用化与 Reference Owner 重整

本轮将 Better Harness 的核心对象从“插件审计”调整为“跨组件 Harness 协作”。当前 Reference 及唯一知识域如下：

| 当前 Reference | 唯一知识域 | 迁移说明 |
| --- | --- | --- |
| `harness-review-method.md` | L3 整体 Harness 审查、证据组织与报告规范 | 由原 `plugin-audit-method.md` 通用化重写；插件交付内容仅作为条件适配 |
| `component-review-method.md` | L1 单组件结构与质量评审 | 不承担跨组件组合判断 |
| `component-review-sweep.md` | L2 跨组件协作审查 | 覆盖项目上下文/Rules 与可执行组件之间的关系 |
| `orchestration-architecture.md` | 组件职责、依赖、组合、交接、状态、门禁和恢复 | 由原编排协议通用化重写 |
| `command-design.md` | Claude Code Slash Command 平台适配 | 不作为所有宿主通用 Command 规范 |
| `loading-model.md` | Claude Code 加载行为与载体卫生 | 宿主外推必须重新验证 |
| `behavior-and-runtime-validation.md` | 行为、运行时和证据验证 | 通用证据模型，平台执行器按宿主适配 |

原 `plugin-audit-method.md` 退役，内容迁入 `harness-review-method.md`；原 `orchestration-protocol.md` 与 `component-orchestration-patterns.md` 的当前协作知识统一由 `orchestration-architecture.md` 承载。Reference 数量保持七份，不为目录对称新增资产。
