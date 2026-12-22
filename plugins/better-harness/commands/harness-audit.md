---
description: 对 Claude Code 插件或项目 Harness 执行完整只读审计，输出有证据支持的架构问题、风险与整改顺序。
---

# Harness 完整审计

本 Command 是用户主动启动的完整审计工作流。主会话负责任务基线、全局编排、阶段门禁、证据整合和最终验收；专业审计方法由对应 Harness Skill 及其审计 Reference 持有。

## 任务边界

- 默认只读，不得修改被审计资产。
- 唯一允许的写入是：在被审计目标根目录的 `.claude/reports/` 下新建本次 Markdown 审计报告。不得覆盖已有报告，不得提交或修改其他文件。
- 先识别目标类型：
  - **插件级 Harness**：可分发插件、manifest、Marketplace、Commands、Skills、Agents、Hooks、Scripts、References、外部集成、测试、CI 和发布材料。
  - **项目级 Harness**：软件仓库本地上下文、Rules、Skills、Agents、Hooks、Scripts、工程工具、测试和 CI。
- 整体架构与协作分析由 `better-harness:better-harness` 负责；项目级上下文、Rules 和工程规范由 `better-project:project-context` 提供专业方法。两者不是互相替代关系。
- 专家方法按实际问题选择：`better-skill`、`better-agent`、`better-hook`、`better-writing`。不得为形式完整而全量装配。
- `harness-architecture-reviewer` 仅在大范围或高风险跨组件问题需要独立只读复核时委派；`writing-reviewer` 仅用于大规模表达审查。Agent 输出不是最终验收。

## 方法装配规则

需要加载 Skill 时，优先使用 Claude Code 提供的 Skill 调用机制显式调用对应 Skill。若当前宿主未提供该机制、调用失败或无法观察是否加载成功，则读取对应 `SKILL.md` 和本任务所需 Reference 作为方法材料，并将运行时 Skill 装配标记为 UNKNOWN；不得把名称提及、Markdown 链接或路径存在描述成已加载。项目级方法由 `better-project` 插件提供：只有在当前仓库包含 `plugins/better-project/skills/project-context/` 时，才可用该仓库路径作为读取回退；其他环境无法读取时应标记方法不可用，不得回退到旧插件路径。

完整 Harness 审查（L3）默认读取：
- `skills/better-harness/SKILL.md`
- `skills/better-harness/references/harness-review-method.md`
- `skills/better-harness/references/behavior-and-runtime-validation.md`

涉及多组件协作（L2）时追加读取 `skills/better-harness/references/component-review-sweep.md` 与 `skills/better-harness/references/orchestration-architecture.md`。涉及单组件质量（L1）时读取 `component-review-method.md`。项目级目标还应读取 `plugins/better-project/skills/project-context/SKILL.md` 与其 `project-review.md`，由项目 Owner 判断上下文和 Rules 的专业质量；插件级目标只在命中 Manifest、安装、打包或分发问题时读取相应交付规范。报告结构由 `harness-review-method.md` 统一维护。

## 执行策略

完整覆盖不等于必须创建多个 Agent，也不等于按文件平均分区。根据目标规模、关系复杂度、证据保留能力和上下文容量选择单上下文或分区执行。

- 单上下文能够完整保留证据并完成综合时，主会话直接完成，不生成无意义的中间报告。
- 需要分区时，按独立判断目标划分工作单元，例如专业 Skill 体系、Command/Agent 编排、Script/CI 接线；不得按文件逐个拆分。
- 每个工作单元必须有固定仓库快照、明确边界、输入、独立交付和验收条件。只有隔离上下文、权限边界或真实并行有收益时才委派 Agent。
- 子执行者只交付本范围证据和结论；主会话负责全局关系、跨单元冲突、覆盖核对和最终报告。
- 不允许多个执行者同时写入最终报告。
- 需要跨会话恢复时，才在目标项目 `.claude/reports/` 创建最小 Markdown 检查点；恢复前重新核对仓库快照和受影响证据。不得声称宿主支持未经验证的自动跨会话编排。

## 阶段 1：任务基线

确认并记录目标仓库、目标根目录、插件级/项目级类型、分支与提交快照、审计范围、用户目标、约束、可用宿主版本和执行授权。无法确认目标或关键范围时，只询问一个必要问题。

审计读取、运行静态脚本、执行测试和宿主测试是不同动作。按当前授权分别处理；不得把允许读取解释为允许执行任意仓库代码。

## 阶段 2：资产盘点

先读取目标 README、manifest、Marketplace 条目和架构入口，再盘点全部组件与消费者。覆盖适用的 Commands、Skills、Agents、Hooks、Scripts、References、MCP/LSP 配置、测试、CI、文档和发布材料。

可使用目标已有的确定性盘点工具。Better Harness 自带工具仅适用于其文档声明的边界：
- 插件级：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inspect_harness.py" "<plugin-root>"`
- 项目级：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py" "<project-root>"`

清单区分存在、不存在、未检查和不适用。脚本输出是盘点证据，不是语义结论；文字提及不证明调用、加载、委派或运行时关系。

## 阶段 3：全局语义分析

严格按照已装配的主 Harness 方法和审计 Reference 建立全局能力模型。至少追踪：

- 产品承诺、真实用户任务和可发现入口；
- 用户意图 → 入口 → 编排 → 专业方法 → 执行者/工具 → 产物 → 消费者 → 验收 → 用户结果；
- 每项职责的唯一 Owner、实际消费者和依赖方向；
- 触发、加载、预加载、委派、执行、产出、消费、验证之间的真实关系；
- 输入、输出、权限、副作用、阶段门禁、失败、部分完成、重试和恢复；
- README、manifest、组件、References、Scripts、Tests、CI 和架构文档之间的矛盾与漂移。

每轮必须审查整个目标插件或项目的语义完整性。用户指定主题只能作为重点，不得缩小整体覆盖。推演正常、相邻竞争、输入缺失、专业能力不可用、验证失败、部分完成恢复和未授权副作用场景。明确区分观察事实、推断和 UNKNOWN。

## 阶段 4：专家复核与验证

- 对明确命中的组件问题装配对应专家 Skill；不重复维护专家方法。
- 对高风险架构结论按需委派独立只读 Agent。主会话必须检查其证据和范围，不采信自报完成。
- 优先使用目标仓库自身验证工具和 CI。不得把 Better Harness 的自检脚本当作任意插件的通用验证器。
- 对 Better Harness 自身可使用：
  - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_agent.py" "<plugin-root>/agents"`
  - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validate.py" --root "<plugin-root>" --marketplace-root "<repository-root>"`
  - 对实际存在的 Hook 配置逐个运行 `validate_hooks_config.py`。
- 测试、构建和宿主验证只有在获得相应授权且环境可用时才执行。否则读取与当前快照匹配的 CI 证据，或标记 UNKNOWN。
- 每项验证记录目标、方法、快照、宿主版本（适用时）、实际结果、退出码/证据和限制。静态通过不得升级为运行时 VERIFIED。

## 阶段 5：综合与交付

先按根因和用户影响归并问题，不按文件逐项罗列。报告至少包含：

1. 总体结论和最重要风险；
2. 仓库、分支/提交、目标类型、范围和覆盖声明；
3. 资产与能力概览；
4. 端到端路径及跨组件关系；
5. 按优先级排序的问题，每项含 ID、路径、原始证据、影响、根因和整改建议；
6. 正向发现与应保留设计；
7. 目标架构与分阶段整改顺序；
8. 已执行验证、未执行验证、UNKNOWN 和恢复条件。

报告的通用结构与结论状态按 `harness-review-method.md` 执行；项目级报告若有项目 Owner 的专属要求，只追加项目适配字段，不复制或覆盖通用证据规则。报告使用 Markdown，写入目标项目 `.claude/reports/`；写入前检查目录和文件名，禁止覆盖。若目录不可写，直接在对话交付并说明限制。

## 停止条件

- 目标、范围或必要授权不明确：暂停并询问一个关键问题。
- 盘点或关键脚本失败：保留错误证据，不得依赖失败结果通过相关门禁。
- 关键证据不可获得：标记 UNKNOWN / PARTIAL，不得编造结论。
- 仓库快照变化：刷新基线并重新检查受影响资产和关系。
- 用户要求实施整改：结束只读审计，转入独立优化任务；重新确认写入范围和授权。
