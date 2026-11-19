---
name: ainmm-norms
description: AINMM 协作规范方法论：协作契约（Design by Contract + 置信度路由 + 8 阶段 SOP + 偏航检测）/ memory 存放（本地记忆 + 团队知识分流判据）/ 机器私有信息收口（`project.local.yaml`）/ 验证门禁 Gate0-4 / known-bad-patterns 陷阱清单三层结构 / 代码探索方式选型与图谱硬约束（怎么查用 code-review-graph:code-review-graph）/ AGENTS.md·docs·MEMORY 上下文骨架模板。当用户要「协作流程/协作契约/置信度路由/SOP/memory 怎么存/记忆进不进 git/绝对路径等个人信息怎么处理/project.local.yaml/Gate 验证门/陷阱清单/known-bad-patterns/代码探索方式怎么选/图谱使用硬约束/AGENTS.md 怎么写/上下文骨架模板」，或问项目协作约定、验证门禁、代码探索方式选型时使用。不要用于：成熟度评估（用 ainmm:ainmm-guide）、观测报告（用 ainmm:ainmm-observation）、初始化（/ainmm:initialize）、知识库建设（用 ainmm:ainmm-knowledge）、版本管理（用 ainmm:ainmm-versioning）、记下来/沉淀经验/学习事件（用 ainmm:ainmm-self-improving）、探索代码/找调用链/影响面分析/CRG 30 工具参数/工作流细节（用 code-review-graph:code-review-graph，本 skill 只定何时用与硬约束）。
user-invocable: false
---

# ainmm-norms —— AINMM 协作规范方法论

项目通用协作规范方法论，跨项目适用。具体细节查 `references/`。本 skill 的 references 也是 `/ainmm:initialize` 生成项目机制 rules（`.claude/rules/`）的方法论骨架——initialize 以这里为底、往里填项目实情。

## 协作契约（Design by Contract）

执行任务四步契约：
1. **前置断言**：复述目标 + 成功标准（可验证），不模糊。
2. **置信度路由**：高 >90% 自动 / 中 60-90% 标记 / 低 30-60% 暂停问 / 极低 <30% 拒绝；越红线一律拒绝。
3. **8 阶段 SOP**：目标→状态→上下文→分块→链路→校准→验证→回写。委派型任务另做待确认点决策收账（§3.1：子代理只报，主会话逐条定并记台账——有交付卡记 `.claude/delivery/<id>/DECISIONS.md`，无卡记 `.claude/specs/DECISIONS.md`）；未完成工作与技术债条目按 §3.2 记录（背景/现状/为什么/选项与建议/回退/证据齐全，多级标题不用表格，todo 只放未完成事项）。
4. **后置断言用证据**：用 Gate 证据，不用"我觉得对了"。

**偏航信号**（触发即停，回归契约）：绕过标准 / 跳过产物 / 主观代客观 / 混淆阶段全局。

详细查 [references/collaboration-contract.md](references/collaboration-contract.md)。

## Memory 存放（本地个人工作记忆）

- 项目经验沉淀在**项目内** `.claude/memory/`，索引是根 `MEMORY.md`——**两者 gitignore，本地个人工作记忆**（不跟 repo 走、不团队共享、跨机器不同步；个人工作态才进 memory）。
- **团队级知识不进 memory**：先过知识库准入三判据（长期有效/代码表达不了/唯一真相源），命中即落归属载体（known-bad-patterns/pitfalls、docs ADR/domain/services…），memory 至多留 type: reference 指针——分流判据详见 [references/memory-convention.md](references/memory-convention.md)。
- **唯一源——不写全局** `~/.claude/projects/...`（覆盖 harness 默认，收在项目目录内，同样只在本机）。
- 机器私有信息（仓外参考仓绝对路径、工具绝对路径、连接信息/凭据）不进任何记忆/入库文档——收口 `project.local.yaml`（KEY + 入库模板 `project.example.yaml`），生成物一律引用 KEY。

详细查 [references/memory-convention.md](references/memory-convention.md)。

## 验证门禁（Gate）

任务完成前跑 Gate，用证据做后置断言：Gate1 编译/类型 → Gate2 架构审查 → Gate3 单测+覆盖率 → Gate4 集成/E2E。各 Gate 具体命令与判定查 [references/verification-gates.md](references/verification-gates.md)（按项目实际命令替换）。

## 代码探索（CRG 优先）

结构性代码问题（找定义/调用链/影响面/执行路径/测试覆盖/跨仓找码）**先查 CRG 图谱再 Grep**（token 中位省 ~65x）；非代码文本仍 Grep。

硬约束：
- ① 任何 CRG MCP 工具显式传 `repo_root=<仓库绝对路径>`（多仓工作区不传必 0 节点；项目侧速查真相源 = `.claude/code-review-graph.yaml` 的 `repo_root`/`repos` + `project.local.yaml` 里 `REPO_<仓库名大写>` KEY）。
- ② `get_minimal_context` 先行。
- ③ `detail_level="minimal"` 默认。
- ④ 图谱只含已提交改动（未提交先手动 update）。

降级链：图谱不可用 → Grep/Read 干活 + 问用户是否接入，确认后 **agent 自理接入**（自装 CLI、配 `.mcp.json`+`.mcp.json.example`、register+build、装 hook）。

**项目侧不产 `.claude/rules/code-exploration.md`**——原则/硬约束浓缩进 AGENTS.md「代码探索」段，repo_root 实际值在 yaml 与 `project.local.yaml`（机器私有，不入 git）；判定表、降级细节、项目侧承载见 [references/code-exploration.md](references/code-exploration.md)；**CRG 工具参数/工作流/FAQ 细节在 `code-review-graph:code-review-graph` skill**，不在此复制。

## 上下文骨架模板（AGENTS.md / docs/ / MEMORY.md）

`/ainmm:initialize` / `/ainmm:reorg` 生成上下文骨架时用——AGENTS.md ~100-200 行地图 + docs/README 索引 + MEMORY.md 空索引（本地记忆）+ `project.local.yaml(.example)`（机器私有信息收口）+ `PREREQUISITES.md`（环境预装清单）的**纯模板**。

模板不含生成判定与装配方法论（判定在 initialize/reorg 命令正文，知识目录装配在 `ainmm:ainmm-knowledge`），在 [references/context-template.md](references/context-template.md)。

## 版本管理（正交模块，非本 skill 核心）

版本方法与 Gate0 版本门禁是**非全员正交模块**，独立于本 skill——见 `ainmm:ainmm-versioning`（提交规范 + 版本纪律 + CHANGELOG 生成三层一体；发版推导 `nexusops-rules version plan`；Gate0 `nexusops-rules version check`：freeze / bump 存在性 / pom 同步，项目 hook 薄入口 version-gate.sh）。

本 skill 只保留与版本无关的 **AI 署名门禁**（commit-msg 剥离 AI trailer，默认装）与 **提交门禁**（pre-commit 调 `nexusops-rules commit`），脚本在 [references/scripts/check-ai-signature.sh](references/scripts/check-ai-signature.sh) / [references/scripts/commit-gate.sh](references/scripts/commit-gate.sh)。

## Known Bad Patterns（AI 易踩陷阱）

AI 容易写错的高频陷阱清单，编码/审查时对照避坑。**项目侧走三层**（initialize 产）：`.claude/rules/known-bad-patterns.md` 放红线精选+索引（~100 行，自动加载），完整清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`（按需读，不占常驻），骨架来自各栈插件 pitfalls reference。

**三层结构约定**（为什么 rules/ 只放红线索引、完整清单下沉 pitfalls/、P0/P1/P2 分级）见 [references/pitfalls-layout.md](references/pitfalls-layout.md)。

**通用陷阱骨架在各栈插件**（`java:java-coding-style` / `react:react-coding-method` / `vue:vue-coding-method` / `autotest:pytest-api-autotest` 的 pitfalls reference）；通用协作陷阱（commit/协作/workflow）在 [references/general.md](references/general.md)。项目专属类/包名按实际栈替换。

## 规范红线

- 不凭记忆，以 reference 原文为准。
- 项目专属内容（部署/主题/架构）不在本 skill，agent 运行时 Grep 项目代码现状判断（不读项目本地 `.claude/rules/`，符合公共插件自包含原则）。

## 何时读 reference

本 skill 给规范骨架，执行对应分支时按需读以下 reference，不在此复制：

- 协作契约全文：[references/collaboration-contract.md](references/collaboration-contract.md)。
- memory 存放与本地化分流约定：[references/memory-convention.md](references/memory-convention.md)。
- Gate 方法论：[references/verification-gates.md](references/verification-gates.md)（各栈命令形态在对应栈插件的 gates reference）。
- 陷阱三层结构：[references/pitfalls-layout.md](references/pitfalls-layout.md)。
- 通用陷阱：[references/general.md](references/general.md)。
- 代码探索规范与项目侧承载：[references/code-exploration.md](references/code-exploration.md)。
- AGENTS.md/docs/MEMORY/机器私有信息/PREREQUISITES 骨架模板：[references/context-template.md](references/context-template.md)。

版本管理属正交模块，用 `ainmm:ainmm-versioning`；CRG 工具细节用 `code-review-graph:code-review-graph`，均不在此复制。