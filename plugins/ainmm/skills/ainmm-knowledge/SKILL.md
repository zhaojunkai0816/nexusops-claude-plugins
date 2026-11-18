---
name: ainmm-knowledge
description: 项目知识库建设与检索方法论。当用户要「建知识库/项目文档怎么组织/docs 目录怎么设计/业务知识怎么沉淀/知识地图/设计决策记下来/为什么这样设计要记录/反向填实/知识库保鲜/文档漂移检测/哪些文档过期了/文档和代码对不上/查知识库/某条规范在哪/历史裁定在哪/知识怎么查/模块知识卡片/模块卡片放哪/SOP 放哪/操作手册/运维手册/发版流程记下来/工作流程沉淀成 SOP/技术债台账怎么建/技术债怎么登记/临时实现怎么记/欠债怎么跟踪/多模块工作区/monorepo 知识库放哪/旧项目文档怎么迁移到规范结构/不按既有结构」，或问某项目该建哪些知识目录、知识放 docs 还是 wiki、知识往哪个载体分流时使用。不要用于：memory 记忆与学习事件沉淀（用 ainmm:ainmm-self-improving）、陷阱清单与 AI 协作流程纪律（用 ainmm:ainmm-norms——协作 SOP 是纪律约定不是知识文档）、成熟度评估（用 ainmm:ainmm-guide）、版本管理（用 ainmm:ainmm-versioning）、技术债风险评估本身（用 architecture:risk-review——本 skill 只管债务台账怎么建与维护）、部署/排障执行本身（用 devops:deploy / incident:incident-response——本 skill 只管流程知识怎么沉淀，不管执行）、代码结构查询（用 code-review-graph:code-review-graph，知识检索协议不查代码图谱）、日常编码中顺带提到「文档/docs」而无知识库建设意图（不加载）。
disable-model-invocation: true
---

# ainmm-knowledge —— 项目知识库建设方法论

跨项目通用。**规范结构是目标态**——知识库必须收敛到本 skill 的规范目录结构，**不以项目既有布局为默认**：旧项目的散落文档、自造目录作为「迁移来源」，由 `/ainmm:reorg` 迁进规范目录并统一命名。例外两项：「仓库即知识库」（产物本体是文档的仓，治理对象是根结构）与「外部 wiki/文档站」（仓内只留入口指针，不复制正文）。需求文档、设计文档、业务知识都是知识库的一部分，方法论统一在一个 skill。

## 两层内容

| 层 | 载体 | 管什么 |
| --- | --- | --- |
| **结构层**（知识库骨架） | [references/general-docs-layout.md](references/general-docs-layout.md) | 规范结构目标态、既有布局偏差盘点与迁移（迁移→对账→创建）、按需选组（组可裁剪但目录命名必须规范）、先例词表（五组参考结构，含模块卡片组 `modules/` 一模块一文件 + `_index.yaml`）、单仓/工作区落位 |
| **内容层**（知识方法论） | [references/knowledge-methodology.md](references/knowledge-methodology.md) | 什么知识值得沉淀、往哪个载体分流、知识文档怎么写、保鲜协议与漂移检测（`source_files`/`anchor_commit` + `nexusops-rules docs drift`）、模块卡片写法约束（防双真相源）、知识地图怎么维护、**知识检索协议**（意图分流 → 索引树收敛 → 声明式一跳 → 逐篇精排；不借代码图谱形态）、**知识文档深度契约与审计六维**（`/ainmm:knowledge` 全库整理的验收基准）、反向填实、回源与保鲜、技术债台账（`debt/`：准入判据/编号与代码标记/每笔详情文件 + README 索引/固定小节/偿还闭环/复审） |

**需求流目录**（跑 `/agile-dev` 的落点约定——真相源在 AGENTS.md「目录结构」段补丁，不产 rules 薄索引）细节在 [references/agile-docs-layout.md](references/agile-docs-layout.md)。

## 核心原则

- **规范结构优先，既有布局必须迁移**：先盘（README 指向的 wiki、根目录散 md、内嵌文档、独立文档子仓、docs/ 既有结构），但盘点目的是**识别偏差并迁移**——散落/自造目录由 `/ainmm:reorg` 归拢进规范目录、命名对齐规范词汇；不沿用自造结构、不做「就地增量」了事。外部 wiki/文档站只留指针不复制。
- **仓库即知识库**：产物本体是知识/文档的仓（文档站源码、方法论仓、插件市场这类），知识库不在 docs/ 子目录而在仓库整体——治理对象是根结构本身（README 即索引），不套「应用 + docs/」。
- **按需选组，但结构必须规范**：装哪些组由项目需要决定（按需装配保留，不套 ABCD 套餐），**选定后目录名与组织必须用先例词表的规范命名**，不保留自造结构；证据推导只决定「选哪些组」，不决定「用什么目录名」。
- **知识库落位跟多模块形态走**：单仓 → docs/ 在仓根；multi 工作区（根 git + sibling 独立 git 子仓）→ 知识库集中 workspace 根，模块仓默认不建、按需薄建（跨模块知识留工作区、模块知识留模块、接口处互链不复制）；monorepo（单 git 仓多模块）→ 同集中仓根，模块默认不建 docs/、确有独有复杂度经确认产模块级 `<module>/AGENTS.md` 薄版（嵌套按需加载）。细节（仓库布局表/模块级模板/检测信号）见 references/general-docs-layout.md「落位」节。
- **AI 产出不当事实**：反向填实的初稿一律标「AI 初稿待人工确认」；业务规则不凭代码臆断，回源查已确认知识。

## 装配与落地

盘点偏差 → 按需选组 → 迁移/创建 → 对账的完整流程（含先例词表、落位、创建动作）唯一真相源在 [references/general-docs-layout.md](references/general-docs-layout.md)。命令执行编排（交互形态/落盘时机）由 `/ainmm:initialize`、`/ainmm:reorg`、`/ainmm:knowledge` 命令正文负责，本 skill 只给方法论，不重复流程细节；`/ainmm:knowledge` 全库整理按内容层的深度契约与审计六维验收。
