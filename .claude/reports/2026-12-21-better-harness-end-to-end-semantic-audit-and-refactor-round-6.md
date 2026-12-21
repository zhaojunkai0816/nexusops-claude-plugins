# Better Harness 端到端语义审查与第一批架构重构

- 日期：2026-12-21
- 目标仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 目标分支：`dev`
- 审查基线：`cdc871b567615c10f78ef9121ea004d71eb9cbf1b24017d1f8ff136756428bb9`
- 第一批重构提交：`57c6c99`、`5856a83`（后续最终提交以本报告所在提交为准）
- 插件资产：54 个文件；2 Commands、2 Agents、6 Skills、30 References、6 Scripts、1 Tests 文件、5 Docs 文件，以及 manifest / README
- 审查方式：全资产树盘点、跨文件语义对照、核心入口/方法/契约/脚本/测试/CI 阅读、官方平台文档核对
- 运行时边界：未执行 Claude Code 宿主测试；未运行测试或 CI

## 1. 总体判断

Better Harness 的总体产品方向是成立的：以插件级和项目级 Harness 两种审查对象为核心，通过只读审计和受控优化两个任务入口，装配专业 Skill，按需委派 Agent，并用 Script 执行确定性检查。现有组件数量没有证据表明需要机械增减。

但当前实现尚未达到“成熟的编排式插件”标准。主要差距不是缺少某个组件，而是**文档中声明的架构边界尚未完全落实到实际文件和执行入口**：

1. 两个高影响工作流 Command 没有显式禁止模型自动调用，入口控制与用户主动启动的产品语义不一致。
2. 完整审计方法同时存在于 Command、整体 Skill 和 Audit Reference，导致流程规则有多个实际维护位置。
3. 顶层架构文档、Command/Agent 决策文档和组合契约对“谁拥有架构协议、阶段交接和检查点”存在重复定义。
4. 已迁移的写作规范仍在架构文档中被描述为待迁移，造成历史状态与当前资产不一致。
5. Skill 装配被描述为工作流能力，但 Command 的装配动作、失败降级和运行时证据需要明确；静态引用不能证明 Skill 已进入上下文。
6. Agent 当前以独立复核为主；审计工作单元可以分区，但必须进一步区分“分析工作单元”和“Agent 子会话”，避免把可分区任务误解为必须新增 Agent。

本轮已完成第一批重构：显式调用保护、审计方法 Owner 收敛、架构文档权威层级明确、决策文档去重，以及新增回归测试。未运行测试，因此这些变更目前是“已修改、待验证”，不能标记为已通过。

## 2. 审查范围与覆盖

### 2.1 资产覆盖

本轮读取目标分支递归 Git Tree，确认插件共 54 个文件。覆盖的资产类别：

| 资产 | 数量 | 审查结论 |
| --- | ---: | --- |
| Manifest | 1 | 已检查；名称、版本、描述和 Marketplace source 关系一致 |
| Plugin README | 1 | 已检查；入口与能力说明基本匹配，补充显式调用语义和最新审计报告 |
| Commands | 2 | 已全文检查；发现并修复调用控制与职责重复 |
| Agents | 2 | 已检查；角色边界、tools、预加载 Skill 和交付职责基本一致 |
| Skills | 6 | 已检查主文件；插件级/项目级与组件专家的职责划分成立 |
| References | 30 | 纳入 Owner、引用、消费者和方法边界核对；重点全文检查审计、组合、运行时、报告、平台、Agent、Hook 和写作标准 |
| Scripts | 6 | 已检查脚本职责、调用方、参数/输出和相互依赖 |
| Tests | 1 | 已检查测试覆盖结构与脚本行为；新增 Command 调用策略回归用例 |
| Docs | 5 | 已检查架构、平台 Spike、迁移映射、退役经验和决策文档；发现并修复架构文档中的过期迁移状态 |
| CI | 1 | 已检查触发条件、权限、执行步骤和测试消费者 |
| Hook / MCP / LSP 配置 | 0 | 当前不存在；按产品任务判断合理，不作为缺陷 |

全资产树已盘点；核心执行路径与主要知识 Owner 已深入核对。未执行目标宿主安装/调用、Agent 工具权限探针和真实 Skill 加载验证。

### 2.2 端到端任务路径

**审计路径：**

用户显式调用 `harness-audit` → 识别插件级/项目级对象 → 调用对应 Harness Skill → 读取权威审计方法 → 盘点 → 全局语义分析 → 按需调用组件专家 / 委派 Reviewer → 运行适用静态检查 → 主会话综合 → 新建 Markdown 报告。

**优化路径：**

用户显式调用 `harness-optimize` → 确认目标分支、快照、范围和授权 → 复用同快照审计或在本工作流内完成基线 → 形成目标架构与迁移计划 → 独立架构复核 → 用户授权后分批修改 → 每批验证 → 主会话验收和报告。

**简单专业任务：**

用户直接提出 Skill 对应任务 → Claude 根据 Skill Description 或显式 Skill 调用加载专业方法 → 完成局部任务。它不应被强制包装成完整审计 Command。

上述是静态定义支持的预期路径。实际发现、调用、加载、委派和权限效果仍待宿主验证。

## 3. 已确认的问题与根因

### BH-SEM-01：工作流 Command 未限制模型自动调用

- 优先级：HIGH
- 证据：基线中的 `commands/harness-audit.md` 和 `commands/harness-optimize.md` frontmatter 只有 `description`，没有 `disable-model-invocation: true`。
- 平台依据：Claude Code 当前 Skills 文档说明，自定义 Command 与 Skill 的调用机制已合并；旧式 `commands/*.md` 仍兼容，Claude 也可以在不由用户输入斜杠命令的情况下调用。显式用户启动的工作流可使用 `disable-model-invocation: true` 控制调用方式。官方文档：<https://code.claude.com/docs/en/skills>。
- 影响：审计报告写入和优化工作流可能由模型在任务匹配时主动启动，与 README 和架构中“用户主动启动完整工作流”的语义不完全一致。
- 根因：把 Command 作为用户入口的产品约束只写在正文/README，没有映射到平台调用控制字段。
- 处理：两个 Command 均增加 `disable-model-invocation: true`；增加单元测试防止回归。
- 状态：已修改，测试未运行。

### BH-SEM-02：审计方法存在多处实际定义

- 优先级：HIGH
- 证据：基线 `harness-audit.md` 约 14.5 KB，包含大量完整审计步骤、场景要求、覆盖要求和报告约定；`skills/better-harness/SKILL.md` 又包含完整插件审计工作流程；`references/plugin-audit-method.md` 同样维护详细审计步骤。
- 影响：审计维度、场景、阶段或交付要求变更时，必须同步修改多份文件；漏改会导致 Command 和 Skill 执行策略漂移。
- 根因：虽然文件声明“Command 不应复制专业方法”，但没有将该原则落实为真实内容边界。
- 处理：将详细审计方法收敛到 `plugin-audit-method.md`；整体 Skill 保留架构判据与方法路由；Command 收敛为入口、阶段、门禁、装配和交付控制。
- 状态：第一批已修改；仍需检查优化流程和项目级方法是否存在类似重复。

### BH-SEM-03：顶层架构与详细执行契约的 Owner 不清

- 优先级：MEDIUM
- 证据：原 `orchestration-architecture.md` 声明阶段交接、组合契约和证据等级均由架构文档权威定义；`composition-contracts.md` 又完整定义输入输出、阶段推进、失败重试、状态和检查点；`command-agent-architecture.md` 另有一套编排模型和 Agent 数量决策。
- 影响：修改状态、交接或恢复规则时，可能出现架构文档、Reference 和决策文档不一致。
- 根因：没有建立架构文档、专业方法 Reference、决策记录之间的明确层级。
- 处理：明确 `orchestration-architecture.md` 拥有系统级架构、组件边界和顶层状态机；`composition-contracts.md` 拥有详细工作单元/交接/检查点契约；审计、运行时验证和报告分别由对应 Reference 持有；Command/Agent 决策文档压缩为决策记录。
- 状态：第一批已修改，仍需对完整文档交叉引用进行回归检查。

### BH-SEM-04：架构文档包含已过期的迁移状态

- 优先级：MEDIUM
- 证据：`docs/migration-map.md` 已明确将旧 `better-skill/references/writing-style.md` 迁移到 `better-writing/references/style-guide.md`；但 `docs/orchestration-architecture.md` 仍把它描述为待归并、待移除。
- 影响：维护者可能重复执行已完成的迁移，或误认为旧文件仍存在。
- 根因：迁移完成后未同步更新架构决策文档。
- 处理：更新架构文档，明确旧文件已退役，现行唯一 Owner 为 `better-writing/references/style-guide.md`；同步更新架构基线版本说明。
- 状态：已修改，待静态引用检查。

### BH-SEM-05：Skill 装配语义与执行证据仍需闭环

- 优先级：HIGH（运行时未知风险，不是已证实宿主故障）
- 证据：Command 与整体 Skill 使用“加载/调用 Skill”表述；Reference 明确区分显式调用、自动匹配、Agent 预加载和 Reference 读取，但当前仓库没有目标 Claude Code 会话日志或宿主测试证据。
- 影响：文档可能被误读为 Skill 已在指定阶段加载；专家方法缺失时的降级方式和“方法已读取”与“宿主 Skill 已调用”的状态容易混淆。
- 根因：静态装配声明、模型调用意图和宿主实际加载没有分层记录。
- 处理：新 Command 明确优先使用宿主 Skill 调用机制；不可用或无法确认时读取 Skill/Reference 文件作为方法材料，并将运行时装配标记 UNKNOWN。下一批需通过最小 Fixture 在目标宿主验证。
- 状态：文档已改，宿主验证 UNKNOWN。

### BH-SEM-06：分析工作单元与 Agent 子会话的边界需进一步产品化

- 优先级：MEDIUM
- 证据：`harness-audit` 支持按独立判断目标分区；现有 `plugin-architecture-reviewer` 是只读复核角色，`writing-reviewer` 是写作复核角色；没有专门执行分区分析的 Agent。
- 影响：大规模审计时可能出现“有分区计划但没有明确执行者/交接证据”的情况；如果简单增加 Agent，又可能引入重复分析和合并成本。
- 根因：工作单元协议已经有部分定义，但尚未用真实任务验证何时由主会话执行、何时委派子 Agent。
- 处理：不立即增加 Agent。先使用 `composition-contracts.md` 定义有界工作单元；主会话可以独立执行多个工作单元，只有隔离/权限/并行收益明确时才委派。下一阶段做单上下文与分区执行对照。
- 状态：设计原则已存在；实验待执行。

### BH-SEM-07：静态验证与运行时验证分层正确，但回归门禁覆盖有限

- 优先级：LOW / MEDIUM
- 证据：CI 运行 Python compile、插件结构/引用校验、资产盘点、Agent 静态检查、Hook 配置检查和 unittest；没有 Claude Code 宿主验证步骤。
- 影响：CI 能证明其覆盖的静态结构和脚本行为，不能证明 Command、Skill、Agent 在宿主中可发现、加载、触发或安全运行。
- 根因：仓库 CI 的职责是快速确定性验证，宿主验证需要单独环境和真实会话证据。
- 处理：保持 CI 静态定位；使用 M0 Spike 作为宿主验证计划，不把宿主验证伪装成 CI 已覆盖。
- 状态：设计合理，运行时验证仍 UNKNOWN。

## 4. 正向设计：应保留的部分

1. 两个 Command 按副作用和验收标准拆分，而不是按阶段数量拆分。
2. 插件级与项目级 Harness 使用不同的主 Skill 和审计对象，不混淆产品架构与仓库本地规则。
3. 专业 Skill 体系有明确的组件 Owner；Agent 通过 `skills` frontmatter 预加载角色所需方法。
4. 两个 Agent 工具声明仅包含 Read、Grep、Glob；文档也没有把它描述成已经验证的绝对安全边界。
5. Scripts 只做资产盘点、静态配置特征和确定性验证；语义架构判断留给主会话。
6. Hook、MCP、LSP 当前不存在与产品任务并不冲突，不应为对称性增加。
7. CI 对静态验证和 unittest 有明确调用链，且权限声明为 `contents: read`。
8. Markdown 报告归档到目标项目 `.claude/reports/`，没有引入 JSON 报告状态库。

## 5. 目标架构与知识所有权

| 层 | 权威资产 | 应拥有的内容 |
| --- | --- | --- |
| 用户任务入口与编排 | `commands/harness-audit.md`、`commands/harness-optimize.md` | 用户输入、阶段顺序、Skill/Agent/Script 路由、授权、停止、恢复和交付 |
| 系统级架构 | `docs/orchestration-architecture.md` | 产品边界、组件职责、顶层状态机、安全基线和架构决策 |
| Command / Agent 决策 | `docs/command-agent-architecture.md` | 当前组件数量决策、准入理由、复审条件；不复制完整架构 |
| 插件级专业方法 | `skills/better-harness/SKILL.md` | 插件架构判据、能力模型、组件选择和质量判断 |
| 插件审计执行方法 | `skills/better-harness/references/plugin-audit-method.md` | 全局审计步骤、关系模型、场景推演和根因归并 |
| 工作单元与交接 | `skills/better-harness/references/composition-contracts.md` | 输入输出、唯一负责人、状态、门禁、失败、幂等和恢复 |
| 运行时验证 | `skills/better-harness/references/runtime-verification.md` | 六层证据模型、宿主测试和结论等级 |
| 报告格式 | `skills/better-harness/references/report-format.md` | 报告章节、证据表达、问题与验收结构 |
| 组件专业知识 | `better-skill` / `better-agent` / `better-hook` / `better-writing` | 各自领域的详细专业方法 |
| 确定性验证 | `scripts/*`、`tests/test_scripts.py`、CI | 结构检查、盘点、脚本测试和失败传播 |

原则：每项详细规则只有一个 Owner。其他文件只保留路由、简短接口或必要投影。

## 6. 第一批已实施重构

1. 两个 Command 增加 `disable-model-invocation: true`，确保工作流只在用户显式启动时进入。
2. `harness-audit.md` 从约 14.5 KB 收敛为约 3.9 KB，保留任务边界、执行策略、阶段门禁和交付，详细审计方法归还 Reference。
3. `better-harness/SKILL.md` 删除重复的完整审计流程，改为方法 Owner 和 Reference 路由。
4. `orchestration-architecture.md` 明确系统级架构与详细执行契约的 Owner，并收敛重复的阶段检查点说明。
5. `command-agent-architecture.md` 从重复架构叙述改为简洁决策记录，官方样本详情保留在研究报告。
6. `harness-optimize.md` 明确 Skill 显式调用与无法确认加载时的降级记录。
7. `tests/test_scripts.py` 增加 Command 显式调用策略回归测试。
8. Plugin README 和仓库根 README 增加当前审计报告入口，并明确两个工作流需要用户主动启动。

## 7. 后续实施顺序

### 批次 2：完成知识 Owner 清理

- 继续检查 `harness-optimize` 与优化架构文档之间的重复。
- 检查 `orchestration-architecture.md` 中与 `composition-contracts.md`、`runtime-verification.md`、`report-format.md` 的剩余重叠。
- 将所有历史规划、已完成迁移和当前实现状态逐项对齐。
- 每项专业方法只保留一个权威正文，消费者通过短指针路由。

### 批次 3：Skill 装配和 Agent 委派的宿主验证

- 执行 `docs/m0-platform-compatibility-spike.md` 的最小 Fixture。
- 验证插件安装、Command 显式调用、Skill 调用/加载、Agent 预加载、Task 委派、脚本路径和实际工具权限。
- 保存 Claude Code 版本、操作系统、调用轨迹和可复核证据。
- 未验证项继续标记 UNKNOWN，不以静态文件存在推断成功。

### 批次 4：Agent 工作单元对照实验

- 选择一个完整插件审计任务，固定仓库快照和任务范围。
- 比较单上下文执行与分区执行。
- 记录覆盖率、遗漏、重复、交接损失、上下文压力、综合时间和最终问题质量。
- 只有存在净收益时才增加通用分析 Agent 或调整 Reviewer 角色。

### 批次 5：Script / CI 证据闭环

- 为每个脚本建立真实消费者、调用位置、输入、输出、退出码和失败传播表。
- 补充失败 fixture 和路径边界测试。
- 保持 CI 的确定性职责；宿主行为通过独立运行记录验证。
- 不把脚本静态检查称为端到端审计通过。

### 批次 6：产品化验收

- 用新用户视角检查安装、入口、描述、参数、权限、报告位置和错误提示。
- 验证插件 Marketplace 安装和目标 Claude Code 版本兼容性。
- 用真实审计和优化任务进行端到端验收。
- 更新 README、manifest、版本和支持边界，形成发布就绪结论。

## 8. 本轮验证状态

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| 最新基线读取 | VERIFIED | 已从 GitHub 重新读取 `dev` HEAD 和递归文件树 |
| 全资产文件盘点 | VERIFIED | 54 个插件文件，资产类别和数量已确认 |
| 核心文件语义审查 | COMPLETED | Commands、Agents、Skills 主文件、核心 References、Scripts、Tests、CI、README、manifest 和架构文档已核对 |
| 第一批文件重构 | MODIFIED | 变更已写入候选提交，需等待分支更新后复读 |
| 回归测试 | NOT_RUN | 本轮未执行测试命令 |
| CI | NOT_RUN | 本轮未触发或运行 CI |
| Claude Code 宿主验证 | UNKNOWN | 未执行安装、Skill 调用、Agent 委派或权限探针 |

本报告不宣称本轮测试或宿主验收通过。

## 9. 官方依据

- Claude Code Skills / custom command 调用控制：<https://code.claude.com/docs/en/skills>
- Claude Code Subagents / Skill 预加载：<https://code.claude.com/docs/en/sub-agents>
- Claude Code Plugin 机制：<https://code.claude.com/docs/en/plugins>
- 官方 Marketplace 样本研究：<https://github.com/anthropics/claude-plugins-official>
- NexusOps 官方样本对照报告：`.claude/reports/2026-12-21-official-marketplace-plugin-pattern-study.md`
