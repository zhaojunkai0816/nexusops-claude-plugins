---
name: ainmm-knowledge
description: 项目知识库建设方法论。当用户要「建知识库/项目文档怎么组织/docs 目录怎么设计/业务知识怎么沉淀/知识地图/设计决策记下来/为什么这样设计要记录/反向填实/知识库保鲜/文档漂移检测/哪些文档过期了/文档和代码对不上/模块知识卡片/模块卡片放哪/SOP 放哪/操作手册/运维手册/发版流程记下来/工作流程沉淀成 SOP/技术债台账怎么建/技术债怎么登记/临时实现怎么记/欠债怎么跟踪/多模块工作区/monorepo 知识库放哪/旧项目已有文档怎么治理/遵循项目既有文档结构」，或问某项目该建哪些知识目录、知识放 docs 还是 wiki、知识往哪个载体分流时使用。不要用于：memory 记忆与学习事件沉淀（用 ainmm:ainmm-self-improving）、陷阱清单与 AI 协作流程纪律（用 ainmm:ainmm-norms——协作 SOP 是纪律约定不是知识文档）、成熟度评估（用 ainmm:ainmm-guide）、版本管理（用 ainmm:ainmm-versioning）、技术债风险评估本身（用 architecture:risk-review——本 skill 只管债务台账怎么建与维护）、部署/排障执行本身（用 devops:deploy / incident:incident-response——本 skill 只管流程知识怎么沉淀，不管执行）、日常编码中顺带提到「文档/docs」而无知识库建设意图（不加载）。
---

# ainmm-knowledge —— 项目知识库建设方法论

跨项目通用。**知识库 ≠ docs/ 目录**——旧项目早有知识载体是常态：wiki、根目录散文档、代码内嵌文档、独立文档仓，甚至仓库本身就是知识库（产物即知识的仓）。一律**先遵循既有、增量治理**；确实没有且用户需要，才建 docs/。需求文档、设计文档、业务知识都是知识库的一部分，方法论统一在一个 skill。

## 两层内容

| 层 | 载体 | 管什么 |
| --- | --- | --- |
| **结构层**（知识库骨架） | [references/general-docs-layout.md](references/general-docs-layout.md) | 既有知识库发现与遵循、证据驱动推导（发现→推导→用户确认→创建）、先例词表（五组参考结构，含模块卡片组 `modules/` 一模块一文件 + `_index.yaml`）、单仓/工作区落位 |
| **内容层**（知识方法论） | [references/knowledge-methodology.md](references/knowledge-methodology.md) | 什么知识值得沉淀、往哪个载体分流、知识文档怎么写、保鲜协议与漂移检测（`source_files`/`anchor_commit` + `scripts/doc_drift.py`）、模块卡片写法约束（防双真相源）、知识地图怎么维护、反向填实、回源与保鲜、技术债台账（`debt/`：准入判据/编号与代码标记/偿还闭环/复审） |

**需求流目录**（跑 `/agile-dev` 的落点约定——真相源在 AGENTS.md「目录结构」段补丁，不产 rules 薄索引）细节在 [references/agile-docs-layout.md](references/agile-docs-layout.md)。

## 核心原则

- **既有知识库优先**：先找（README 指向的 wiki、根目录散 md、内嵌文档、独立文档子仓、docs/ 既有结构）——找到就沿用既有位置与结构做增量治理（补索引/知识地图/保鲜），不另起炉灶；归拢整合是 reorg 的活，不是装配的默认。什么都没有且用户需要，才提议建 docs/。
- **仓库即知识库**：产物本体是知识/文档的仓（文档站源码、方法论仓、插件市场这类），知识库不在 docs/ 子目录而在仓库整体——治理对象是根结构本身（README 即索引），不套「应用 + docs/」。
- **结构从项目现状长出来，不从词表里勾**：装配以扫描证据为主输入（既有结构 > 产物形态 > 领域信号），先例词表给参考命名与覆盖约束启发，项目自有目录名照样可用；推导结果经用户确认才落盘，可增删改名。
- **知识库落位跟多模块形态走**：单仓 → docs/ 在仓根；multi 工作区（根 git + sibling 独立 git 子仓）→ 知识库集中 workspace 根，模块仓默认不建、按需薄建（跨模块知识留工作区、模块知识留模块、接口处互链不复制）；monorepo（单 git 仓多模块）→ 同集中仓根，模块默认不建 docs/、确有独有复杂度经确认产模块级 `<module>/AGENTS.md` 薄版（嵌套按需加载）。细节（仓库布局表/模块级模板/检测信号）见 references/general-docs-layout.md「落位」节。
- **AI 产出不当事实**：反向填实的初稿一律标「AI 初稿待人工确认」；业务规则不凭代码臆断，回源查已确认知识。

## 装配与落地

发现既有 → 推导 → 用户确认 → 创建的完整流程（含先例词表、落位、创建动作）唯一真相源在 [references/general-docs-layout.md](references/general-docs-layout.md)。命令执行编排（交互形态/落盘时机）由 `/ainmm:initialize`、`/ainmm:reorg` 命令正文负责，本 skill 只给方法论，不重复流程细节。
