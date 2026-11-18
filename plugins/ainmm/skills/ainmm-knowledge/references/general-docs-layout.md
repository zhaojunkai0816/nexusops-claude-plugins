# 知识目录装配（initialize/reorg 共用）——规范结构目标态 + 偏差迁移

> 本文件是 `ainmm:ainmm-knowledge` skill 的 reference（知识库结构装配·结构层），是装配流程的唯一真相源（SKILL.md 只给原则）。装配模型：**盘点既有布局偏差 → 按需选组 → 迁移进规范结构 → 用户确认后落盘**。

> 先例词表（五组参考结构）是**规范目标**（不是参考命名）：组可裁剪，但选定组的目录名与组织必须规范，不保留项目自造结构；既有布局只作迁移来源。

相关分册：

- **知识内容方法论**（沉淀判断/写法/知识组织/知识地图/反向填实/回源）见同目录 [knowledge-methodology.md](knowledge-methodology.md)。
- 保鲜与审计见 [knowledge-audit.md](knowledge-audit.md)。
- 技术债见 [knowledge-debt.md](knowledge-debt.md)。
- **需求流目录细节**（落点约定/AGENTS.md 目录段补丁）见同目录 [agile-docs-layout.md](agile-docs-layout.md)。

## 第一步：盘点既有布局与规范偏差（迁移来源，不是遵循对象）

装配不是「照抄既有」，是「按规范收敛」——先盘点既有载体与规范结构的偏差：

| 既有形态 | 识别方式 | 迁移处置 |
| --- | --- | --- |
| 已有 `docs/` 结构 | 直接可见 | **对账规范结构**：符合规范的保留，自造/错位目录迁进规范目录（reorg 执行），补 README 索引/知识地图/保鲜 |
| wiki / 内部文档站 | README / AGENTS.md 指向的链接 | 知识库在仓外——只把「入口链接 + 什么问题查哪里」写进 AGENTS.md 与 docs README，**不在仓内复制建库** |
| 根目录散文档 / 代码目录内嵌 md | 散落的 `*.md` | **迁移来源**：归拢进规范目录（`/ainmm:reorg`），不在根目录就地长期保留。**标准根载体例外**：`README.md` / `AGENTS.md` / `TODO.md` / `PREREQUISITES.md` / `project.example.yaml` / `project.local.yaml` 按职责就地保留，不迁进 `docs/` |
| 独立文档仓 / git 子模块 | sibling 仓、submodule | 知识库在那个仓——同 wiki 处理，本仓只留指针 |
| **仓库即知识库** | 产物本体是知识/文档（文档站源码、方法论仓、插件市场这类） | 知识库不在 docs/ 子目录而在仓库整体——治理对象是根结构（README 即索引、目录即章节），不套「应用 + docs/」 |

**判定**：发现任一既有载体 → 先例词表是**目标结构**，逐项对账出偏差清单（自造目录/错位文件/命名不合规），迁移方案与用户确认后由 `/ainmm:reorg` 执行；外部 wiki 只留指针；「仓库即知识库」按产物形态例外处理。无既有载体 → 直接按第二步选组创建。

## 第二步：按需选组（规范结构内）

从扫描证据决定**选哪些组**（组可裁剪），目录命名与组织一律用规范：

1. **扫证据**：产物形态（应用 / 库 / CLI / 纯文档 / 双产物）；工作区布局三分支（单仓 / multi 工作区：根 + sibling 独立 git 子仓 / monorepo：单 git 仓多模块）；业务域信号（DDD 分层包、业务名词密集）；需求流信号（用户明说要跑 `/agile-dev`、已有 `docs/requirements/` 等目录）。
2. **选组提案**：按证据从先例词表（下文五组）挑需要的组做**初始提案**——组内目录互为覆盖约束（空目录=知识缺口清单）、知识地图路径惯例统一。证据指向先例没覆盖的形态（CLI+SDK 双产物、数据平台、monorepo 前端包……）→ 仍用规范组承载，必要时在规范目录内加子目录，**不新造顶层自定目录**。
3. **用户确认**：推导结果列给用户（每目录一句定位 + 依据），可增删组；组内规范目录名不改。AskUserQuestion 是**可选交互形态**——选项多时用 multiSelect 勾选，用户已说明白或推导结果简单时直接列清单确认。**空提案 = 仅 README 兜底**（自然涌现，不是候选之一）。
4. **创建**：见文末「创建动作」。

## 先例词表（五组参考结构）

> 规范结构：**组可裁剪，组内目录名与组织必须规范**（不自造顶层目录、不改规范目录名）。整组采用是默认建议（组内目录互为覆盖约束）；先例没覆盖的形态在规范目录内扩展子目录。

### 组一 · 业务知识组

业务系统核心知识——业务是什么/如何流转/提供什么/为什么这样设计/依赖什么/有什么参考，让 AI 不只认识技术栈、更认识业务。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `domain/` | 业务是什么：核心概念与元语消歧（同名不同义先查这）、业务规则与领域原则（幂等/一致性/降级/兼容）、状态流转；**业务不变式带编号定义唯一在这**（供 data-model 引用承载点，不重抄）；多业务域按「总览 + 每域一文件」组织（见 [knowledge-methodology.md](knowledge-methodology.md) 结构化知识组织节） | 业务名词密集、DDD 分层 |
| `flows/` | 业务如何流转：场景 → 链路（入口 API/同步调用/异步消息/异常与补偿） | 跨系统链路、异常补偿复杂 |
| `services/` | 系统提供什么：单仓=服务职责/接口契约/调用关系；工作区=模块清单+各模块对外契约；接口契约文档组织对齐 `java:java-api-design`（contract-deliverables：真相源随阶段切换、按域拆分、全局约定单一真相源） | 多服务/多模块、被依赖 |
| `decisions/` | 为什么这样设计：ADR（日期制命名 `adr-YYYYMMDD-<slug>.md`，**不编号**——删篇不重排/不留空洞；背景/备选/结论）+ 历史决策与兼容原因——业务规则勿凭代码臆断，先查这。**只收已拍板的设计裁定**（写得出背景 + 被否备选的才是决策）；**不收**任务清单/开发计划（执行用→根 `TODO.md`/工作空间）、状态跟踪、业务规则（→`domain/`） | 有架构决策要留痕 |
| `infrastructure/` | 系统依赖什么：缓存/MQ/定时任务/deploy 等**中间件使用设计**（表结构定义归组三 `data-model/`，两组同勾不重复放） | 中间件依赖多 |
| `references/` | 权威参考：PRD/API 文档/数据字典——只放链接指针不复制正文 | 外部文档多 |

- **README 增设「知识地图（按需查阅路径）」段**，给 AI 确定性阅读路径（懂名词→domain · 动链路→flows · 问为什么→decisions · 查依赖→infrastructure · 找原始资料→references），写法见 [knowledge-methodology.md](knowledge-methodology.md)「知识地图」节。
- **一篇一主题**：一个业务概念/一条链路/一个服务或模块/一个决策，文件名即检索入口。
- **AGENTS.md 目录段片段**（沿用本组命名时写入）：
  ```
  - `docs/` —— 项目知识库（详见 docs/README.md 知识地图）：domain/ 业务领域（概念消歧/规则/状态机） · flows/ 业务流程（场景→链路） · services/ 服务与模块契约 · decisions/ 架构决策 ADR（已拍板裁定+为什么；任务/计划不进） · infrastructure/ 基础设施（缓存/MQ/中间件） · references/ 参考资料
  ```
- **出处**：目录体系借鉴京东海博《AI-Native 落地保障》库存知识库与高德《架构师 Agent 系统化落地》领域知识库实践（描述自写融合，非原文收录）。

### 组二 · 需求流组

跑 `/agile-dev` 的需求文档落点。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `requirements/` | 需规（用户故事+AC+业务规则与字段约束表+非目标），epic/feature/story 三层 | 跑 `/agile-dev:design` |
| `spec/` | 技术 spec 两层，目录镜像 requirements（`epic-<kebab>/feature-<kebab>/`，禁平铺）：story 交付设计（每 story 必产，实现切片 + 验收锚点）+ 同目录 `_baseline.md` 共享基线（按需：≥2 story 共享非平凡呈现/交互/契约设计）；字段约束取值在 story | 同上 |
| `backlog/` | 需求池（未确认要做） | 同上 |

- **机制产物**：本组建时落 AGENTS.md「目录结构」段需求流补丁（落点约定真相源，agile-dev 各角色读它拿落点），**不另产 rules 薄索引**——**只有本组建时落**。
- **细节**（完整目录树/命名规则/AGENTS.md 目录段补丁）见 [agile-docs-layout.md](agile-docs-layout.md)。
- **注意**：DDD 分层不是本组信号（那是组一的）——不因扫到 DDD 自动建需求目录；本组只在用户确认需要时装配。

### 组三 · 应用设计组

应用/服务的技术设计与操作文档（面向团队自身，不面向消费方）。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `architecture/` | 系统架构/模块划分/技术选型 + 机制/子系统详设（状态机/流程/核心算法按 `architecture/<子系统>/<主题>.md` 蓝图主题文档落，**不单设详设目录**）；**产出方法经 `architecture:explore`（证据模型 + 视图 + 图选型），本节只管落点** | 后端应用/平台 |
| `ui/` | 前端呈现知识：页面/路由清单、线框、交互流程、组件与视觉规范（后端机制详设不在这——归 `architecture/` 子系统蓝图） | 有前端/工作台界面 |
| `data-model/` | 数据模型知识（按业务域 ER/字段字典/约束与索引推导/决策；可执行 DDL 归工程侧 DB 脚本不进知识库，对齐 db:db-design-migration 产出物组织；与组一 `infrastructure/` 的边界——表结构归这，中间件使用设计归那，两组同勾不重复放） | 有 DB schema |
| `ops/` | 部署/运维/配置说明——系统运维的「是什么」：环境/拓扑/配置项语义/发布机制设计（与 `sop/` 分工：这边说明设计与事实，那边写操作步骤） | 有 `deploy/`、运维脚本、线上服务 |
| `sop/` | **步骤化操作流程（SOP/Runbook）**：人要重复执行、跳步或做错有代价的流程一篇一流程——系统操作类（发版/回滚/扩容/数据订正/故障应急）+ 团队流程类（需求评审/代码合入/值班交接/权限申请/新人上手），写法见 [knowledge-methodology.md](knowledge-methodology.md) SOP 节 | 有需人工按流程执行的重复操作（要发版/有应急/流程靠口口相传） |
| `debt/` | **技术债台账**：已存在实现的可描述维护成本（设计/代码/测试/文档/依赖/运维/数据）。`README.md` 只做索引（一行一条链到详情，状态/偿还进度/复审日期在详情文件不抄进索引），**每笔债务有详情记录**（默认 `debt-YYYYMMDD-<域>-<序号>-<slug>.md`；同模块可合并为模块级文件，一条债一个 `#` 标题 + 固定小节「成因与取舍 / 影响 / 偿还（建议 / 成功判据 / 回退 / 触发 / 承接）/ 证据」，不用表格承载条目；类型前缀 + 登记日期，与 ADR 同构）；索引完整性由 `nexusops-rules docs check` 的 `docs-debt-index`（ERROR）机检（详情文件漏登记即拦）；代码级债务在代码现场留 `DEBT-<域>-<序号>` 注释标记；偿还即删详情文件 + 索引行 + 标记、接受项定期复审（写法见 [knowledge-debt.md](knowledge-debt.md) 与 [debt-template.md](debt-template.md)） | 存量系统持续演进 / 架构评审产债务 / 质量度量暴露存量高分清单 |

- **AGENTS.md 目录段片段**（按实际建目录列）：`architecture/ 架构与子系统详设 · ui/ 前端呈现 · data-model/ 数据模型 · ops/ 部署运维 · sop/ 操作流程 · debt/ 技术债台账`。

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

### 组五 · 模块卡片组

每个模块一张入口卡——AI/新人找「这个模块是什么、边界在哪、该看哪」的确定性入口；机器可读模块树给 agent 低成本检索与覆盖检查（缺哪张卡一眼可见）。

| 目录/文件 | 定位 | 适用信号 |
| --- | --- | --- |
| `modules/<slug>.md` | **模块知识卡片，一模块一文件**（不是一模块一目录），五固定小节：概述（定位与边界）/ 技术栈 / 架构与依赖方向 / 编码规范投影 / 特殊配置与命令 | 多模块系统；AI 需确定性模块入口；要按模块对账知识覆盖 |
| `modules/_index.yaml` | 机器可读模块树：`module` / `slug` / `scope` / `children` / `related_to`（带 reason）——initialize/bootstrap 从图谱 communities + 卡片 frontmatter 聚合生成 | 同上；agent 检索入口（`docs/README.md` 仍做人读索引，二者不冲突） |

- **卡是入口 + 投影，不是明细副本**：小节写厚（约 >30 行）→ 下沉独立页进既有主题轴（architecture/services/domain…），卡留一行链接——明细的唯一真相源在主题轴，卡永不复制明细。
- **文头 `metadata`**：`module` / `scope`（模块路径）+ 保鲜协议字段（`source_files` / `anchor_commit` / `confirmed`，见 [knowledge-methodology.md](knowledge-methodology.md) 文头元数据节）。
- **防双真相源两条硬约束**（写法详见 [knowledge-methodology.md](knowledge-methodology.md) 模块知识卡片节）：编码规范小节不定义规则、只指向项目 `.claude/rules/`；只引用需求 ID、不定义 ID。
- **落点固定**：`docs/modules/` 是规范落点；项目已有模块映射文档时迁移/合并进 `docs/modules/`（`_index.yaml` 承载机器索引），不另立平行位置。
- **AGENTS.md 目录段片段**（沿用本组命名时写入）：`modules/ 模块知识卡片（一模块一文件 + 机器可读索引 _index.yaml）`。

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

- **执行用任务清单不进知识库**：「写个 todo / 任务清单 / 开发顺序 / 排期」这类勾选执行的清单 → 仓库根 `TODO.md`（勾选制工作文件，干完删或归 git 历史；项目已有任务载体如 issue/看板则沿用既有）；与 specId 绑定的批次任务 → 工作空间 `.claude/specs/<specId>/`（需求流项目）；会话/未完成工作 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`（**日期在前**，一个批次/会话一个文件）。
  - **条目写清背景 / 现状 / 为什么需要处理 / 选项与建议 / 回退 / 证据或文件落点，编号只是锚点**——用多级标题组织，表格只用于真正的矩阵或对照，不作为条目容器；只留一句话或一个编号的条目不收。
  - **todo 只放未完成事项**：做完的立即删除，已实现落代码/测试、已决策落 `decisions/` ADR、已沉淀落 `debt/`/`backlog/`，文件保持能一眼扫完。
  - **禁落 docs/ 知识目录**——architecture/、ui/、decisions/ 都不是计划的家（执行清单干完即弃，不满足知识准入）；AGENTS.md「目录结构」段给根 `TODO.md` 列一行（存在时）。
- **环境预装清单不进知识库**：外部依赖（工具链版本/CLI/依赖服务/一键体检）落仓库根 `PREREQUISITES.md`（标准根载体，团队共享入库；由 `/ainmm:initialize` 2.8 生成、`/ainmm:update` 对账）；机器私有值仍在 `project.local.yaml`，不写进清单。

## 创建动作（用户确认后，initialize 步骤 4 / reorg 执行）

- **按确认的目录集建目录**（各一个 `.gitkeep` 作空目录占位，目录内落首篇文档后即删——ainmm 插件 hook 在 SessionStart/Stop 自动清理；已有目录跳过，同 initialize 一贯原则不覆盖）。**多模块形态**：目录建在根 `docs/`（multi = workspace 根、monorepo = 仓根），模块（子仓/模块目录）不建（用户确认薄建个别模块除外）。
- `docs/README.md` 索引按实际建的目录列（骨架模板见 `ainmm:ainmm-norms` 的 references/context-template.md；建议 `index.root_mode: directories`，根索引只列目录）；**含组一目录 → 增设「知识地图（按需查阅路径）」段**（写法见 [knowledge-methodology.md](knowledge-methodology.md)「知识地图」节）。
- **每个确认的目录建一份 `<目录>/README.md`（固定两段式）**：§1 目录手册（定位、放什么/不放什么、命名、文头、新增与清理——从扫描证据填实，禁一句话占位）+ §2 `## 索引` 段（到下一个二级标题之间，生成器维护）。
- AGENTS.md「目录结构」段按确认的目录集拼片段（组一/组三/组四片段见各组；组二按 agile-docs-layout.md 补丁）；**多模块形态增补「仓库布局」表**（见「落位」节；monorepo 另按需生成模块级 `<module>/AGENTS.md` 薄版，模板同节）。
- **确认结果含需求流组** → AGENTS.md 目录段追加需求流补丁（见 agile-docs-layout.md，不产 rules 薄索引）；其余组不落。
- **含组一 + 存量系统**（已有代码）→ 可选**反向填实**（经用户确认，方法见 [knowledge-methodology.md](knowledge-methodology.md)「反向填实」节）；空项目跳过。
- **空确认（全不选）** → 不建任何子目录，仅 `docs/README.md` 索引占位，AGENTS.md 目录段写"子目录按主题出现时再建"。
