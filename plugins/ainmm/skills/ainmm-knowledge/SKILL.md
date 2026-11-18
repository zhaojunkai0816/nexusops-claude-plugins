---
name: ainmm-knowledge
description: 本 skill 用于项目知识库建设、审计与重构。当用户要建/整理/审计知识库、设计 docs 目录、维护知识地图/模块卡/SOP/技术债台账、检查知识保鲜与漂移，或问知识放 docs 还是 wiki 时使用。不用于 memory/学习事件、协作纪律、成熟度评估、版本管理、技术债风险评估、部署排障执行、代码结构查询；日常顺口提 docs 无建设意图不加载。
---

# ainmm-knowledge —— 项目知识库建设方法论

跨项目通用。**规范结构是目标态**——知识库必须收敛到本 skill 的规范目录结构，**不以项目既有布局为默认**：旧项目的散落文档、自造目录作为「迁移来源」，由 `/ainmm:reorg` 迁进规范目录并统一命名。例外两项：「仓库即知识库」（产物本体是文档的仓，治理对象是根结构）与「外部 wiki/文档站」（仓内只留入口指针，不复制正文）。需求文档、设计文档、业务知识都是知识库的一部分，方法论统一在一个 skill。

## 两层内容

| 层 | 载体 | 管什么 |
| --- | --- | --- |
| **结构层**（知识库骨架） | [references/general-docs-layout.md](references/general-docs-layout.md) | 规范结构目标态、既有布局偏差盘点与迁移（迁移→对账→创建）、按需选组（组可裁剪但目录命名必须规范）、先例词表（五组参考结构，含模块卡片组 `modules/` 一模块一文件 + `_index.yaml`）、单仓/工作区落位 |
| **内容层·写作主干** | [references/knowledge-methodology.md](references/knowledge-methodology.md) | 什么知识值得沉淀、往哪个载体分流、正文结构与写法、知识组织与知识地图、反向填实、回源原则、配置对方法论的影响 |
| **内容层·技术债** | [references/knowledge-debt.md](references/knowledge-debt.md) | 技术债台账 `debt/`：准入判据、编号与代码标记、详情文件 + README 索引、偿还闭环、复审 |
| **内容层·保鲜与审计** | [references/knowledge-audit.md](references/knowledge-audit.md) | 保鲜协议与漂移检测、深度契约（按文档类型）、审计六维、整理动作 |
| **内容层·检索** | [references/knowledge-retrieval.md](references/knowledge-retrieval.md) | 知识检索协议：意图分流 → 索引树收敛 → 声明式一跳 → 逐篇精排；不借代码图谱形态 |

**需求流目录**（跑 `/agile-dev` 的落点约定——真相源在 AGENTS.md「目录结构」段补丁，不产 rules 薄索引）细节在 [references/agile-docs-layout.md](references/agile-docs-layout.md)。

## 核心原则

- **规范结构优先，既有布局必须迁移**：先盘（README 指向的 wiki、根目录散 md、内嵌文档、独立文档子仓、docs/ 既有结构），但盘点目的是**识别偏差并迁移**——散落/自造目录由 `/ainmm:reorg` 归拢进规范目录、命名对齐规范词汇；不沿用自造结构、不做「就地增量」了事。外部 wiki/文档站只留指针不复制。
- **仓库即知识库**：产物本体是知识/文档的仓（文档站源码、方法论仓、插件市场这类），知识库不在 docs/ 子目录而在仓库整体——治理对象是根结构本身（README 即索引），不套「应用 + docs/」。
- **按需选组，但结构必须规范**：装哪些组由项目需要决定（按需装配保留，不套 ABCD 套餐），**选定后目录名与组织必须用先例词表的规范命名**，不保留自造结构；证据推导只决定「选哪些组」，不决定「用什么目录名」。
- **知识库落位跟多模块形态走**：单仓 → docs/ 在仓根；multi 工作区（根 git + sibling 独立 git 子仓）→ 知识库集中 workspace 根，模块仓默认不建、按需薄建（跨模块知识留工作区、模块知识留模块、接口处互链不复制）；monorepo（单 git 仓多模块）→ 同集中仓根，模块默认不建 docs/、确有独有复杂度经确认产模块级 `<module>/AGENTS.md` 薄版（嵌套按需加载）。细节（仓库布局表/模块级模板/检测信号）见 references/general-docs-layout.md「落位」节。
- **AI 产出不当事实**：反向填实的**知识文档**初稿一律标「AI 初稿待人工确认」；spec/需规不标（进度用 `metadata.status`）；业务规则不凭代码臆断，回源查已确认知识。

## 装配与落地

盘点偏差 → 按需选组 → 迁移/创建 → 对账的完整流程（含先例词表、落位、创建动作）唯一真相源在 [references/general-docs-layout.md](references/general-docs-layout.md)。命令执行编排（交互形态/落盘时机）由 `/ainmm:initialize`、`/ainmm:reorg`、`/ainmm:knowledge` 命令正文负责，本 skill 只给方法论，不重复流程细节；`/ainmm:knowledge` 全库整理按内容层的深度契约与审计六维验收。
