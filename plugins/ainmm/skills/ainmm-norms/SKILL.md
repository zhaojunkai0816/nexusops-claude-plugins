---
name: ainmm-norms
description: "AINMM 协作规范方法论：协作契约、memory 存放、机器私有信息收口、Gate0-6、陷阱清单结构、代码探索方式选型、AGENTS.md/docs/MEMORY 骨架模板。当用户要「协作流程、协作契约、置信度路由、SOP、memory 怎么存、project.local.yaml、Gate 验证门、陷阱清单、代码探索方式怎么选、AGENTS.md 怎么写」时使用。不用于：成熟度评估（ainmm:ainmm-guide）、观测报告（ainmm:ainmm-observation）、初始化（/ainmm:initialize）、知识库建设（knowledge:knowledge-layout）、版本管理（project:version-management）、探索代码/找调用链（code-review-graph:code-review-graph）。"
user-invocable: false
---

# ainmm-norms —— AINMM 协作规范方法论

项目通用协作规范方法论，跨项目适用。具体细节查 `references/`。本 skill 的 references 也是 `/ainmm:initialize` 生成项目机制 rules（`.claude/rules/`）的方法论骨架——initialize 以这里为底、往里填项目实情。

## 协作契约（Design by Contract）

执行任务四步契约：
1. **前置断言**：复述目标 + 成功标准（可验证），不模糊。
2. **置信度路由**：高 >90% 自动 / 中 60-90% 标记 / 低 30-60% 暂停问 / 极低 <30% 拒绝；越红线一律拒绝。
3. **8 阶段 SOP**：目标→状态→上下文→分块→链路→校准→验证→回写。委派型任务待确认点收账（§3.1）与待办/技术债记录格式（§3.2）见 [references/collaboration-contract.md](references/collaboration-contract.md)，不在此复制。
4. **后置断言用证据**：用 Gate 证据，不用"我觉得对了"。

**偏航信号**（触发即停，回归契约）：绕过标准 / 跳过产物 / 主观代客观 / 混淆阶段全局。

详细查 [references/collaboration-contract.md](references/collaboration-contract.md)。

## 记忆（本地）

- 记忆约定写在项目 `AGENTS.md`「记忆」段（模板见 [references/context-template.md](references/context-template.md)），**不另产 rules 文件**。
- 要点：索引 `MEMORY.md` + 正文 `.claude/memory/` 均 gitignore；团队级知识落 rules/pitfalls/docs；机器私有信息收口 `project.local.yaml`。

## 验证门禁（Gate）

任务完成前跑 Gate，用证据做后置断言：编译/类型（Gate1）→ 架构约束（Gate2）→ 单元测试（Gate3）→ 集成/E2E（Gate4）；AC 样例变异（Gate6）是条件门。性能验证由 `performance` 插件按发布/里程碑节奏执行。各 Gate 具体命令与判定查 [references/verification-gates.md](references/verification-gates.md)——项目侧命令一律走 `scripts/` 脚本入口，规则只写入口不写裸命令。

## 代码探索（CRG 优先）

结构性代码问题（找定义/调用链/影响面/执行路径/测试覆盖/跨仓找码）**先查 CRG 图谱再 Grep**（token 中位省 ~65x）；非代码文本仍 Grep。硬约束、判定表与降级链见 [references/code-exploration.md](references/code-exploration.md)，不在此复制。

**项目侧不产 `.claude/rules/code-exploration.md`**——原则/硬约束浓缩进 AGENTS.md「代码探索」段；repo_root 实际值在 `.claude/code-review-graph.yaml` 与 `project.local.yaml`（机器私有，不入 git）。**CRG 工具参数/工作流/FAQ 细节在 `code-review-graph:code-review-graph` skill**，亦不在此复制。

## 载体分工（单一真相源，不重复）

同一条事实只留一个载体；其他载体只写一行指针，不复述值。判据：删掉其中一处后仍能通过指针到达 → 那处就是重复，删。

| 信息类型 | 唯一载体 | 其他载体只能写 |
| --- | --- | --- |
| 技术栈 / 版本 / 依赖 / 目录 / 起测命令 | `AGENTS.md` | 「见 AGENTS.md 某节」，不写值 |
| 每任务都要守的机制约束（Gate / 契约 / memory / 红线） | `.claude/rules/*.md` | AGENTS.md 一行指针 |
| 完整陷阱与判例 | `.claude/pitfalls/*.md` | rules 只留红线精选 + 索引 |
| memory 条目（事实与索引） | `MEMORY.md` + `.claude/memory/` | rules 只写存放约定，不写条目 |
| 详细知识 / 方法论 | `docs/` 或插件 skill | AGENTS.md / rules 只给入口 |

完整判据——加载域判重、五类重复、投影声明、条件加载、跨工具真值源、写前四问与验收——见 [references/context-layering.md](references/context-layering.md)。生成与对账都按该文判：`initialize` 不把 rules 红线条目抄进 AGENTS.md；`update` 发现双写提议删副本改指针，不做「两边对得上」式同步。

## 上下文骨架模板（AGENTS.md / docs/ / MEMORY.md）

`/ainmm:initialize` / `/ainmm:reorg` 生成上下文骨架时用——AGENTS.md ~100-200 行地图 + docs/README 索引 + MEMORY.md 空索引（本地记忆）+ `project.local.yaml(.example)`（机器私有信息收口）+ `PREREQUISITES.md`（环境预装清单）的**纯模板**。

模板不含生成判定与装配方法论（判定在 initialize/reorg 命令正文，知识目录装配在 `knowledge:knowledge-layout`），在 [references/context-template.md](references/context-template.md)。

## 版本管理（正交模块，非本 skill 核心）

版本方法与 Gate0 版本门禁是**非全员正交模块**，独立于本 skill——见 `project:version-management`（提交规范 + 版本纪律 + CHANGELOG 生成三层一体；发版推导 `nexusops-rules version plan`；Gate0 `nexusops-rules version check`：freeze / bump 存在性 / pom 同步，项目 hook 薄入口 version-gate.sh）。

本 skill 保留与版本无关的两件默认装，脚本在 [references/scripts/check-ai-signature.sh](references/scripts/check-ai-signature.sh) / [references/scripts/commit-gate.sh](references/scripts/commit-gate.sh)：

- **署名校验 + 溯源注入**：commit-msg——原生 AI 署名放行、只提醒编造身份；`rules.provenance.enabled: true` 时注入 Provenance-Session。
- **提交门禁**：pre-commit 调 `nexusops-rules commit`。

## Known Bad Patterns（AI 易踩陷阱）

AI 容易写错的高频陷阱清单，编码/审查时对照避坑。**项目侧走三层**（initialize 产）：`.claude/rules/known-bad-patterns.md` 放红线精选+索引（~100 行，自动加载），完整清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`（按需读，不占常驻），骨架来自各栈插件 pitfalls reference。

**三层结构约定**（为什么 rules/ 只放红线索引、完整清单下沉 pitfalls/、P0/P1/P2 分级）见 [references/pitfalls-layout.md](references/pitfalls-layout.md)。

**通用陷阱骨架在各栈插件**（`java:java-coding-style` / `react:react-coding-method` / `vue:vue-coding-method` / `autotest:pytest-api-autotest` 的 pitfalls reference）；通用陷阱（commit / workflow）在 [references/general.md](references/general.md)，协作偏航指向 collaboration-contract。项目专属类/包名按实际栈替换。

## 规范红线

- 不凭记忆，以 reference 原文为准。
- 项目专属内容（部署/主题/架构）不在本 skill，agent 运行时 Grep 项目代码现状判断（不读项目本地 `.claude/rules/`，符合公共插件自包含原则）。

## 何时读 reference

本 skill 给规范骨架，执行对应分支时按需读以下 reference，不在此复制：

- 协作契约全文：[references/collaboration-contract.md](references/collaboration-contract.md)。
- 上下文分层与载体卫生：[references/context-layering.md](references/context-layering.md)（加载域判重、投影声明、条件加载、验收四测）。
- Gate 方法论：[references/verification-gates.md](references/verification-gates.md)（各栈命令形态在对应栈插件的 gates reference）。
- 陷阱三层结构：[references/pitfalls-layout.md](references/pitfalls-layout.md)。
- 通用陷阱：[references/general.md](references/general.md)。
- 代码探索规范与项目侧承载：[references/code-exploration.md](references/code-exploration.md)。
- AGENTS.md/docs/MEMORY/机器私有信息/PREREQUISITES 骨架模板：[references/context-template.md](references/context-template.md)。
- 退役契约登记表：[references/retired-contracts.md](references/retired-contracts.md)（旧政策/机制 → 现行口径与检测签名；上下文增量同步对账与 repo-lint 共读）。

版本管理属正交模块，用 `project:version-management`；CRG 工具细节用 `code-review-graph:code-review-graph`，均不在此复制。