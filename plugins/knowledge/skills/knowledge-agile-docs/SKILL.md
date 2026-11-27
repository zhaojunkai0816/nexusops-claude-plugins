---
name: knowledge-agile-docs
description: 敏捷需求流文档落点：requirements/spec/backlog 分层、AGENTS.md 目录段补丁、全局架构篇与技术 spec 产出规约。当用户要「需求流文档落点、技术 spec 怎么写、story 交付设计、AGENTS.md 目录结构段」时使用。不用于知识库结构装配（knowledge:knowledge-layout）、内容写法（knowledge:knowledge-writing）。
---

# 敏捷需求流文档落点约定

> 本 skill 负责需求流组的 docs 装配：需求流目录落点约定 + AGENTS.md 目录段补丁。规范结构装配、选组与落位见 `knowledge:knowledge-layout`；内容写法见 `knowledge:knowledge-writing`。

> 与 agile-dev 命令的交接点：agile-dev 各角色读项目根 `AGENTS.md`「目录结构」段「文档落点」小节拿落点（本文件「AGENTS.md 目录段补丁」节产出的约定，initialize 敏捷形态产物）——**不产 `.claude/rules/docs-convention.md` 薄索引**（真相源唯一化；存量该文件由 `/ainmm:update` 提议迁移合并后删除）。

## 文档库分层（确认需要需求流目录才建）

```
docs/
├── README.md          # 文档库索引（目录级路由，非逐文件枚举；枚举交给 `nexusops-rules docs index` 标记段或子目录 README，骨架模板见 `knowledge:knowledge-layout` 的「docs/README.md 骨架」节）
├── requirements/      # 需规（产品视角，跑需求流才建）
│   └── epic-<kebab>/
│       ├── _index.md           # epic 概览（可选，多个 feature 时建）
│       └── feature-<kebab>/
│           └── story-<简短标识>.md   # 用户故事 + AC + 业务规则（不变量 + 字段约束表）+ 非目标；文头 `metadata.id` 带稳定 ID（如 `order-003`，全小写），AC/R 标签随 ID 小写（标识符规则见 product-design:product-design-method 的 requirements-lifecycle 第十二节）
├── spec/              # 技术 spec：目录镜像 requirements（epic-<kebab>/feature-<kebab>/），禁平铺
│   └── epic-<kebab>/
│       └── feature-<kebab>/
│           ├── _baseline.md           # feature 共享基线（按需：≥2 story 共享非平凡设计）
│           └── story-<简短标识>.md    # story 交付设计（每 story 必产）
├── flows/             # 域级关键链路时序图（设计稿→已校准，规约见下）
├── architecture/      # 全局架构篇（首篇，料齐即产）+ 子系统蓝图——属应用设计组，同勾才建
│   └── <子系统>/<主题>.md
└── backlog/           # 需求池（未确认要做）
```

**工程产物（tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/**——docs/ 保持纯文档容器，过程产物与文档资产分离；**技术 spec（plan）是文档资产落 `docs/spec/`**（spec 合规门的对照基准，跟 repo 走不随工作空间清理）。

## 知识库准入判据（docs/ 全目录通用，写任何知识文档前先过）

**三条全过才进 docs/，任一不过归其该去的位置**——过程态混进知识库是最常见的污染形态（批次计划/待确认处置/调研基线冒充知识）：

1. **长期有效**：三个月后仍有人读。挡掉——批次计划、任务清单/开发顺序（执行用 → 仓库根 `TODO.md`，见载体分流）、待确认项处置、决策前调研基线（实读源码的能力盘点之类，决策落定即价值归零）。
2. **代码表达不了**：注解 / OpenAPI / DDL / 构建文件 / 代码图谱里没有。挡掉——端点清单、字段表、列字典、错误码对照、依赖树、技术栈版本、配置键、模块树（真相源分别是代码/OpenAPI、迁移脚本、pom/构建文件、CRG）。
3. **唯一真相源**：该内容只此一家，别处引用不重抄。挡掉——跨文件互抄的复述（契约↔spec 字段互抄、全局篇↔spec 落位互抄、域总览↔域文件）。

**派生现状的处理**：需要清单时直接查源（OpenAPI/Swagger、DDL、构建工具、CRG）——不写、不生成、不落盘。docs 只留行为语义、对外承诺、决策与理由。自检：删掉文档后能从源拿到同样的清单 → 不写。

## 产出按载体分流 + 文件名内容语义

- **一份文档一个载体职责**——各载体该装什么看项目 docs 地图（AGENTS.md 目录段）与本文件各产出规约，架构产出禁整块塞单一文件兜底：
  - 技术决策 → `decisions/` ADR（横切/架构级）或 spec 决策行（story 级，退役仪式蒸馏）。
  - 业务规则/不变式 → `domain/`。
  - 机制/算法详设 → `architecture/<子系统>/<主题>.md` 子系统蓝图（存量 `design/` 目录经 update 迁移）。
  - 契约语义（行为/错误/幂等/兼容承诺/所有权）→ `services/` 或地图等价载体；端点/字段/错误码清单 → 直接读代码/OpenAPI，不写、不生成。
  - 字段级 schema 与接口 → 代码表达（types/schema/OpenAPI——判据 2 挡字段镜像进 docs）。
  - 任务清单/开发顺序（执行用）→ 仓库根 `TODO.md`（勾选制，不进 docs/）。
  - 批次映射/目录树规划 → 工作空间。
  - **「本文件已承担 XX 职责、后续补产」式兜底收纳不成立**——产出发生时就装进归属载体，地图声明了的知识目录不空转排期。
- **文件名 = 内容语义**（域/主题/链路/story 标识），**禁里程碑/版本/日期标签**（`mvp-v1.md`、`xxx-v2.md`、`blueprint-final.md` 这类——文件名是检索入口，里程碑名三个月后没人知道里面是什么，也没法原地演进）；版本/批次/状态进文头元信息行，文档原地改，历史归 git。
  - **ADR 例外**：`decisions/` 用 `adr-YYYYMMDD-<slug>.md`（日期是决策时点的稳定标识不是里程碑标签，且不编号——删篇不重排/不留空洞）。
  - **债务详情例外**：`debt/` 的详情文件用 `debt-YYYYMMDD-<域>-<3位序号>-<slug>.md`（登记日期是稳定标识；台账 `README.md` 只做索引，每笔债务有详情记录——默认一笔一文件，同模块可合并）。

## 过程态与未决态零残留

- **待确认点/遗留风险**：不写进任何 docs/ 文档——随产出返回调用方，由主会话处置并记台账；一条一行。
  - 台账落点：有交付卡 → `.claude/delivery/<id>/DECISIONS.md`；无交付卡 → `.claude/specs/DECISIONS.md`；同一任务只写一处。无卡任务的决策需要跨会话/跨人可见或长期留档 → 先建交付卡（或蒸进 `docs/` / ADR），再记。
  - 处置：能自主定的主会话直接定并记理由/回退；需用户拍板的问清。
  - 拍板后结论折进归属载体（取舍理由去向分账见「技术 spec 产出规约」技术决策节）；epic 收尾仍未决的，产品级开放题转 `docs/backlog/`，实现细节级直接删。
  - 编码前每条待确认/风险必须已处置，不留无人管的条目。
- **批次计划**：交付编排过程态，落工作空间，不进 docs/。
- **调研基线**：只服务当次拍板，留工作空间。
- **退役仪式**：epic/批次交付完成的收尾固定步骤：
  - ①过程态从 docs/ 清出（git 历史留底），知识文档零「待确认」字样。
  - ②flows 设计稿按码校准翻「已校准」。
  - ③契约文档清空字段镜像：端点/字段/错误码以代码/OpenAPI 为唯一真相源，`services/` 只留行为语义、对外承诺与所有权；设计期字段/表结构落 `.claude/delivery/<id>/DESIGN.md`（过程产物，不搬 docs），清单直接读源、不重建（组织细则见 `java:java-api-design` 契约产出物组织节）。
  - ④取舍理由蒸馏——域级语义取舍进 services/ 语义卡片、数据形态取舍进 data-model/ 决策节（只搬决策与理由，不搬字段表/列字典）、横切/架构级进全局篇或 ADR（去向分账见「技术 spec 产出规约」）。
  - ⑤**正向沉淀对账**——本轮产出该沉的知识（决策/规则/机制详设/契约语义/概念）逐项核已落归属载体（分流判据见上「产出按载体分流」），锁在 spec/单体里的搬移归位、排期沉淀承诺不认；派生现状（端点/字段/列/依赖）不作为沉淀项。

## 各层职责一句话

| 目录 | 视角 | 产谁 | 何时产 |
| --- | --- | --- | --- |
| `docs/requirements/` | 产品 | `/agile-dev:design` 的 product-manager | 定稿需规落盘 |
| `docs/spec/` | 技术 + 呈现 | `/agile-dev:director` 技术链的 architect（经主会话落盘） | 目录镜像 requirements（`epic-<kebab>/feature-<kebab>/`，禁平铺）；**story 交付设计每 story 必产**（自包含实现切片，规约见下）；**feature 共享基线按需**（同目录 `_baseline.md`，≥2 story 共享非平凡呈现/交互/契约设计时建）——字段约束取值在 story 字段约束表，spec 引用 `R<n>` 不重抄 |
| `docs/flows/` | 技术 | architect 产设计稿 | 域级关键链路命中触发规则时（规约见下）；dev 收尾退役仪式按码校准 |
| `docs/architecture/` | 架构 | architect（经主会话落盘） | 全局架构篇料齐即产（见下节）；子系统蓝图随时 |
| `docs/backlog/` | 待办 | 产品 | 未确认要做的需求暂存 |

命名规则：

- epic/feature 用 kebab-case。
- story 文件名 `story-` 前缀 + 简短标识（英文 kebab 或中文短语均可，同 feature 文件夹内不重复）。
- **文件名不承载 ID（禁 `story-<域>-<NNN>`，如 `story-todo-001`），稳定 ID 只进 `metadata.id`（全小写）**。
- spec 目录镜像 requirements（`docs/spec/epic-<kebab>/feature-<kebab>/`），story 交付设计与需规 story **同名**——镜像路径即对应关系，正文不另写来源指针。
- feature 共享基线固定 `_baseline.md`。

## 全局架构篇产出规约（`docs/architecture/` 的首篇）

全局架构要求与每 story 的 spec 是两层：**全局篇跨需规长期演进（改一处全局生效），spec 跟 story 走（一 story 一份）**——不混写，spec 只引用全局篇不复制。

**方法论接线（MANDATORY，先加载再动笔）**：本规约只定义落点、准入与内容最低集合，**不替代架构方法论**。产出前加载 `architecture:explore`——按其强制共享门（`architecture-contract` + `evidence-model` + `diagramming:diagram-format-selection`）与场景路由产出：有代码现状用 `architecture:system-modeling`，无代码目标态用 `architecture:c4-modeling`，需要干系人视图用 `architecture:stakeholder-views`。

图格式按 `diagramming:diagram-format-selection` 选型，图源文件落盘、正文引用路径。architecture / diagramming 未启用或加载失败 → **不硬写纯文字清单**，交接语标注「架构方法论未接入，全局架构篇待 architect 补产（需启用 architecture + diagramming 插件）」。

**内容清单**（技术标准引用不重写，业务上下文撑起的决策才是正文）：

- 领域划分与模块边界（业务域 → 模块/聚合落位）
- 通用契约指针（错误响应/分页/鉴权约定——指向代码/OpenAPI 与 services/ 行为语义，不重抄）
- 横切决策（鉴权体系/多租户/审计/幂等基线）
- 非功能基线（性能/安全/可观测要求）
- 技术栈与分层：**引用项目初始化标准**（`project:new` 的 references / 项目 AGENTS.md），只记项目特有偏离
- **视图与证据索引**：L0/L1/L2 视图的图源路径 + 证据/未知项摘要（节点/边字段语义以 `architecture:explore` 共享门为准，不在本文件复制）

**全局篇不是架构产出的默认垃圾桶**——story 级决策、字段级 schema、批次映射、**任务清单/开发顺序（→仓库根 `TODO.md`）**、待确认点不进全局篇（分流判据见「知识库准入判据」产出按载体分流节）。

### 不合格判定（出现即返工）

只有文字清单没有 L1 系统上下文 + L2 容器/模块视图；图只在聊天回复里、无图源文件；节点/边缺 `state` / `confidence` / `sourceRefs`；现状与目标态混画不标注；把 story 级决策、字段级 schema、批次计划、待确认点塞进全局篇。

### 出生时机（料齐即产，不赌固定时点）

判定规则一条——**技术骨架已定 + 业务全景可得（PRD/backlog/原型/需求文档在项目里）→ 产；缺一样 → 跳过留给下一个有时机的入口**：

| 入口 | 行为 |
| --- | --- |
| `/project:new` 初始化收尾 | 扫项目业务文档：有 → 加载 `architecture:explore`（目标态蓝图，节点 `state=proposed/target`）产出并落盘（目录未建则首篇落盘即建）；没有 → 跳过，交接语标注「全局篇待首个需规 architect 补产」 |
| architect（每需规） | 有 → 读并对齐出 spec（偏离叫停/提修订）；缺失 → 加载 `architecture:explore`（现状证据模型 + 目标态视图），按**业务全景（PRD/backlog/原型 + 本需规）+ 技术标准**补产，再出本需规 spec |

### 演进

后续架构变更走 `docs/decisions/` ADR + 更新全局篇，不另起炉灶。

## 技术 spec 产出规约（自包含交付设计 + 按需共享基线）

spec 分两层，落镜像目录 `docs/spec/epic-<kebab>/feature-<kebab>/`（目录名与 requirements 逐字一致，**禁平铺**）：**story 交付设计每 story 必产**（`story-<简短标识>.md`，与需规 story 同名、不跟 `<域>-<NNN>` ID）；**feature 共享基线按需**（同目录 `_baseline.md`，仅同 feature ≥2 story 共享非平凡呈现/交互/契约设计时建，不塞空壳）。

**内容分账：设计本体自包含叙述，字段级引用知识库；共享内容只在基线写一次**——读者不必追 3 个以上链接就能看懂本 story 核心链路怎么做、为什么跑得通，共享呈现/契约允许一跳引用同目录基线节锚点。

**机械样板不进基线**：覆盖矩阵说明、基线文头格式、机械契约说明（如「以 Controller 为准」）等跨 feature 通用样板放 `docs/spec/README.md`，各基线只留一行指针；同一段样板在 ≥3 个基线出现 = 双源违规，`harness-hygiene.py` 的 `spec-duplicate` 会报。

- **文头元数据（三键信封，机器可校验）**：`name` / `description` / `metadata`；`metadata.type` 为 `spec-baseline` 或 `spec-story`，`layer`（`feature` / `story`）/ `status`（`draft` / `in_progress` / `implemented`）/ `originSessionId`（必填）。
  - `sources`：`story` 层至少含 `../../../requirements/epic-<kebab>/feature-<kebab>/story-x.md`；`feature` 层含共享该基线的 ≥2 个 story 路径。
  - `domain`：定义域级 D 时必需，写小写域前缀如 `pde`。
  - story 文件名与文头以 story 同语义标识；与需规的对应由镜像路径和 `sources` 承载，正文不重复声明；同目录引用基线用 `[_baseline.md](_baseline.md)`。
- **不写来源/要点抬头**：正文禁写「设计真相源 / 来源：xxx / 设计要点见… / 本文件只记…」式抬头行——spec↔需规对应由镜像路径与 `sources` 表达，相关文档按同一路径规则自动可达；正文直接从「范围边界」开始，确有内容需引时只在用到它的那一节一跳引用（基线节锚点 / 契约 / 知识库具体节），引用后再抄正文 = 返工。
- **决策定义格式固定**：表行 `| 编号 | 结论 | 理由与被否备选 | 关联 |`（两层同形），供 `grep` / 脚本提取；决策 ID 不抄进 frontmatter（正文表是唯一定义处）。

## story 交付设计（每 story 必产）

- **背景与链接**：一行目标（不重抄 AC、不列来源路径；与需规的对应由镜像路径和 `sources` 承载，确有内容需引时在用到它的那一节一跳引用）。
- **范围边界**：本 story 做什么、明确不做什么、与兄弟 story 的边界（防 Extra 与漏做）。
- **核心链路设计**（主体，自包含）：关键编排的时序/步骤叙述，含失败分支语义与状态转换——「先什么后什么、失败会怎样、并发/竞态怎么兜」在此讲完整。**复杂链路必配图**（mermaid 时序图或状态表，设计期标「设计稿」），命中任一：跨层调用 ≥3 跳 / 异步链路 / 状态机转换 / 跨域交互。仅本 story 消费的编排图内嵌 spec；域级多 story 共享的链路落 `docs/flows/`（见下节）并在 spec 引用。
- **分层落位**：本 story 触达的类/方法/文件清单（不复述全局架构篇、不复述其他 story 的落位）。
- **契约与模型引用**：字段级（字段表/DDL）是过程设计切片，落 `.claude/delivery/<id>/DESIGN.md`（时间戳目录，规约见 agile-dev 的 `references/delivery-workspace.md`），**不写进 spec/docs**；spec 只写行为级语义（幂等性/失败码含义/生效时序）与决策，引用 DESIGN 路径。实现后以代码/OpenAPI/迁移脚本为唯一真相源。
- **技术决策**（一行一项自包含）：结论 + 一句理由 + 被否备选一句，不引外部决策文件、不留裸结论。
  - **一次拍板一条 D**：不逐条实现规则编号，常规细节不编号；story 级 `<STORY-ID>-D<n>` 定义在本行，代码/测试引用编号、不引章节号。
  - **去向分账**（不新设决策分组）：域级语义→`docs/services/` 契约语义卡片（决策与理由，不搬字段表）；数据形态→`docs/data-model/` 决策节（不搬列字典）；横切/架构级→全局架构篇或 ADR；域规则→`docs/domain/` 不变式。
  - **蒸馏**：spec 只留一句话，退役仪式做。
- **技术债与临时实现**：按项目 debt 台账规则逐条登记（ID、成因与取舍、影响、偿还与证据），无则显式写「无」。
- **分工与验收锚点**：前端/后端/自动化测试各自边界；性能目标与热点路径（有指标照抄来源、无指标且命中热点列待确认、确认无敏感链路明写）；**不适用节省略，不写 N/A 占位**。

## feature 共享基线（按需，不是完整设计）

仅当同 feature ≥2 story 共享非平凡设计时建，只装跨 story 稳定、可单源表达的内容：

- 跨 story 稳定的呈现/交互结构（页面布局、字段顺序/分组/空态/文案；字段约束引用 `R<n>` 不重抄取值）。
- 共享状态机与共享边界态。
- 共享契约与模型指针（不重抄字段表）。
- 跨 story 生效的技术决策与非功能基线（**一开始就跨 story 共享的**决策用 `<DOMAIN>-D<n>`，全域连续编号、新增前 grep 该域取 max+1，定义只在基线一处；story 级决策上收基线保持原 ID；story spec 引用 D 编号 + 节锚点，不重抄）。

**不装**：story 级落位、单 story 决策、批次计划、AC/R 取值。**偏离规则**：story 需要偏离基线时，写成 story 级技术决策（结论 + 理由 + 回退）并标「基线待同步」，退役仪式统一校准；不允许只改 story 不改基线。**呈现归属**：跨 story 稳定呈现规格进基线（组件/令牌级上收项目 `DESIGN.md`），探索稿/单次设计稿留 `.claude/specs/<specId>/`，story spec 不写「呈现详设附录节」。

**反面清单（出现即返工）**：

- 通篇电报体引用串（`D5 时序`/`INV-xx` 连缀）而无自包含链路叙述。
- 复杂异步/状态机链路无图无状态表。
- 取舍只有裸结论无理由。
- 非平凡决策无 D 编号 / 代码引章节号。
- 字段表镜像。
- 空节 N/A 占位。
- 共享呈现/交互/契约在每个 story spec 重抄。
- feature 基线塞进 story 级落位或批次计划。

## flows 关键链路产出规约（docs/flows/<链路名>.md + README 索引）

域级关键链路的运行时图示——多 story 共享同一条运行时链路时（登录全链/异步投递链/双凭证轮换链之类），链路图 `docs/flows/` 一份供各 story spec 引用；仅单 story 消费的编排图内嵌 spec 不单开文件。目录语义沿 `knowledge:knowledge-layout` 的业务知识组 `flows/` 行（业务如何流转：场景→链路），本节是需求流生产侧规约（触发/形态/校准），两处不重复定义。

- **触发**（architect 出 spec 时判定）：域级链路 + 复杂度命中任一（跨层 ≥3 跳 / 异步 / 状态机 / 跨域交互）即画；CRUD 单表直通不画（注解与代码图谱已表达）。
- **形态**：mermaid 时序图（关键失败分支用 alt 标注语义，如防探测分支）+ 文头元信息（场景一行 + 溯源链接：story/契约/域知识 + **校准状态：`设计稿`｜`已校准（<日期>）`**）。
- **生命周期**：设计期随 spec 出草图（状态=设计稿）；实现合入后 dev 收尾**退役仪式**按码校准（类名/配置/分支核对）翻「已校准」——校准不欠账，欠账链路在退役仪式清单显式列出。
- **索引**：`docs/flows/README.md` 一行一链路（链路名 → 文件 → 校准状态）。索引完整性由 `nexusops-rules docs check` 的 `docs-flow`（ERROR）机检——新增链路文件必须在 README 登记，缺行即拦。

**目录 README 固定两段式**（索引是路由，不是枚举）：
- 每个有文件的目录放一份 `README.md`：§1 介绍/规范（人写、稳定）+ §2 索引（`## 索引` 段，`nexusops-rules docs index` 生成的目录内文件清单，`--check` 拦漂移）。spec / decisions / debt 同规则，目录 README 自己维护自己的清单。
- 根 `docs/README.md` 用 `index.root_mode: directories`（≥ 5.3.0）只列目录并链到各目录 README（介绍取 §1 首句）；requirements 的层级与状态索引由各 epic 的 `_index.md` 承担（需求真相源）。
- 手维护的目录索引（无生成段）由 `docs check` 兜底：`docs-debt-index`（B，台账漏详情文件）/ `docs-index-completeness`（W，README 像索引时漏登记、根 README 手抄枚举提醒）；debt 台账不接受无生成段：缺 `## 索引` 或段内手写表格由 `docs-debt-index-generated`（B）拦。

## 落点约定真相源（AGENTS.md 目录段，不产 rules 薄索引）

落点约定的**唯一真相源是根 `AGENTS.md`「目录结构」段的敏捷形态补丁**（见下节）——上文的分层/准入判据/各层职责都已在补丁行里齐备，initialize 落地时**不另产** `.claude/rules/docs-convention.md` 之类的 rules 薄索引（复述真相源、占常驻上下文，还可能漂移）。

**存量迁移**：旧版产物 `docs/ainmm-docs-contents.md` 或 `.claude/rules/docs-convention.md` 由 `/ainmm:update` 的 docs 类提议迁移（核对 AGENTS.md 补丁在位、缺行按本文件补，然后删除旧文件），用户确认后执行。

## AGENTS.md 「目录结构」段敏捷形态补丁

其余目录的段片段见`knowledge:knowledge-layout` 的结构装配内容（先例词表四组）。**需求流**目录在该段**追加**以下内容（替换默认 docs/ 一行）：

```markdown
- `docs/` —— 项目文档库（详见 docs/README.md）。
  - **敏捷需求流形态**（跑 `/agile-dev:design` 与 `/agile-dev:director` 技术链的项目）——落点约定（写文档的 agent 按此落盘）：
    - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规（产品视角：用户故事+AC+业务规则与字段约束表+非目标）；文头 `metadata.id` 带稳定 ID（如 `order-003`，全小写；AC/R 标签随 ID 小写，标识符规则见 `product-design:product-design-method` 的 requirements-lifecycle 第十二节）
    - `docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— story 交付设计（架构师产，每 story 必产：范围边界/核心链路自包含叙述+复杂链路配图/分层落位/契约与模型引用/技术决策一句话+编号（`<STORY-ID>-D<n>`）+去向分账/技术债/分工与验收锚点），与需规 story 同名同目录层级（`sources` 指回需规，正文不另写来源指针）
    - `docs/spec/epic-<kebab>/feature-<kebab>/_baseline.md` —— feature 共享基线（按需：同 feature ≥2 story 共享非平凡呈现/交互/契约设计时建；只装跨 story 稳定内容，一开始就跨 story 共享的决策用 `<DOMAIN>-D<n>`（全域连续，story 级上收保持原号），story spec 同目录引用不重抄，偏离写 story 决策并标「基线待同步」）
    - **spec 禁平铺**：`docs/spec/` 根下不放 `story-*.md` / `feature-*.md`；给定需规路径即可机械映射（`requirements/` → `spec/`），查找不靠搜索
    - `docs/flows/<链路名>.md` —— 域级关键链路时序图（设计稿→实现后校准，README 一行一链路索引）
    - `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇（首篇，料齐即产）+ 子系统蓝图
    - `docs/backlog/` —— 需求池（未确认要做）
    - 工程产物（tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/（技术 spec 是文档资产，落 docs/spec/）；项目级任务清单/开发顺序（执行用）→ 仓库根 `TODO.md`（勾选制工作文件，不进 docs/ 知识目录）；会话/未完成工作 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`（日期在前，一个批次/会话一个文件，完成即删或并入根 `TODO.md`）。**todo/待办条目写清背景 / 现状 / 为什么需要处理 / 选项与建议 / 回退 / 证据或文件落点**，多级标题组织、表格只做矩阵，只留一句话或一个编号的条目不收；todo 只放未完成事项，做完即删并落归属载体。
    - **知识库准入三判据**（写任何 docs/ 文档前先过，防过程态与派生现状污染知识库）：长期有效（三个月后仍有人读）/ 代码表达不了（注解·OpenAPI·DDL·构建文件·CRG 里没有）/ 唯一真相源（只此一家，别处引用不重抄）——三条全过才进 docs/；端点/字段/列字典/依赖树/技术栈/配置键/模块树等派生现状**直接读源，不写、不生成、不落盘**；过程态（待确认点/批次计划/调研基线）一律落 `.claude/specs/` 工作空间，知识文档零「待确认」字样；交付收尾跑**退役仪式**（过程态清出 / flows 设计稿按码校准 / 契约清空字段镜像只留语义 / 取舍理由去向分账——域语义→services 语义卡片、数据形态→data-model 决策节、横切→全局篇或 ADR / 正向沉淀对账——该沉的知识逐项核已落归属载体，锁单体的搬移归位；派生清单不算沉淀项）
    - **产出按载体分流 + 文件名内容语义**（防单体大杂烩与里程碑命名）：一份文档一个载体职责（架构决策→decisions ADR、业务规则→domain、机制详设→详设载体、契约→契约载体、字段级 schema 代码表达不进 docs、批次计划/待确认→工作空间），「本文件已承担、后续补产」式兜底收纳不成立；文件名 = 内容语义（域/主题/链路/story 标识）禁里程碑/版本/日期标签（版本批次进文头，原地演进历史归 git）——**日期记录例外**：`decisions/` 的 `adr-YYYYMMDD-<slug>.md` 与 `debt/` 的 `debt-YYYYMMDD-<域>-<3位序号>-<slug>.md`（决策/登记日期是稳定标识，不编号/不重排；债务 `README.md` 只做索引，每笔债务有详情记录（默认一笔一文件，同模块可合并），条目固定小节展开不用表格承载）
    - <扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">
```

> 扫不到项目既有 epic/feature 清单时，保留占位符 `<扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">`，不臆造。

## 装配判定

需求流目录在装配推导结果**经用户确认**后才装配（不自动判定，不因 DDD/需求信号自动建；信号只参与推导推荐）。

- **确认结果含需求流组** → 命令建 requirements/spec/backlog 空骨架（各一个 `.gitkeep`，目录内落首篇文档后即删——ainmm 插件 hook 自动清理；architecture/ 属应用设计组，同确认才建骨架）+ AGENTS.md 目录段追加本补丁（落点约定真相源，**不产 rules 薄索引**）。architecture 落点行（补丁中）恒保留——它定义蓝图出现时的去处，未建目录时首篇蓝图落盘即按落点建，与「骨架同确认才建」不冲突。flows/ 同模式不预建骨架，落点行恒保留（首个链路图落盘即建）。
- **确认结果不含需求流组** → 不建需求骨架、不写落点约定；AGENTS.md 目录段用 `knowledge:knowledge-layout` 的结构装配内容对应确认目录的片段拼接。
- **目录漂移**（update 时对账）：项目新出现 `docs/requirements/` 等需求流目录 → 开始跑需求工作流，update 提议补落点约定（AGENTS.md 目录段追加本补丁，用户确认后落盘）；逆向（清空需求目录）→ 提示退场（用户确认）。
