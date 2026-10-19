---
name: ainmm-norms
description: AINMM 协作规范方法论（纯 ainmm 核心）。涵盖：协作契约（Design by Contract + 置信度路由 + 8 阶段 SOP + 偏航检测）/ memory 存放 / 验证门禁（Gate0-4）/ known-bad-patterns 陷阱清单（三层结构）/ 代码探索规范（CRG 优先——结构性代码问题先查图谱再 Grep，repo_root 必传等硬约束与降级链）/ AGENTS.md/docs/MEMORY 上下文骨架模板。当用户要「协作流程/协作契约/置信度路由/前置后置断言/SOP/memory 怎么存/Gate 验证门/AI 易踩的坑/known-bad-patterns/陷阱清单/探索代码/找调用链/影响面分析/CRG 代码图谱怎么用/AGENTS.md 怎么写/上下文骨架模板」，或问项目协作约定、验证门禁、代码探索方式选型时使用。不要用于：成熟度评估/提升（用 ainmm:ainmm-guide）、skill 使用观测报告（用 ainmm:ainmm-observation）、上下文初始化（/ainmm:init）、知识库建设（用 ainmm:ainmm-knowledge）、版本管理（用 ainmm:ainmm-versioning）、CRG 全部 30 个工具的参数/工作流/FAQ 细节（用 code-review-graph:code-review-graph，本 skill 只定何时用与硬约束）。
user-invocable: false
---

# ainmm-norms —— AINMM 协作规范方法论

项目通用协作规范方法论，跨项目适用。具体细节查 `references/`。本 skill 的 references 也是 `/ainmm:init` 生成项目机制 rules（`.claude/rules/`）的方法论骨架——init 以这里为底、往里填项目实情。

## 协作契约（Design by Contract）

执行任务四步契约：
1. **前置断言**：复述目标 + 成功标准（可验证），不模糊。
2. **置信度路由**：高 >90% 自动 / 中 60-90% 标记 / 低 30-60% 暂停问 / 极低 <30% 拒绝；越红线一律拒绝。
3. **8 阶段 SOP**：目标→状态→上下文→分块→链路→校准→验证→回写。
4. **后置断言用证据**：用 Gate 证据，不用"我觉得对了"。

**偏航信号**（触发即停，回归契约）：绕过标准 / 跳过产物 / 主观代客观 / 混淆阶段全局。

详细查 [references/collaboration-contract.md](references/collaboration-contract.md)。

## Memory 存放

- 项目经验沉淀在**项目内** `.claude/memory/`，索引是根 `MEMORY.md`（跟 repo 走、团队共享）。
- **唯一源——不写全局** `~/.claude/projects/...`（覆盖 harness 默认）。
- 详细查 [references/memory-convention.md](references/memory-convention.md)。

## 验证门禁（Gate）

任务完成前跑 Gate，用证据做后置断言：Gate1 编译/类型 → Gate2 架构审查 → Gate3 单测+覆盖率 → Gate4 集成/E2E。各 Gate 具体命令与判定查 [references/verification-gates.md](references/verification-gates.md)（按项目实际命令替换）。

## 代码探索（CRG 优先）

结构性代码问题（找定义/调用链/影响面/执行路径/测试覆盖/跨仓找码）**先查 CRG 图谱再 Grep**（token 中位省 ~65x）；非代码文本仍 Grep。硬约束：① 任何 CRG MCP 工具显式传 `repo_root=<仓库绝对路径>`（多仓工作区不传必 0 节点）；② `get_minimal_context` 先行；③ `detail_level="minimal"` 默认；④ 图谱只含已提交改动（未提交先手动 update）。降级链：图谱不可用 → Grep/Read 干活 + 问用户是否接入，确认后 **agent 自理接入**（自装 CLI、配 `.mcp.json`+`.mcp.json.example`、register+build、装 hook）。判定表、降级细节、init 生成项目 rule 的骨架见 [references/code-exploration.md](references/code-exploration.md)；**CRG 工具参数/工作流/FAQ 细节在 `code-review-graph:code-review-graph` skill**，不在此复制。

## 上下文骨架模板（AGENTS.md / docs/ / MEMORY.md）

`/ainmm:init` / `/ainmm:reorg` 生成上下文骨架时用——AGENTS.md ~100-200 行地图 + docs/README 索引 + MEMORY.md 空索引的**纯模板**（不含生成判定与装配方法论，判定在 init/reorg 命令正文，知识目录装配在 `ainmm:ainmm-knowledge`）在 [references/context-template.md](references/context-template.md)。

## 版本管理（正交模块，非本 skill 核心）

版本方法与 Gate0 版本门禁脚本是**非全员正交模块**，独立于本 skill——见 `ainmm:ainmm-versioning`（SemVer + 开发期 bump + check-version-bump.sh / check-pom-version-sync.sh）。本 skill 只保留与版本无关的 **AI 署名门禁**（commit-msg 剥离 AI trailer，默认装），脚本在 [references/scripts/check-ai-signature.sh](references/scripts/check-ai-signature.sh)。

## Known Bad Patterns（AI 易踩陷阱）

AI 容易写错的高频陷阱清单，编码/审查时对照避坑。**项目侧走三层**（init 产）：`.claude/rules/known-bad-patterns.md` 放红线精选+索引（~100 行，自动加载），完整清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`（按需读，不占常驻），骨架来自各栈插件 pitfalls reference。**三层结构约定**（为什么 rules/ 只放红线索引、完整清单下沉 pitfalls/、P0/P1/P2 分级）见 [references/pitfalls-layout.md](references/pitfalls-layout.md)。**通用陷阱骨架在各栈插件**：Java/Spring Boot 在 `java:java-coding-style` 的 `references/java-pitfalls.md`、React/antd/Tailwind 在 `react:react-coding-method` 的 `references/react-pitfalls.md`、pytest 在 `pytest:api-test-method` 的 `references/pytest-pitfalls.md`；通用协作陷阱（commit/协作/workflow）在 [references/general.md](references/general.md)。项目专属类/包名按实际栈替换。

## 规范红线

- 不凭记忆，以 reference 原文为准。
- 项目专属内容（部署/主题/架构）不在本 skill，agent 运行时 Grep 项目代码现状判断（不读项目本地 `.claude/rules/`，符合公共插件自包含原则）。

## 何时读 reference

本 skill 给规范骨架。协作契约全文在 [references/collaboration-contract.md](references/collaboration-contract.md)、memory 存放约定在 [references/memory-convention.md](references/memory-convention.md)、Gate 方法论在 [references/verification-gates.md](references/verification-gates.md)（各栈命令形态在对应栈插件的 gates reference）、陷阱三层结构在 [references/pitfalls-layout.md](references/pitfalls-layout.md)、通用陷阱在 [references/general.md](references/general.md)、代码探索规范（CRG 优先）在 [references/code-exploration.md](references/code-exploration.md)、AGENTS.md/docs/MEMORY 骨架模板在 [references/context-template.md](references/context-template.md)。版本管理属正交模块，用 `ainmm:ainmm-versioning`；CRG 工具细节用 `code-review-graph:code-review-graph`，均不在此复制。执行对应分支时按需读，不在此复制。