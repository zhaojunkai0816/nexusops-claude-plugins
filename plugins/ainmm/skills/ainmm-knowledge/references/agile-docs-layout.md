# 敏捷需求流文档落点约定

> 本文件是 `ainmm:ainmm-knowledge` skill 的 reference（需求流组 docs 装配）。命令确认用户需要需求流目录后按本文件落地。聚合需求流组专属内容（落点约定 + docs-convention.md 模板 + AGENTS.md 目录段补丁）；既有知识库发现、证据驱动推导与其余先例组见同目录 [general-docs-layout.md](general-docs-layout.md)，知识内容方法论见 [knowledge-methodology.md](knowledge-methodology.md)。
> 与 agile-dev 命令的交接点：agile-dev 各角色不读本文件，读项目侧 `.claude/rules/docs-convention.md`（initialize 产、≤10 行薄索引、随 rules 自动加载）拿落点。

## 文档库分层（确认需要需求流目录才建）

```
docs/
├── README.md          # 文档库索引（骨架模板见 `ainmm:ainmm-norms` 的 references/context-template.md）
├── requirements/      # 需规（产品视角，跑需求流才建）
│   └── epic-<kebab>/
│       ├── _index.md           # epic 概览（可选，多个 feature 时建）
│       └── feature-<kebab>/
│           └── story-<简短标识>.md   # 用户故事 + AC + 业务规则 + 非目标；文头 frontmatter 带稳定 ID id: <域>-<NNN>，AC/R 标签带该前缀（标识符规则见 product-design:product-design-method 的 requirements-lifecycle 第十二节）
├── spec/              # 技术 spec（架构师产出，每 story 一份，必须；自包含详细设计，规约见下）+ 呈现详设（按需附录节）
│   └── story-<简短标识>.md
├── flows/             # 域级关键链路时序图（设计稿→已校准，规约见下）
├── architecture/      # 全局架构篇（首篇，料齐即产）+ 子系统蓝图——属应用设计组，同勾才建
│   └── <子系统>/<主题>.md
└── backlog/           # 需求池（未确认要做）
```

**工程产物（tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/**——docs/ 保持纯文档容器，过程产物与文档资产分离；**技术 spec（plan）是文档资产落 `docs/spec/`**（spec 合规门的对照基准，跟 repo 走不随工作空间清理）。

## 知识库准入判据（docs/ 全目录通用，写任何知识文档前先过）

**三条全过才进 docs/，任一不过归其该去的位置**——过程态混进知识库是最常见的污染形态（批次计划/待确认处置/调研基线冒充知识）：

1. **长期有效**：三个月后仍有人读。挡掉——批次计划、任务清单/开发顺序（执行用 → 仓库根 `TODO.md`，见载体分流）、待确认项处置、决策前调研基线（实读源码的能力盘点之类，决策落定即价值归零）。
2. **代码表达不了**：注解 / OpenAPI / 代码图谱里没有。挡掉——字段镜像表、接口清单、变更日志（真相源分别是代码注解、doc.html、git 历史）。
3. **唯一真相源**：该内容只此一家，别处引用不重抄。挡掉——跨文件互抄的复述（契约↔spec 字段互抄、全局篇↔spec 落位互抄、域总览↔域文件）。

**产出按载体分流（防单体大杂烩）+ 文件名内容语义**：

- **一份文档一个载体职责**——各载体该装什么看项目 docs 地图（AGENTS.md 目录段）与本文件各产出规约，架构产出禁整块塞单一文件兜底：技术决策→`decisions/` ADR（横切/架构级）或 spec 决策行（story 级，退役仪式蒸馏）、业务规则/不变式→`domain/`、机制/算法详设→`architecture/<子系统>/<主题>.md` 子系统蓝图（`design/` 目录已退役，存量经 update 迁移）、契约知识→`services/` 或地图等价载体、字段级 schema 与接口→代码表达（types/schema/OpenAPI——判据 2 挡字段镜像进 docs）、任务清单/开发顺序（执行用）→仓库根 `TODO.md`（勾选制，不进 docs/）、批次映射/目录树规划→工作空间。**「本文件已承担 XX 职责、后续补产」式兜底收纳不成立**——产出发生时就装进归属载体，地图声明了的知识目录不空转排期。
- **文件名 = 内容语义**（域/主题/链路/story 标识），**禁里程碑/版本/日期标签**（`mvp-v1.md`、`xxx-v2.md`、`blueprint-final.md` 这类——文件名是检索入口，里程碑名三个月后没人知道里面是什么，也没法原地演进）；版本/批次/状态进文头元信息行，文档原地改，历史归 git。**ADR 例外**：`decisions/` 用 `adr-YYYYMMDD-<slug>.md`（日期是决策时点的稳定标识不是里程碑标签，且不编号——删篇不重排/不留空洞）。

**过程态与未决态零残留**：

- **待确认点/遗留风险**：不写进任何 docs/ 文档——随产出返回调用方，由主会话处置并记工作空间 `.claude/specs/decisions.md`（按 specId 分组，一条一行）；能自主定的主会话直接定并记理由，需用户拍板的问清；拍板后结论折进归属载体（取舍理由去向分账见「技术 spec 产出规约」技术决策节）；epic 收尾仍未决的，产品级开放题转 `docs/backlog/`，实现细节级直接删。编码前每条待确认/风险必须已处置（能自主定的已定并记理由/回退，确实需用户拍的已问清），不留无人管的条目。
- **批次计划**：交付编排过程态，落工作空间，不进 docs/。
- **调研基线**：只服务当次拍板，留工作空间。
- **退役仪式**：epic/批次交付完成的收尾固定步骤——①过程态从 docs/ 清出（git 历史留底），知识文档零「待确认」字样；②flows 设计稿按码校准翻「已校准」；③契约文档按「实现后字段级以代码/OpenAPI 为准」瘦身蒸馏（组织细则见 `java:java-api-design` 契约产出物组织节）；④取舍理由蒸馏——域级语义取舍进 services/ 语义卡片、数据形态取舍进 data-model/ 决策节、横切/架构级进全局篇或 ADR（去向分账见「技术 spec 产出规约」）；⑤**正向沉淀对账**——本轮产出该沉的知识（决策/规则/机制详设/契约/概念）逐项核已落归属载体（分流判据见上「产出按载体分流」），锁在 spec/单体里的搬移归位、排期沉淀承诺不认。

## 各层职责一句话

| 目录 | 视角 | 产谁 | 何时产 |
| --- | --- | --- | --- |
| `docs/requirements/` | 产品 | `/agile-dev:design` 的 product-manager | 定稿需规落盘 |
| `docs/spec/` | 技术 + 呈现 | `/agile-dev:director` 技术链的 architect（经主会话落盘） | **技术 spec 每个 story 必产**（自包含详细设计，规约见下）；呈现详设（字段/交互/状态机/文案）按需作附录节 |
| `docs/flows/` | 技术 | architect 产设计稿 | 域级关键链路命中触发规则时（规约见下）；dev 收尾退役仪式按码校准 |
| `docs/architecture/` | 架构 | architect（经主会话落盘） | 全局架构篇料齐即产（见下节）；子系统蓝图随时 |
| `docs/backlog/` | 待办 | 产品 | 未确认要做的需求暂存 |

> 命名规则：epic/feature 用 kebab-case；story 文件名 `story-` 前缀 + 简短标识（英文 kebab 或中文短语均可，同 feature 文件夹内不重复）；spec 文件名与 story 同标识（`story-<同一标识>.md`），文头反向链接 story 路径。

## 全局架构篇产出规约（`docs/architecture/` 的首篇）

全局架构要求与每 story 的 spec 是两层：**全局篇跨需规长期演进（改一处全局生效），spec 跟 story 走（一 story 一份）**——不混写，spec 只引用全局篇不复制。

**内容清单**（技术标准引用不重写，业务上下文撑起的决策才是正文）：

- 领域划分与模块边界（业务域 → 模块/聚合落位）
- 通用契约指针（错误响应/分页/鉴权约定——指向 services/ 或公共依赖，不重抄）
- 横切决策（鉴权体系/多租户/审计/幂等基线）
- 非功能基线（性能/安全/可观测要求）
- 技术栈与分层：**引用项目初始化标准**（`project:new` 的 references / 项目 AGENTS.md），只记项目特有偏离

**全局篇不是架构产出的默认垃圾桶**——story 级决策、字段级 schema、批次映射、**任务清单/开发顺序（→仓库根 `TODO.md`）**、待确认点不进全局篇（分流判据见「知识库准入判据」产出按载体分流节）。

**出生时机（料齐即产，不赌固定时点）**：判定规则一条——**技术骨架已定 + 业务全景可得（PRD/backlog/原型/需求文档在项目里）→ 产；缺一样 → 跳过留给下一个有时机的入口**：

| 入口 | 行为 |
| --- | --- |
| `/project:new` 初始化收尾 | 扫项目业务文档：有 → 顺产全局篇（目录未建则首篇落盘即建）；没有 → 跳过，交接语标注「全局篇待首个需规 architect 补产」 |
| architect（每需规） | 有 → 读并对齐出 spec（偏离叫停/提修订）；缺失 → 按**业务全景（PRD/backlog/原型 + 本需规）+ 技术标准**补产，再出本需规 spec |

**演进**：后续架构变更走 `docs/decisions/` ADR + 更新全局篇，不另起炉灶。

## 技术 spec 产出规约（自包含详细设计，不是分工路由单）

每 story 一份（`docs/spec/story-<标识>.md`，文头反向链接 story）。**内容分账：设计本体自包含叙述，字段级引用知识库**——读者不必追 3 个以上链接就能看懂本 story 核心链路怎么做、为什么跑得通：

- **背景与链接**：一行目标 + story/契约/数据模型/域知识路径（引用不重抄 AC）。
- **核心链路设计**（spec 的主体，自包含）：关键编排的时序/步骤叙述，含失败分支语义与状态转换——「先什么后什么、失败会怎样、并发/竞态怎么兜」在此讲完整。**复杂链路必配图**（mermaid 时序图或状态表，设计期标「设计稿」），命中任一：跨层调用 ≥3 跳 / 异步链路 / 状态机转换 / 跨域交互。仅本 story 消费的编排图内嵌 spec；域级多 story 共享的链路落 `docs/flows/`（见下节）并在 spec 引用。
- **分层落位**：本 story 触达的类/方法清单（不复述全局架构篇、不复述其他 story 的落位）。
- **契约与模型引用**：字段级（字段表/DDL）→ services/、data-model/ 路径引用不重抄；行为级语义（幂等性/失败码含义/生效时序）在本节展开。
- **技术决策**（一行一项自包含）：结论 + 一句理由 + 被否备选一句，不引外部决策文件、不留裸结论。**值得长期记的取舍按去向分账**（不新设决策分组）：域级语义取舍→`docs/services/` 契约语义卡片；数据形态取舍→`docs/data-model/` 域文件决策节；横切/架构级→全局架构篇或 `docs/decisions/` ADR；域规则→`docs/domain/` 不变式。spec 只留一句话，蒸馏在退役仪式做。
- **分工与验收锚点**：前端/后端/自动化测试各自边界；**不适用节省略，不写 N/A 占位**。

**反面清单（出现即返工）**：通篇电报体引用串（`D5 时序`/`INV-xx` 连缀）而无自包含链路叙述；复杂异步/状态机链路无图无状态表；取舍只有裸结论无理由；字段表镜像；空节 N/A 占位。

## flows 关键链路产出规约（docs/flows/<链路名>.md + README 索引）

域级关键链路的运行时图示——多 story 共享同一条运行时链路时（登录全链/异步投递链/双凭证轮换链之类），链路图 `docs/flows/` 一份供各 story spec 引用；仅单 story 消费的编排图内嵌 spec 不单开文件。目录语义沿 general-docs-layout 业务知识组 `flows/` 行（业务如何流转：场景→链路），本节是需求流生产侧规约（触发/形态/校准），两处不重复定义。

- **触发**（architect 出 spec 时判定）：域级链路 + 复杂度命中任一（跨层 ≥3 跳 / 异步 / 状态机 / 跨域交互）即画；CRUD 单表直通不画（注解与代码图谱已表达）。
- **形态**：mermaid 时序图（关键失败分支用 alt 标注语义，如防探测分支）+ 文头元信息（场景一行 + 溯源链接：story/契约/域知识 + **校准状态：`设计稿`｜`已校准（<日期>）`**）。
- **生命周期**：设计期随 spec 出草图（状态=设计稿）；实现合入后 dev 收尾**退役仪式**按码校准（类名/配置/分支核对）翻「已校准」——校准不欠账，欠账链路在退役仪式清单显式列出。
- **索引**：`docs/flows/README.md` 一行一链路（链路名 → 文件 → 校准状态）。

## `.claude/rules/docs-convention.md` 落点薄索引（≤10 行）

initialize 在敏捷需求流形态下产此文件（通用形态不产）。它是**机制文件不是文档内容**——放 `.claude/rules/` 不放 `docs/`（rules/ 会话自动加载，agile-dev 各角色无需特意找文件；docs/ 保持纯文档容器）。**不放 docs-convention.md 是设计如此不是缺东西**——通用形态项目无此文件，agile-dev 落盘走 fallback（见各 command）。

模板（已有则不覆盖，initialize 不动项目既有内容）：

```markdown
# docs-convention —— 文档库落点薄索引

> 详细地图在 [AGENTS.md](../../AGENTS.md) 的「目录结构」段，本文件只做指针防漂移。

## 落点

- `docs/requirements/epic-<kebab>/feature-<kebab>/story-<标识>.md` —— 需规（用户故事+AC+业务规则）；文头 frontmatter `id: <域>-<NNN>`（AC/R 带前缀）
- `docs/spec/story-<标识>.md` —— 技术 spec（架构师产，每 story 必产：核心链路自包含叙述+复杂链路配图/分层落位/契约与模型引用/技术决策一句话+去向分账/分工）+ 呈现详设（按需附录节），文头反向链接 story
- `docs/flows/<链路名>.md` —— 域级关键链路时序图（设计稿→实现后校准，README 一行一链路索引）
- `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇（首篇）+ 子系统蓝图
- `docs/backlog/` —— 需求池（未确认要做）
- 工程产物（tasks/review/test）→ `.claude/specs/<specId>/`（不进 docs/）
- 任务清单/开发顺序（执行用）→ 仓库根 `TODO.md`（勾选制工作文件，不进 docs/；specId 批次任务 → `.claude/specs/<specId>/`）
- 会话/未完成工作 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`（**日期在前**，slug 内容语义；一个批次/会话一个文件，完成即删或并入根 `TODO.md`）
- 产出按载体分流（决策→decisions/规则→domain/字段级走代码/批次计划走工作空间）+ 文件名内容语义禁里程碑标签（ADR 日期制命名例外）——判据全文见 AGENTS.md「目录结构」段
- 知识库准入三判据（长期有效 / 代码表达不了 / 唯一真相源）+ 过程态禁入 docs/ + 退役仪式——判据全文见 AGENTS.md「目录结构」段，本文件只做指针

> 本项目文档库实际落点如有调整，改本文件。
```

**关键约束**：不把 AGENTS.md 的目录段复制进 docs-convention.md——AGENTS.md 是真相源，本文件是指针（防两处漂移）。

## AGENTS.md 「目录结构」段敏捷形态补丁

其余目录的段片段见同目录 [general-docs-layout.md](general-docs-layout.md)（先例词表四组）。**需求流**目录在该段**追加**以下内容（替换默认 docs/ 一行）：

```markdown
- `docs/` —— 项目文档库（详见 docs/README.md）。
  - **敏捷需求流形态**（跑 `/agile-dev:design` 与 `/agile-dev:director` 技术链的项目）——落点约定（写文档的 agent 按此落盘）：
    - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规（产品视角：用户故事+AC+业务规则+非目标）；文头 frontmatter 带稳定 ID `id: <域>-<NNN>`（AC/R 标签带该前缀，标识符规则见 `product-design:product-design-method` 的 requirements-lifecycle 第十二节）
    - `docs/spec/story-<简短标识>.md` —— 技术 spec（架构师产，每 story 必产：核心链路自包含叙述+复杂链路配图/分层落位/契约与模型引用/技术决策一句话+去向分账/分工）+ 呈现详设（按需附录节），文头反向链接 story
    - `docs/flows/<链路名>.md` —— 域级关键链路时序图（设计稿→实现后校准，README 一行一链路索引）
    - `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇（首篇，料齐即产）+ 子系统蓝图
    - `docs/backlog/` —— 需求池（未确认要做）
    - 工程产物（tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/（技术 spec 是文档资产，落 docs/spec/）；项目级任务清单/开发顺序（执行用）→ 仓库根 `TODO.md`（勾选制工作文件，不进 docs/ 知识目录）；会话/未完成工作 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`（日期在前，一个批次/会话一个文件，完成即删或并入根 `TODO.md`）
    - **知识库准入三判据**（写任何 docs/ 文档前先过，防过程态污染知识库）：长期有效（三个月后仍有人读）/ 代码表达不了（注解·OpenAPI·图谱里没有）/ 唯一真相源（只此一家，别处引用不重抄）——三条全过才进 docs/；过程态（待确认点/批次计划/调研基线）一律落 `.claude/specs/` 工作空间，知识文档零「待确认」字样；交付收尾跑**退役仪式**（过程态清出 / flows 设计稿按码校准 / 契约蒸馏 / 取舍理由去向分账——域语义→services 语义卡片、数据形态→data-model 决策节、横切→全局篇或 ADR / 正向沉淀对账——该沉的知识逐项核已落归属载体，锁单体的搬移归位）
    - **产出按载体分流 + 文件名内容语义**（防单体大杂烩与里程碑命名）：一份文档一个载体职责（架构决策→decisions ADR、业务规则→domain、机制详设→详设载体、契约→契约载体、字段级 schema 代码表达不进 docs、批次计划/待确认→工作空间），「本文件已承担、后续补产」式兜底收纳不成立；文件名 = 内容语义（域/主题/链路/story 标识）禁里程碑/版本/日期标签（版本批次进文头，原地演进历史归 git）——**ADR 例外**：`adr-YYYYMMDD-<slug>.md`（日期制不编号，删篇不重排/不留空洞）
    - <扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">
```

> 扫不到项目既有 epic/feature 清单时，保留占位符 `<扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">`，不臆造。

## 装配判定

需求流目录在装配推导结果**经用户确认**后才装配（不自动判定，不因 DDD/需求信号自动建；信号只参与推导推荐）。

- **确认结果含需求流组** → 命令建 requirements/spec/backlog 空骨架（各一个 `.gitkeep`；architecture/ 属应用设计组，同确认才建骨架）+ AGENTS.md 目录段追加本补丁 + 产 docs-convention.md（≤10 行薄索引）。architecture 落点行（补丁与 docs-convention.md 模板中）恒保留——它定义蓝图出现时的去处，未建目录时首篇蓝图落盘即按落点建，与「骨架同确认才建」不冲突。flows/ 同模式不预建骨架，落点行恒保留（首个链路图落盘即建）。
- **确认结果不含需求流组** → 不建需求骨架、不写落点约定、不产 docs-convention.md；AGENTS.md 目录段用 [general-docs-layout.md](general-docs-layout.md) 对应确认目录的片段拼接。
- **目录漂移**（update 时对账）：项目新出现 `docs/requirements/` 等需求流目录 → 开始跑需求工作流，update 提议补装落点约定 + docs-convention.md（用户确认后落盘）；逆向（清空需求目录）→ 提示退场（用户确认）。
