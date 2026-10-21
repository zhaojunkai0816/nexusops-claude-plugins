# 知识目录装配（initialize/reorg 共用）——既有优先 + 证据驱动推导

> 本文件是 `ainmm:ainmm-knowledge` skill 的 reference（知识库结构装配·结构层），是装配流程的唯一真相源（SKILL.md 只给原则）。装配模型：**发现既有知识库 → 没有才推导新建 → 用户确认后创建**。推导用先例词表（四组参考结构）做启发，不预设套餐——结构跟项目走，项目自有目录名照样可用。**知识内容方法论**（沉淀判断/写法/知识地图/反向填实/保鲜）见同目录 [knowledge-methodology.md](knowledge-methodology.md)；**需求流目录细节**（落点约定/docs-convention.md/AGENTS.md 补丁）见同目录 [agile-docs-layout.md](agile-docs-layout.md)。

## 第一步：发现既有知识库（有就遵循，没有才建）

装配不是从「建 docs/」开始，是从「找知识库」开始——旧项目早有知识载体是常态：

| 既有形态 | 识别方式 | 治理方式 |
| --- | --- | --- |
| 已有 `docs/` 结构 | 直接可见 | **沿用既有目录**做增量治理（缺什么补什么：README 索引/知识地图/保鲜），不重排不另建 |
| wiki / 内部文档站 | README / AGENTS.md 指向的链接 | 知识库在仓外——只把「入口链接 + 什么问题查哪里」写进 AGENTS.md 与 docs README，**不在仓内复制建库** |
| 根目录散文档 / 代码目录内嵌 md | 散落的 `*.md` | 遵循现状就近治理（索引补一行），归拢整合是 `/ainmm:reorg` 的活，不是装配默认 |
| 独立文档仓 / git 子模块 | sibling 仓、submodule | 知识库在那个仓——同 wiki 处理，本仓只留指针 |
| **仓库即知识库** | 产物本体是知识/文档（文档站源码、方法论仓、插件市场这类） | 知识库不在 docs/ 子目录而在仓库整体——治理对象是根结构（README 即索引、目录即章节），不套「应用 + docs/」 |

**判定**：发现任一既有载体 → 先例词表仅作**补缺参考**（既有结构缺哪块补哪块，命名对齐既有词汇），治理项与用户确认后增量落地；什么都没有且用户需要知识库 → 走第二步推导新建。

## 第二步：证据驱动推导（无既有知识库时）

从扫描证据推导本项目的知识目录集——推导依据优先级：**既有结构 > 产物形态 > 领域信号 > 用户自述**：

1. **扫证据**：产物形态（应用 / 库 / CLI / 纯文档 / 双产物）；工作区布局三分支（单仓 / multi 工作区：根 + sibling 独立 git 子仓 / monorepo：单 git 仓多模块）；业务域信号（DDD 分层包、业务名词密集）；需求流信号（用户明说要跑 `/agile-dev`、已有 `docs/requirements/` 等目录）。
2. **推导目录集**：按证据从先例词表（下文四组）挑对应结构做**初始提案**——沿用先例命名的价值：组内目录互为覆盖约束（空目录=知识缺口清单）、知识地图路径惯例统一。证据指向先例没覆盖的形态（CLI+SDK 双产物、数据平台、monorepo 前端包……）是常态不是异常——按项目自己的词汇命名，README 索引写清定位即可。
3. **用户确认**：推导结果列给用户（每目录一句定位 + 依据），可增删改名。AskUserQuestion 是**可选交互形态**——选项多时用 multiSelect 勾选，用户已说明白或推导结果简单时直接列清单确认。**空提案 = 仅 README 兜底**（自然涌现，不是候选之一）。
4. **创建**：见文末「创建动作」。

## 先例词表（四组参考结构）

> 常见形态的参考结构：沿用命名可获覆盖约束与路径惯例，按项目词汇改也合法；整组采用是默认建议（组内目录互为覆盖约束），裁剪/混用/自定都行。

### 组一 · 业务知识组

业务系统核心知识——业务是什么/如何流转/提供什么/为什么这样设计/依赖什么/有什么参考，让 AI 不只认识技术栈、更认识业务。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `domain/` | 业务是什么：核心概念与元语消歧（同名不同义先查这）、业务规则与领域原则（幂等/一致性/降级/兼容）、状态流转；**业务不变式带编号定义唯一在这**（供 data-model 引用承载点，不重抄）；多业务域按「总览 + 每域一文件」组织（见 [knowledge-methodology.md](knowledge-methodology.md) 结构化知识组织节） | 业务名词密集、DDD 分层 |
| `flows/` | 业务如何流转：场景 → 链路（入口 API/同步调用/异步消息/异常与补偿） | 跨系统链路、异常补偿复杂 |
| `services/` | 系统提供什么：单仓=服务职责/接口契约/调用关系；工作区=模块清单+各模块对外契约；接口契约文档组织对齐 `java:java-api-design`（contract-deliverables：真相源随阶段切换、按域拆分、全局约定单一真相源） | 多服务/多模块、被依赖 |
| `decisions/` | 为什么这样设计：ADR（日期前缀命名 `YYYY-MM-DD-<slug>.md`，背景/备选/结论）+ 历史决策与兼容原因——业务规则勿凭代码臆断，先查这 | 有架构决策要留痕 |
| `infrastructure/` | 系统依赖什么：缓存/MQ/定时任务/deploy 等**中间件使用设计**（表结构定义归组三 `data-model/`，两组同勾不重复放） | 中间件依赖多 |
| `references/` | 权威参考：PRD/API 文档/数据字典——只放链接指针不复制正文 | 外部文档多 |

- **README 增设「知识地图（按需查阅路径）」段**，给 AI 确定性阅读路径（懂名词→domain · 动链路→flows · 问为什么→decisions · 查依赖→infrastructure · 找原始资料→references），写法见 [knowledge-methodology.md](knowledge-methodology.md)「知识地图」节。
- **一篇一主题**：一个业务概念/一条链路/一个服务或模块/一个决策，文件名即检索入口。
- **AGENTS.md 目录段片段**（沿用本组命名时写入）：
  ```
  - `docs/` —— 项目知识库（详见 docs/README.md 知识地图）：domain/ 业务领域（概念消歧/规则/状态机） · flows/ 业务流程（场景→链路） · services/ 服务与模块契约 · decisions/ 架构决策（ADR/兼容原因） · infrastructure/ 基础设施（缓存/MQ/中间件） · references/ 参考资料
  ```
- **出处**：目录体系借鉴京东海博《AI-Native 落地保障》库存知识库与高德《架构师 Agent 系统化落地》领域知识库实践（描述自写融合，非原文收录）。

### 组二 · 需求流组

跑 `/agile-dev` 的需求文档落点。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `requirements/` | 需规（用户故事+AC+业务规则+非目标），epic/feature/story 三层 | 跑 `/agile-dev:design` |
| `spec/` | 呈现详设（线框/字段/状态机/文案），story 驱动按需产 | 同上 |
| `backlog/` | 需求池（未确认要做） | 同上 |

- **机制产物**：本组建时额外产 `.claude/rules/docs-convention.md` 落点薄索引（≤10 行，agile-dev 各角色读它拿落点）——**只有本组建时产**。
- **细节**（完整目录树/命名规则/docs-convention 模板/AGENTS.md 目录段补丁）见 [agile-docs-layout.md](agile-docs-layout.md)。
- **注意**：DDD 分层不是本组信号（那是组一的）——不因扫到 DDD 自动建需求目录；本组只在用户确认需要时装配。

### 组三 · 应用设计组

应用/服务的技术设计文档（面向团队自身，不面向消费方）。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `architecture/` | 系统架构/模块划分/技术选型 | 后端应用/平台 |
| `design/` | 核心方案详设（状态机/流程/接口契约） | 有核心机制要详设 |
| `data-model/` | 数据模型知识（按业务域 ER/字段字典/约束与索引推导/决策；可执行 DDL 归工程侧 DB 脚本不进知识库，对齐 db:db-design-migration 产出物组织；与组一 `infrastructure/` 的边界——表结构归这，中间件使用设计归那，两组同勾不重复放） | 有 DB schema |
| `ops/` | 部署/运维/配置说明 | 有 `deploy/`、运维脚本 |

- **AGENTS.md 目录段片段**（按实际建目录列）：`architecture/ 架构 · design/ 详设 · data-model/ 数据模型 · ops/ 部署运维`。

### 组四 · 库/工具文档组

面向消费方/使用者的文档。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `guide/` | 快速开始/核心概念/使用指南 | 产物被消费或工具被使用 |
| `api/` | API 参考（方法/参数/返回） | 库有导出面 |
| `examples/` | 示例工程/用例 | 示例有教学价值 |
| `changelog/` | 面向使用者的分版本变更说明（根 `CHANGELOG.md` 发版流水归版本模块管——两者分工并存不重复） | 发版项目（与版本模块联动） |
| `troubleshooting/` | 常见问题与排错 | CLI/脚本集合 |
| `topics/` | 按主题组织的知识文档 | 纯 `*.md` 知识仓 |

- **AGENTS.md 目录段片段**（按实际建目录列）：`guide/ 使用指南 · api/ API 参考 · examples/ 示例 · changelog/ 版本变更 · troubleshooting/ 常见问题 · topics/ 主题文档`。

## 落位（正交维度，对所有组生效）

- **单仓**：`docs/` 在仓根。
- **多模块形态两变体**（判定口径 = 模块是否独立 git 仓，`git -C <模块> rev-parse` 成功即独立仓；multi 检测逻辑同 CRG multi，两处共用）：
  - **multi 工作区**（根 git + sibling 独立 git 子仓）：**知识库集中 workspace 根 `docs/`**——跨模块知识（产品域/端到端链路/模块契约/跨模块决策/共享基建）都在这；模块仓**默认不建**，某模块确有独有复杂度**经用户确认后按需薄建**（只建需要的目录，不搬全套）。两级分流：模块知识留模块、跨模块知识留工作区、接口处互相链接不复制。
  - **monorepo**（单 git 仓多模块。信号：`pnpm-workspace.yaml`、根 package.json `workspaces`、lerna·turbo.json、根 pom.xml 多 `<modules>`、`go.work`、apps·packages·services 目录各含构建文件）：**知识库集中仓根 `docs/`**（同工作区分流原则）；模块目录默认不建 docs/；模块特有上下文走**模块级 `<module>/AGENTS.md` 薄版**（~30-60 行）——Claude Code 在该子树工作（Read 该目录文件）时**按需加载**（嵌套指令机制：根 AGENTS.md 常驻、模块版按需，上下文不互相污染），无独有复杂度的模块不建（根「仓库布局」表一句话够）；模块专属红线可在根 `.claude/rules/` 用 `paths: <module>/**` frontmatter 限定加载（集中管理优于嵌套 `.claude/rules/` 目录）。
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

## 创建动作（用户确认后，initialize 步骤 4 / reorg 执行）

- **按确认的目录集建目录**（各一个 `.gitkeep`；已有目录跳过，同 initialize 一贯原则不覆盖）。**多模块形态**：目录建在根 `docs/`（multi = workspace 根、monorepo = 仓根），模块（子仓/模块目录）不建（用户确认薄建个别模块除外）。
- `docs/README.md` 索引按实际建的目录列（骨架模板见 `ainmm:ainmm-norms` 的 references/context-template.md）；**含组一目录 → 增设「知识地图（按需查阅路径）」段**（写法见 [knowledge-methodology.md](knowledge-methodology.md)「知识地图」节）。
- AGENTS.md「目录结构」段按确认的目录集拼片段（组一/组三/组四片段见各组；组二按 agile-docs-layout.md 补丁）；**多模块形态增补「仓库布局」表**（见「落位」节；monorepo 另按需生成模块级 `<module>/AGENTS.md` 薄版，模板同节）。
- **确认结果含需求流组** → 产 `.claude/rules/docs-convention.md` 落点薄索引（模板见 agile-docs-layout.md）；其余组不产。
- **含组一 + 存量系统**（已有代码）→ 可选**反向填实**（经用户确认，方法见 [knowledge-methodology.md](knowledge-methodology.md)「反向填实」节）；空项目跳过。
- **空确认（全不选）** → 不建任何子目录，仅 `docs/README.md` 索引占位，AGENTS.md 目录段写"子目录按主题出现时再建"。
