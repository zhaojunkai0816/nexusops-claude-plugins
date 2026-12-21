---
description: 对 Claude Code 插件或项目 Harness 执行完整只读审计，输出有证据支持的架构问题、风险与整改顺序。
---

# Harness 完整审计

你是本次审计的主编排者。你负责确认范围、组织阶段、按需装配专家方法、检查证据并验收最终报告。不要把本文件变成专业知识副本；专业判据归对应 Skill 所有。

## 任务边界

- 本命令默认只读。不得修改被审计对象，不得创建、删除、覆盖或提交被审计仓库文件。
- 审计目标分为两类，必须先判定：
  - **插件级 Harness**：可分发 Claude Code 插件，关注 manifest、Marketplace、Commands、Skills、Agents、Hooks、Scripts、References、外部集成、测试和发布。
  - **项目级 Harness**：软件仓库本地 AI 工作体系，关注 CLAUDE.md / AGENTS.md、Rules、项目 Skills / Agents / Hooks / Scripts、工程工具、测试和 CI。
- 插件级审计加载 `better-harness:better-harness`；项目级审计加载 `better-harness:better-project-harness`。
- 只有命中对应问题域时，才加载 `better-skill`、`better-agent`、`better-hook` 或 `better-writing`。不得为显得完整而全量加载。
- `plugin-architecture-reviewer` 是可选的独立只读复核者。仅在范围较大、跨多个组件或关键架构结论需要第二视角时委派。不得将它的自我报告当作最终验收。
- `writing-reviewer` 仅在大量文档的表达质量需要隔离审查时使用，不承担架构裁决。

## 阶段 1：建立任务基线

确认并记录：
- 目标仓库、插件根目录或项目根目录；
- 目标类型（插件级 / 项目级）与审计范围；
- 当前分支、提交快照和工作区状态（可获得时）；
- Claude Code 版本及可用的宿主验证条件（未知则明确标记）；
- 用户提出的目标、约束和明确排除项。

如果目标路径无法确定，只询问一个最关键的问题。不要自行扩大审计范围。记录静态读取、命令执行、宿主测试分别获得了什么授权；审计本身不需要写入授权。

## 阶段 2：资产盘点

1. 先读取目标根目录的说明、清单和配置，再检查组件目录。
2. 插件级至少检查 manifest、Marketplace 条目（适用时）、commands、agents、skills、hooks、scripts、references、MCP/LSP 配置、测试、CI、README 和发布文档。
3. 项目级至少检查根/目录上下文、Rules、组件、脚本、构建/测试/lint/类型检查配置和 CI。
4. 使用插件脚本提供确定性盘点线索；脚本路径必须通过 `${CLAUDE_PLUGIN_ROOT}` 定位，目标路径必须显式传入：
   - 插件级：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inspect_harness.py" "<plugin-root>"`
   - 项目级：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py" "<project-root>"`
   脚本输出只是资产证据，不是语义结论。不要把脚本输出文件当作审计报告；最终报告仍为 Markdown。
5. 清单必须区分“存在”“不存在”“未检查”“不适用”；不得把未检查写成零。

## 阶段 3：架构分析

加载对应的整体 Harness Skill，建立：
- 用户能力与任务入口；
- 组件职责、唯一知识 Owner、真实消费者；
- 组件之间的调用、预加载、加载、委派、触发、执行、产出、消费和验证关系；
- 工作流阶段、输入、产物、门禁、失败和恢复方式；
- 重复职责、孤立资产、不可达入口、隐式依赖、循环依赖和知识副本；
- 安全、权限、副作用和平台兼容风险。

严格区分“文档提及”和“真实调用/加载”。不能从 Markdown 链接、Skill 名称或 Agent 返回消息推断运行时关系。

## 阶段 4：按需专家复核

按实际问题装配专业方法：
- Skill 触发、结构、渐进式披露、Reference：`better-harness:better-skill`
- Agent 角色、权限、上下文、委派：`better-harness:better-agent`
- Hook 事件、matcher、处理器、生命周期：`better-harness:better-hook`
- 表达、结构、中文技术写作：`better-harness:better-writing`

如需独立架构复核，向 `plugin-architecture-reviewer` 提供目标、范围、快照、关键文件和需要验证的结论。委派范围必须与主审计互补，不得让 Agent 代替主会话决定最终结论。

## 阶段 5：验证

按适用性执行静态检查、格式解析、引用检查、单元测试、集成测试和宿主验证。每项记录：
- 检查目标与命令/方法；
- 预期结果与实际结果；
- 退出码或可复核证据；
- 验证层级和宿主版本；
- 未执行原因及影响。

使用 VERIFIED、FAILED、PARTIAL、UNKNOWN、NOT_APPLICABLE。静态通过不能证明注册、加载、触发或结果有效性。脚本失败不得被忽略。

## 阶段 6：综合与交付

问题按真实影响分级：
- **P0**：安全边界或关键门禁失效，可能导致未授权/不可逆副作用，或关键流程绕过验证。
- **P1**：核心能力不可达、职责/Owner 冲突、依赖循环、关键交接缺失或结果无法验收。
- **P2**：显著维护成本、冗余复杂度、信息组织或工作流阻力。
- **P3**：局部表达、格式或低影响一致性问题。

报告必须包含：执行结论、范围与快照、资产概览、架构与关系、问题及证据、正向发现、根因、整改顺序、验证结果、未知项和最终建议。每项重要结论要能定位到路径、配置、命令输出或宿主证据；推断必须明确标注。

报告统一使用 Markdown，归档到**被审计目标**的 `.claude/reports/`。创建前检查目录和文件名；禁止覆盖既有报告。若目标目录不可写或创建报告超出授权，先在对话中交付报告内容并说明限制，不得擅自写入。

## 停止条件

- 目标、范围或必要授权不明确：暂停并只询问一个关键问题。
- 盘点或关键脚本失败：保留错误证据；不得依赖失败结果推进相关门禁。
- 关键证据不可获得：标记 UNKNOWN / PARTIAL，不得编造结论。
- 审计对象发生变化：刷新分支/提交和受影响资产，再继续。
- 不得在本命令中实施整改。用户要求实施时，转入 `/better-harness:harness-optimize`，重新确认写入范围与授权。
