---
name: knowledge-layout
description: 项目知识库结构与文档落点：规范目录目标态、按需选组、既有布局迁移、单仓/多工作区/monorepo 落位、AGENTS.md 目录段与 docs/README 骨架；含需求流目录落点（requirements/spec/backlog）。当用户要「设计 docs 目录、知识库结构、docs 迁移、知识库分组、知识库落位、需求流目录落点、AGENTS.md 目录结构段」时使用。不用于知识内容写法（knowledge:knowledge-writing）、保鲜审计（knowledge:knowledge-audit）、技术债台账（knowledge:knowledge-debt）、需求流文档内容规约（product-design:product-design-method）。
user-invocable: false
---

# knowledge-layout —— 知识库结构与文档落点

跨项目通用。**规范结构是目标态**，不以项目既有布局为默认：旧项目的散落文档、自造目录只作「迁移来源」，迁进规范目录并统一命名。例外两项：「仓库即知识库」（产物本体是文档的仓，治理对象是根结构）与「外部 wiki/文档站」（仓内只留入口指针，不复制正文）。

需求流目录（`requirements/` / `spec/` / `backlog/`）同属结构装配：本 skill 只定义**落点与目录形态**；文档内容规约（story / AC / 字段约束 / spec 内容 / D 编号 / 文头 schema）的唯一真相源是 `product-design:product-design-method` 的 `requirements-lifecycle`。

## 适用

- 设计或装配项目 `docs/` 目录：按需选组、目录命名、单仓 / multi 工作区 / monorepo 落位。
- 盘点既有知识载体与规范结构的偏差，产出迁移清单。
- 装配需求流目录落点与 AGENTS.md 目录段补丁。
- 生成 AGENTS.md「目录结构」段、`docs/README.md` 与目录 README 骨架。

## 核心原则

- **规范结构优先，既有布局必须迁移**：盘点的目的是识别偏差并迁移，不沿用自造结构、不做「就地增量」了事。
- **按需选组，但结构必须规范**：装哪些组由项目需要决定；选定后目录名与组织必须用先例词表，不保留自造命名。
- **落位跟多模块形态走**：单仓 → 仓根 `docs/`；multi 工作区 → 工作区根集中；monorepo → 仓根集中，模块默认不建 `docs/`。
- **存量系统不反向生成现状文档**：模块清单、依赖树、端点、字段、列字典直接读代码 / DDL / OpenAPI / CRG。
- **需求流目录经用户确认才装配**：信号只参与推荐，不自动建目录；落点约定的真相源是 AGENTS.md「目录结构」段。

相关 skill：

- **知识内容方法论**（沉淀判断/写法/知识组织/知识地图/存量系统不反向生成/回源）见 `knowledge:knowledge-writing`。
- **需求流文档内容规约**（四目录分工/story vs spec/命名/spec 内容/D 编号/文头 schema）见 `product-design:product-design-method` 的 `requirements-lifecycle`。
- 保鲜与审计见 `knowledge:knowledge-audit`。
- 技术债见 `knowledge:knowledge-debt`。

## 第一步：盘点既有布局与规范偏差（迁移来源，不是遵循对象）

装配不是「照抄既有」，是「按规范收敛」——先盘点既有载体与规范结构的偏差：

| 既有形态 | 识别方式 | 迁移处置 |
| --- | --- | --- |
| 已有 `docs/` 结构 | 直接可见 | **对账规范结构**：符合规范的保留，自造/错位目录迁进规范目录（项目结构重组执行），补 README 索引/知识地图/保鲜 |
| wiki / 内部文档站 | README / AGENTS.md 指向的链接 | 知识库在仓外——只把「入口链接 + 什么问题查哪里」写进 AGENTS.md 与 docs README，**不在仓内复制建库** |
| 根目录散文档 / 代码目录内嵌 md | 散落的 `*.md` | **迁移来源**：归拢进规范目录，不在根目录就地长期保留。**标准根载体例外**：`README.md` / `AGENTS.md` / `TODO.md` / `PREREQUISITES.md` / `project.example.yaml` / `project.local.yaml` 按职责就地保留，不迁进 `docs/` |
| 独立文档仓 / git 子模块 | sibling 仓、submodule | 知识库在那个仓——同 wiki 处理，本仓只留指针 |
| **仓库即知识库** | 产物本体是知识/文档（文档站源码、方法论仓、插件市场这类） | 知识库不在 docs/ 子目录而在仓库整体——治理对象是根结构（README 即索引、目录即章节），不套「应用 + docs/」 |

**判定**：发现任一既有载体 → 先例词表是**目标结构**，逐项对账出偏差清单（自造目录/错位文件/命名不合规），迁移方案与用户确认后由项目结构重组入口执行；外部 wiki 只留指针；「仓库即知识库」按产物形态例外处理。无既有载体 → 直接按第二步选组创建。

## 第二步：按需选组（规范结构内）

从扫描证据决定**选哪些组**（组可裁剪），目录命名与组织一律用规范：

1. **扫证据**：产物形态（应用 / 库 / CLI / 纯文档 / 双产物）；工作区布局三分支（单仓 / multi 工作区：根 + sibling 独立 git 子仓 / monorepo：单 git 仓多模块）；业务域信号（DDD 分层包、业务名词密集）；需求流信号（已有 `docs/requirements/` 等目录、用户确认要跑需求流）。
2. **选组提案**：按证据从先例词表（下文四组）挑需要的组做**初始提案**——组内目录互为覆盖约束（空目录=知识缺口清单）、知识地图路径惯例统一。证据指向先例没覆盖的形态（CLI+SDK 双产物、数据平台、monorepo 前端包……）→ 仍用规范组承载，必要时在规范目录内加子目录，**不新造顶层自定目录**。
   - **跨组单勾**：`troubleshooting/` 不随组打包（任何已运行系统都可能适用），需要时单独勾选，规范见组三。
3. **用户确认**：推导结果列给用户（每目录一句定位 + 依据），可增删组；组内规范目录名不改。AskUserQuestion 是**可选交互形态**——选项多时用 multiSelect 勾选，用户已说明白或推导结果简单时直接列清单确认。**空提案 = 仅 README 兜底**（自然涌现，不是候选之一）。
4. **创建**：见文末「创建动作」。

## 先例词表（四组参考结构）

> 规范结构：**组可裁剪，组内目录名与组织必须规范**（不自造顶层目录、不改规范目录名）。整组采用是默认建议（组内目录互为覆盖约束）；先例没覆盖的形态在规范目录内扩展子目录。

### 组一 · 业务知识组

业务系统核心知识——业务是什么/如何流转/提供什么/为什么这样设计/依赖什么/有什么参考，让 AI 不只认识技术栈、更认识业务。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `domain/` | 业务是什么：核心概念与元语消歧（同名不同义先查这）、业务规则与领域原则（幂等/一致性/降级/兼容）、状态流转；**业务不变式带编号定义唯一在这**（供其他文档引用承载点，不重抄）；多业务域按「总览 + 每域一文件」组织（见 `knowledge:knowledge-writing` 结构化知识组织节） | 业务名词密集、DDD 分层 |
| `flows/` | 业务如何流转：场景 → 链路（入口 API/同步调用/异步消息/异常与补偿） | 跨系统链路、异常补偿复杂 |
| `services/` | 系统对外承诺什么：服务职责与边界、契约语义（错误语义/幂等/兼容与版本承诺）、依赖与所有权、限流/SLA。**端点/参数/字段/错误码清单直接读代码/OpenAPI**，不写、不生成；语义组织按 `knowledge:knowledge-writing` | 多服务/多模块、被依赖 |
| `decisions/` | 为什么这样设计：ADR（日期制命名 `adr-YYYYMMDD-<slug>.md`，**不编号**——删篇不重排/不留空洞；背景/备选/结论）+ 历史决策与兼容原因——业务规则勿凭代码臆断，先查这。**只收已拍板的设计裁定**（写得出背景 + 被否备选的才是决策）；**不收**任务清单/开发计划（执行用→根 `TODO.md`/工作空间）、状态跟踪、业务规则（→`domain/`） | 有架构决策要留痕 |
| `references/` | 权威参考：PRD/外部规范文档——只放链接指针不复制正文 | 外部文档多 |

- **README 增设「知识地图（按需查阅路径）」段**，给 AI 确定性阅读路径，写法与固定结构见 `knowledge:knowledge-writing`「知识地图」节。
- **一篇一主题**：一个业务概念/一条链路/一个服务或模块/一个决策，文件名即检索入口。
- **术语表（`domain/glossary.md`）**：领域术语速查，**懒填充**——被反复误读的术语才收，不预填、不为写而写。每词条一个小节：小节标题即术语名，下接定义段（≤3 句：是什么、管什么、边界）与「**别这么用**」清单（每条一个误读 + 正确处置）；audit 对 glossary 免深度契约（术语速查不是结构化知识文档）。
- **中间件与配置不进本组**：缓存/MQ/定时任务的使用机制归组三 `architecture/<子系统>/`，选型理由归 `decisions/`，配置键与默认值直接读配置文件（不写、不生成）；数据架构设计归组三 `architecture/<子系统>/`，字段/列结构与 DDL 以模型代码/迁移脚本为唯一真相源。
- **`services/` 只写承诺不写清单**：契约 = 行为承诺（幂等 / 错误语义 / 兼容 / 前置条件 / SLA / 所有权）；端点表读代码/OpenAPI，模块分层与类落点归 `architecture/` 或 rules，新旧仓映射属重构过程态归工作空间/ADR。自检：删掉后能从代码/OpenAPI/CRG 重新得到 → 不写。
- **AGENTS.md 目录段片段**（沿用本组命名时写入）：
  ```
  - `docs/` —— 项目知识库（详见 docs/README.md 知识地图）：domain/ 业务领域（概念消歧/规则/状态机） · flows/ 业务流程（场景→链路） · services/ 服务职责与契约语义 · decisions/ 架构决策 ADR（已拍板裁定+为什么；任务/计划不进） · references/ 参考资料
  ```

### 组二 · 需求流组

需求流文档的目录落点。**内容规约不在本 skill**——story / AC / 字段约束 / spec 内容 / D 编号 / 文头 schema 的唯一真相源是 `product-design:product-design-method` 的 `requirements-lifecycle`。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `requirements/` | 需规（用户故事 + AC + 业务规则与字段约束表 + 非目标），epic/feature/story 三层 | 已确认要做、有 epic/feature/story 需求 |
| `spec/` | 技术 spec 两层，目录镜像 requirements（`epic-<kebab>/feature-<kebab>/`，禁平铺）：story 交付设计（每 story 必产）+ 同目录 `_baseline.md` 共享基线（按需） | 同上 |
| `backlog/` | 需求池（未确认要做） | 同上 |

- **落点约定真相源**：本组建时把 AGENTS.md「目录结构」段补丁落盘（agile-dev 各角色读它拿落点），**不另产 rules 薄索引**——**只有本组建时落**。
- **目录形态**：spec 目录镜像 requirements（逐字一致，禁在 `docs/spec/` 根下平铺 `story-*.md` / `feature-*.md`）；story 文件名 `story-<简短标识>.md`，与需规 story 同名；feature 共享基线固定 `_baseline.md`。命名细则与内容规约见 `product-design:product-design-method` 的 `requirements-lifecycle` §4–5。
- **注意**：DDD 分层不是本组信号（那是组一的）——不因扫到 DDD 自动建需求目录；本组只在用户确认需要时装配。
- **AGENTS.md 目录段片段**（本组建时追加）：
  ```markdown
  - `docs/` —— 项目文档库（详见 docs/README.md）。
    - **敏捷需求流形态**（跑敏捷需求流技术链的项目）：
      - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规（产品视角：用户故事 + AC + 业务规则与字段约束表 + 非目标）
      - `docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— story 交付设计（每 story 必产，与需规 story 同名同层）
      - `docs/spec/epic-<kebab>/feature-<kebab>/_baseline.md` —— feature 共享基线（按需：同 feature ≥2 story 共享非平凡设计时建）
      - `docs/flows/<链路名>.md` —— 域级关键链路时序图（设计稿 → 实现后校准）
      - `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇 + 子系统蓝图
      - `docs/backlog/` —— 需求池（未确认要做）
      - 工程产物（tasks/review/test）落 `.claude/specs/<specId>/`；项目级任务清单 → 根 `TODO.md`；会话 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`
      - 内容规约（story/AC/字段约束/spec 内容/D 编号/文头）见 `product-design:product-design-method` 的 `requirements-lifecycle`；flow 图方法见架构方法论
      - <扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">
  ```
  > 扫不到项目既有 epic/feature 清单时保留占位符，不臆造。
- **装配判定**：需求流目录经用户确认后才装配（信号只参与推荐，不因 DDD/需求信号自动建）。确认含需求流组 → 建 requirements/spec/backlog 空骨架 + AGENTS.md 目录段追加本补丁（不产 rules 薄索引）；architecture/flows 落点行恒保留，首个文档落盘即建。

### 组三 · 应用设计组

应用/服务的技术设计与操作文档（面向团队自身，不面向消费方）。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `architecture/` | 系统架构/模块划分/技术选型 + 机制/子系统详设（状态机/流程/核心算法按 `architecture/<子系统>/<主题>.md` 蓝图主题文档落，**不单设详设目录**）；**产出方法由架构方法论定义，本节只管落点** | 后端应用/平台 |
| `ui/` | 前端呈现知识：页面/路由清单、线框、交互流程、组件与视觉规范（后端机制详设不在这——归 `architecture/` 子系统蓝图） | 有前端/工作台界面 |
| `sop/` | **步骤化操作流程（SOP/Runbook）**：会重复 + 做错有代价 + 可步骤化三条同满足才写；形成时机与生命周期见 `knowledge:knowledge-writing` SOP 节 | 有需人工按流程执行的重复操作（要发版/有应急/流程靠口口相传） |
| `troubleshooting/` | **已发生故障的案例库**：现象 → 原始错误 → 根因 → 处理 → 复验；一次故障一条，同根因复现追加日期；同根因第 2 次复现且步骤稳定 → 抽 `sop/`，案例只留现场并链接 | 系统已运行，故障反复出现 |
| `debt/` | **技术债台账**：已存在实现的可描述维护成本（设计/代码/测试/文档/依赖/运维/数据）。`README.md` 固定两段：简介 + `## 索引`（生成，禁手改），每笔债务有详情文件；命名、文头、固定小节与机检规则见 `knowledge:knowledge-debt` | 存量系统持续演进 / 架构评审产债务 / 质量度量暴露存量高分清单 |

- **数据架构设计不在独立目录**：ER、约束 / 索引推导、数据形态取舍归 `architecture/<子系统>/`；字段 / 列结构与 DDL 以模型代码 / 迁移脚本为唯一真相源——不写、不生成字典。
- **AGENTS.md 目录段片段**（按实际建目录列）：`architecture/ 架构与子系统详设（含部署拓扑/中间件机制） · ui/ 前端呈现 · sop/ 操作流程 · troubleshooting/ 故障案例 · debt/ 技术债台账`。

### 组四 · 库/工具文档组

面向消费方/使用者的文档。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `guide/` | 快速开始/核心概念/使用指南 | 产物被消费或工具被使用 |
| `examples/` | 示例工程/用例 | 示例有教学价值 |
| `changelog/` | 面向使用者的分版本变更说明（根 `CHANGELOG.md` 发版流水归版本模块管——两者分工并存不重复） | 发版项目（与版本模块联动） |
| `topics/` | 按主题组织的知识文档 | 纯 `*.md` 知识仓 |

- **故障案例不在本组重复定义**：面向使用者的排错记录同样落 `troubleshooting/`（规范见组三），需要时按「跨组单勾」装配。
- **AGENTS.md 目录段片段**（按实际建目录列）：`guide/ 使用指南 · examples/ 示例 · changelog/ 版本变更 · topics/ 主题文档`。

## 落位（正交维度，对所有组生效）

- **单仓**：`docs/` 在仓根。
- **多模块形态两变体**（判定口径 = 模块是否独立 git 仓，`git -C <模块> rev-parse` 成功即独立仓；multi 检测逻辑同 CRG multi，两处共用）：
  - **multi 工作区**（根 git + sibling 独立 git 子仓）：**知识库集中 workspace 根 `docs/`**——跨模块知识（产品域/端到端链路/模块契约/跨模块决策/共享基建）都在这；模块仓**默认不建**，某模块确有独有复杂度**经用户确认后按需薄建**（只建需要的目录，不搬全套）。两级分流：模块知识留模块、跨模块知识留工作区、接口处互相链接不复制。
  - **monorepo**（单 git 仓多模块。信号：`pnpm-workspace.yaml`、根 package.json `workspaces`、lerna·turbo.json、根 pom.xml 多 `<modules>`、`go.work`、apps·packages·services 目录各含构建文件）：**知识库集中仓根 `docs/`**（同工作区分流原则）；模块目录默认不建 docs/。
    - 模块特有上下文走**模块级 `<module>/AGENTS.md` 薄版**（~30-60 行）——Claude Code 在该子树工作（Read 该目录文件）时**按需加载**（嵌套指令机制：根 AGENTS.md 常驻、模块版按需，上下文不互相污染），无独有复杂度的模块不建（根「仓库布局」表一句话够）。
    - 模块专属红线可在根 `.claude/rules/` 用 `paths: <module>/**` frontmatter 限定加载（集中管理优于嵌套 `.claude/rules/` 目录）。
- **多模块形态 AGENTS.md 增补「仓库布局」表**（工作区地图职责；multi 行对象 = 子仓、monorepo 行对象 = 模块目录）：
  ```
  ## 仓库布局

  | 目录 | 技术栈 | 职责 |
  | --- | --- | --- |
  | `<module-a>/` | <栈> | <一句话职责；对外契约见 docs/services/> |
  | ... | | |

  > <multi：各模块是独立 git（操作 `git -C <repo>`），跨模块知识在本工作区 docs/；模块内部知识留模块（如有模块 docs/），接口处互相链接不复制。>
  > <monorepo：单 git 仓多模块（git 操作同仓）；跨模块知识在仓根 docs/；模块特有上下文在 `<module>/AGENTS.md`（若有），接口处互相链接不复制。>
  ```
- **monorepo 模块级 AGENTS.md 薄版模板**（经用户确认、为确有独有复杂度的模块生成，initialize 步骤 3 扫模块实际填实）：
  ```
  # <模块名>

  <一句话模块定位——根 AGENTS.md「仓库布局」表该行职责的展开。>

  ## 技术栈（只写与根不同的）

  ## 起停/构建（模块内命令，根级已有的不重复）

  ## 目录结构（AI 不知道会写错的）

  ## 禁止事项（模块特有红线；通用红线在根 AGENTS.md / .claude/rules/）
  ```

- **执行用任务清单不进知识库**：「写个 todo / 任务清单 / 开发顺序 / 排期」这类勾选执行的清单 → 仓库根 `TODO.md`（勾选制工作文件，干完删或归 git 历史；项目已有任务载体如 issue/看板则沿用既有）；与 specId 绑定的批次任务 → 工作空间 `.claude/specs/<specId>/`；会话/未完成工作 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`（**日期在前**，一个批次/会话一个文件）。
  - **条目写清背景 / 现状 / 为什么需要处理 / 选项与建议 / 回退 / 证据或文件落点，编号只是锚点**——用多级标题组织，表格只用于真正的矩阵或对照，不作为条目容器；只留一句话或一个编号的条目不收。
  - **todo 只放未完成事项**：做完的立即删除，已实现落代码/测试、已决策落 `decisions/` ADR、已沉淀落 `debt/`/`backlog/`，文件保持能一眼扫完。
  - **禁落 docs/ 知识目录**——architecture/、ui/、decisions/ 都不是计划的家；AGENTS.md「目录结构」段给根 `TODO.md` 列一行（存在时）。
- **环境预装清单不进知识库**：外部依赖（工具链版本/CLI/依赖服务/一键体检）落仓库根 `PREREQUISITES.md`（标准根载体，团队共享入库；由项目初始化生成、项目上下文对账维护）；机器私有值仍在 `project.local.yaml`。

## 创建动作（用户确认后，项目初始化 / 结构重组执行）

- **按确认的目录集建目录**（各一个 `.gitkeep` 作空目录占位，目录内落首篇文档后即删；已有目录跳过，不一贯原则不覆盖）。**多模块形态**：目录建在根 `docs/`（multi = workspace 根、monorepo = 仓根），模块（子仓/模块目录）不建（用户确认薄建个别模块除外）。
- `docs/README.md` 索引按实际建的目录列（骨架模板见本文「docs/README.md 骨架」节；建议 `index.root_mode: directories`，根索引只列目录）；**含组一目录 → 增设「知识地图（按需查阅路径）」段**（写法见 `knowledge:knowledge-writing`「知识地图」节）。
- **每个确认的目录建一份 `<目录>/README.md`（固定两段式）**：§1 目录手册（定位、放什么/不放什么、命名、文头、新增与清理——从扫描证据填实，禁一句话占位）+ §2 `## 索引` 段（到下一个二级标题之间，生成器维护）。
- AGENTS.md「目录结构」段按确认的目录集拼片段（组一/组二/组三/组四片段见各组）；**多模块形态增补「仓库布局」表**（见「落位」节；monorepo 另按需生成模块级 `<module>/AGENTS.md` 薄版，模板同节）。
- **确认结果含需求流组** → AGENTS.md 目录段追加组二补丁（不产 rules 薄索引）；其余组不落。
- **含组一 + 存量系统**（已有代码）→ 不从代码反向生成现状文档；只从既有方案/复盘提炼决策与规则线索（经用户确认，方法见 `knowledge:knowledge-writing` 第 6 节）；空项目跳过。
- **空确认（全不选）** → 不建任何子目录，仅 `docs/README.md` 索引占位，AGENTS.md 目录段写"子目录按主题出现时再建"。

## docs/README.md 骨架（根入口：定位 + 目录索引 + 全局约定）

根 README 只回答三件事：

- **① 知识库怎么用**（根 → 目录 README → 文件）。
- **② 有哪些目录**（生成索引，只列目录）。
- **③ 所有目录都适用的全局约定**。

**不写**：逐文件清单、单个目录的写作规范（归目录 README §1）、状态跟踪、内容正文。生成器接管 `## 索引` 标题到下一个二级标题之间的内容（README 里不需要 HTML 注释）；根索引的目录级模式需 `project.yaml` 的 `nexusops.knowledge.enabled: true` + `index.root_mode: directories`（CLI ≥ 5.3.0）。

```markdown
# docs/ —— 设计与架构文档

> AGENTS.md 做地图指路；本目录按主题存知识。根 README 只做路由与全局约定，每个子目录自己维护「§1 介绍/规范 + §2 索引」。

## 索引

## 知识地图（按需查阅路径）

- 懂名词 → domain/ · 动链路 → flows/ · 动接口 → 代码/OpenAPI 看明细、services/ 看语义 · 问为什么 → decisions/ · 查机制 → architecture/（中间件/部署） · 走流程 → sop/ · 排错 → troubleshooting/ · 还技术债 → debt/ · 找原始资料 → references/

## 全局约定（跨目录）

- **准入三判据**：长期有效 / 代码表达不了 / 唯一真相源。
- **载体分流**：决策→decisions/、业务规则→domain/、契约语义→services/、字段级 schema/端点清单→直接读代码/OpenAPI（不写、不生成）、过程态→工作空间或 TODO。
- **命名与文头**：文件名=内容语义（日期前缀例外见各目录规范）；文头按文档类型补元数据。
- **保鲜与清理**：过期即删（git 兜底）；被取代且仍有存活引用时标 `deprecated` 并注明取代者，到期复核后删除。文档增删后跑 `nexusops-rules docs index` 同步 `## 索引` 段，`--check` 拦漂移。
- "AI 不知道就会写错"的进 AGENTS.md，"只是写不够好"的进本目录；living 文档禁墓碑句。
```

## 目录 README 骨架（每个有文件的目录一份；固定两段式）

§1 是人写的手册（稳定、可读）：写清目录定位与文件规范，**不要只写一句话**；§2 交给生成器。§1 建议覆盖：

- **定位**：这个目录放什么、什么时候该读它——首行 blockquote 会被根索引取作路由描述，一句话说清。
- **放什么 / 不放什么**：边界与归属，不放的内容指向哪个载体。
- **文件规范**：命名（内容语义，禁日期/里程碑；ADR/debt 日期前缀例外）、文头元数据、一篇一主题、禁过程态。
- **新增与清理**：落盘补文头；过期即删（被取代且有存活引用时标 `deprecated`）；删除后跑索引生成。
- **索引**：§2 `## 索引` 段（到下一个二级标题之间）由生成器维护，禁手改。

```markdown
# <目录>/ —— <一句话职责>

> 定位：这个目录放什么、何时读（根索引取本行作路由描述）。

## 约定

- 放什么：...
- 不放什么：...（→ 归属载体）
- 命名：...（内容语义；日期前缀仅 ADR/debt）
- 文头：...（frontmatter 必填字段）
- 新增/清理：落盘补文头；过期即删；删后跑 `nexusops-rules docs index`

## 索引


```

- 两段之外不写逐文件清单；`## 索引` 段由 `nexusops-rules docs index` 从文头/标题生成，`--check` 拦漂移。
- 父级 README 只路由到子目录 README，不复述子级清单；目录不写索引也能被根索引链到目录本身。

**`index.root_mode` 是什么**（`project.yaml` 的 `nexusops.knowledge.index.root_mode`，CLI ≥ 5.3.0）：

| 取值 | 根索引内容 | 适用 |
| --- | --- | --- |
| `files`（缺省） | 逐文件列举（组头 + 组内每个 md） | 小知识库 / 单层目录，不需要目录 README |
| `directories` | 只列目录，链到各目录 README，描述取该 README §1 首行 | 两段式目录 README 实践；文件清单归各目录 README，根索引不膨胀、不重复子级 |

目录 README 的 §2 索引（标记段）两种模式都生效：`docs index` 会接管所有带标记对的 `docs/<目录>/README.md`。

## 边界

- 知识文档写什么、怎么写、知识地图 → `knowledge:knowledge-writing`
- 需求流文档内容规约 → `product-design:product-design-method` 的 `requirements-lifecycle`
- 保鲜、漂移、深度契约与审计验收 → `knowledge:knowledge-audit`
- 技术债台账 → `knowledge:knowledge-debt`
- 全库整理编排 → `/knowledge:organize`（本插件入口命令）