---
description: "对 Claude Code 插件或项目 Harness 执行只读审计，输出有证据支持的架构问题、风险与整改顺序。"
argument-hint: "<审计目标，如：plugins/better-harness / 当前项目只读体检>"
allowed-tools: Read, Grep, Glob, Skill, Agent, Write, TodoWrite, AskUserQuestion, Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/*), Bash(git *)
---

# Harness 完整审计

本 Command 是用户主动启动的完整审计工作流。主会话负责任务基线、全局编排、阶段门禁、证据整合和最终验收；专业审计方法由 `better-harness` Skill 及其 reference 持有。正文只写本命令的流程与门控。

## 开工

1. 用 Skill 工具加载 `better-harness:better-harness`。加载失败时读取 `${CLAUDE_PLUGIN_ROOT}/skills/better-harness/SKILL.md` 与所需 reference 作为方法材料，并把运行时 Skill 装配标记为 UNKNOWN；不得把名称提及当成已加载。
2. 用 TodoWrite 建五阶段清单：任务基线、资产盘点、全局语义分析、专家复核与验证、综合与交付。进入某阶段置进行中，完成置完成。
3. 向用户预告要拍板的点：审计范围与排除项、是否允许运行静态脚本或测试、报告落点；评审返工最多两轮。
4. 把 `$ARGUMENTS` 当自由文本读，提取目标路径、目标类型、范围、约束和授权；区分「范围」（路径、组件集合或排除项）与「主题」（关注问题）。空值时先取证仓库与插件现状；仍缺关键输入时用 AskUserQuestion 问，不静默用空值开工。
5. 收尾给下一步精确命令：需要整改时给 `/better-harness:harness-optimize <报告路径>`；已通过时说明无需下一步。

## 任务边界

- 默认只读，不得修改被审计资产。
- 允许的写入仅限被审计目标根目录 `.claude/reports/` 下新建本次 Markdown 审计报告；需要跨会话恢复时可在同目录新建最小 Markdown 检查点。不得覆盖已有报告，不得提交或修改其他文件。
- 主会话是唯一写入者；委派 Agent 只返回文本，不写文件。
- 先识别目标类型：
  - **插件级 Harness**：可分发插件、manifest、Marketplace、Commands、Skills、Agents、Hooks、Scripts、References、外部集成、测试、CI 和发布材料。
  - **项目级 Harness**：软件仓库本地上下文、Rules、Skills、Agents、Hooks、Scripts、工程工具、测试和 CI。
- 整体架构与协作分析由 `better-harness:better-harness` 负责；组件专项方法按实际问题选择 `better-harness:better-skill`、`better-harness:better-agent`、`better-harness:better-hook`、`better-harness:better-writing`，不得为形式完整而全量装配。
- 插件产品架构问题（Manifest、组件声明、插件依赖、Bundle、Marketplace、版本与发布）交 `better-plugin` 的规范；Better Harness 只分析其协作影响，不拥有这些产品约束的定义权。
- 项目级目标涉及上下文与 Rules 时，Better Harness 只分析其作用域、冲突、覆盖和协作关系；具体写作标准由目标项目或环境提供的 Owner 负责，缺失时标记未验证。

## 方法装配

需要加载 Skill 时，优先使用 Claude Code 提供的 Skill 调用机制显式调用。若当前宿主未提供该机制、调用失败或无法观察是否加载成功，则读取 `${CLAUDE_PLUGIN_ROOT}/skills/better-harness/SKILL.md` 和本任务所需 reference 作为方法材料，并将运行时 Skill 装配标记为 UNKNOWN。

- 完整 Harness 审查（L3）默认读取 `${CLAUDE_PLUGIN_ROOT}/skills/better-harness/SKILL.md`、`${CLAUDE_PLUGIN_ROOT}/skills/better-harness/references/harness-review-method.md`、`${CLAUDE_PLUGIN_ROOT}/skills/better-harness/references/behavior-and-runtime-validation.md`。
- 涉及多组件协作（L2）时追加读取 `${CLAUDE_PLUGIN_ROOT}/skills/better-harness/references/orchestration-architecture.md` 的「L2 协作审查」部分。
- 涉及单组件质量（L1）时读取 `${CLAUDE_PLUGIN_ROOT}/skills/better-harness/references/component-review-method.md`。
- 插件级目标命中 Manifest、依赖、Bundle、Marketplace 或分发问题时，按需读取 `better-plugin` 的规范；报告结构由 `harness-review-method.md` 统一维护。

## 流程总览

| 阶段 | 执行者 | 输入 | 产物 | 完成判据 | 失败去向 |
| --- | --- | --- | --- | --- | --- |
| 1 任务基线 | 主会话 | `$ARGUMENTS`、仓库现状 | 目标、类型、快照、范围、授权记录 | 目标与范围明确；快照哈希可达 | 缺关键输入：AskUserQuestion 问一次；仍缺则 BLOCKED |
| 2 资产盘点 | 主会话 + 盘点脚本 | 目标根、manifest、组件目录 | 资产与消费者清单 | 清单区分存在/未检查/不适用；脚本退出码已记录 | 脚本失败：保留错误证据，不依赖失败结果过门禁 |
| 3 全局语义分析 | 主会话 | 阶段 2 清单、方法 reference | 能力链路、Owner、场景冲突与漂移清单 | 覆盖正常/竞争/缺料/失败/恢复/未授权场景 | 证据不足：标 UNKNOWN，不编造结论 |
| 4 专家复核与验证 | 主会话 + 按需 Agent | 阶段 3 发现、机检结果 | 专家结论、机检证据、未验证清单 | 硬门与适用检查已跑并记录退出码 | 高风险结论可委派复核；返工上限 2 轮 |
| 5 综合与交付 | 主会话 | 前四阶段产物 | `.claude/reports/` 下 Markdown 报告 | 报告章节与结论状态完整；未覆盖项已披露 | 目录不可写：在对话交付并说明限制 |

## 阶段 1：任务基线

确认并记录目标仓库、目标根目录、插件级/项目级类型、分支与提交快照、审计范围、用户目标、约束、可用宿主版本和执行授权。默认范围是整个目标根；用户明确给出路径、组件集合或排除项时按该范围执行，未覆盖部分写入报告；用户只给出主题或关注点时，覆盖目标根并以该主题为重点。无法确认目标或关键范围时，用 AskUserQuestion 只问必要问题，不猜路径。

审计读取、运行静态脚本、执行测试和宿主测试是不同动作。按当前授权分别处理；不得把允许读取解释为允许执行任意仓库代码。

## 阶段 2：资产盘点

先读目标 README、manifest、Marketplace 条目和架构入口，再按阶段 1 确定的范围盘点全部组件与消费者。覆盖适用的 Commands、Skills、Agents、Hooks、Scripts、References、MCP/LSP 配置、测试、CI、文档和发布材料。

可使用目标已有的确定性盘点工具。Better Harness 自带工具仅适用于其声明的边界：

- 插件级：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inspect_harness.py" "<plugin-root>"`
- 项目级：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py" "<project-root>"`

清单区分存在、不存在、未检查和不适用。脚本输出是盘点证据，不是语义结论；文字提及不证明调用、加载、委派或运行时关系。

## 阶段 3：全局语义分析

按已装配的主 Harness 方法和审计 reference 建立全局能力模型。至少追踪：

- 产品承诺、真实用户任务和可发现入口；
- 用户意图 → 入口 → 编排 → 专业方法 → 执行者/工具 → 产物 → 消费者 → 验收 → 用户结果；
- 每项职责的唯一 Owner、实际消费者和依赖方向；
- 触发、加载、预加载、委派、执行、产出、消费、验证之间的真实关系；
- 输入、输出、权限、副作用、阶段门禁、失败、部分完成、重试和恢复；
- README、manifest、组件、references、scripts、tests、CI 和架构文档之间的矛盾与漂移。

覆盖范围按阶段 1 确定。范围未被用户限定时，每轮审查整个目标插件或项目的语义完整性；用户只指定主题或关注点时，覆盖目标根并以该主题为重点。用户明确限定路径或组件集合时，只覆盖指定范围并读取必要接口信息，在报告中披露未覆盖范围。推演正常、相邻竞争、输入缺失、专业能力不可用、验证失败、部分完成恢复和未授权副作用场景。明确区分观察事实、推断和 UNKNOWN。

## 阶段 4：专家复核与验证

- 对明确命中的组件问题装配对应专家 Skill；不重复维护专家方法。
- 高风险架构结论按需委派 `better-harness:harness-architecture-reviewer`；大范围表达审查委派 `better-harness:writing-reviewer`；组件集合评审委派 `better-harness:component-reviewer`，并把它返回的报告文本由主会话落盘。委派时写清六项交接：目标、输入路径与范围、输出契约、完成判据、停止条件、允许改动范围（评审类为空）。Agent 返回后按 `PASS` / `FAIL` / `BLOCKED` / `SKIP` 分流，不采信自报完成。
- 优先使用目标仓库自身验证工具和 CI。不得把 Better Harness 的自检脚本当作任意插件的通用验证器。
- 对 Better Harness 自身可使用：
  - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/component-check/check.py" "<plugin-root>"`
  - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_agent.py" "<plugin-root>/agents"`
  - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validate.py" --root "<plugin-root>" --marketplace-root "<repository-root>"`
  - 对实际存在的 Hook 配置逐个运行 `${CLAUDE_PLUGIN_ROOT}/scripts/validate_hooks_config.py`。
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

报告结构与结论状态按 `harness-review-method.md` 执行。报告使用 Markdown，写入目标项目 `.claude/reports/`；写入前检查目录和文件名，禁止覆盖。若目录不可写，直接在对话交付并说明限制。

## 停止条件

- 目标、范围或必要授权不明确：暂停并用 AskUserQuestion 问关键问题。
- 盘点或关键脚本失败：保留错误证据，不得依赖失败结果通过相关门禁。
- 关键证据不可获得：标记 UNKNOWN / PARTIAL，不得编造结论。
- 仓库快照变化：刷新基线并重新检查受影响资产和关系。
- 用户要求实施整改：结束只读审计，转入独立优化任务；重新确认写入范围和授权。
