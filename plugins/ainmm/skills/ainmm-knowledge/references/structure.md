# 知识库结构与文档落点

跨项目通用。规范结构是目标态，不以项目既有布局为默认：旧项目的散落文档、自造目录只作「迁移来源」，迁进规范目录并统一命名。例外两项：「仓库即知识库」（产物本体是文档的仓，治理对象是根结构）与「外部 wiki/文档站」（仓内只留入口指针，不复制正文）。

初始化只建 `docs/` 与 `docs/README.md`（唯一入口）；各知识目录按需创建——有真实知识要落时再建，不预建空目录、不另设目录 README。根 README 与 ADR / 技术债骨架由 `knowledge-scaffold.py` 产出，不凭记忆重打。

需求流目录（`requirements/` / `spec/` / `backlog/`）同属结构装配，本 skill 只定义落点与目录形态。文档内容规约（story / AC / 字段约束 / spec 内容 / D 编号 / 文头 schema）的唯一真相源是 `product-design:product-design-method` 的 `requirements-lifecycle`。

## 适用

- 初始化项目知识库：建 `docs/` 根与唯一入口 README。
- 按需创建某个知识目录。
- 盘点既有知识载体与规范结构的偏差，产出迁移清单。
- 装配需求流目录落点与 AGENTS.md 目录段补丁。
- 生成 AGENTS.md「目录结构」段与 `docs/README.md` 骨架。

## 核心原则

- 初始化只建根：`docs/` + `docs/README.md`，不预建子目录、不预建空文件。
- 目录按需创建：有真实知识要落时再 `add <类型>`，空目录不是待办清单。
- 存量系统不反向生成现状文档：模块清单、依赖树、端点、字段、列字典直接读代码 / DDL / OpenAPI / CRG。
- 需求流目录经用户确认才装配：信号只参与推荐，不自动建目录。

相关 skill：

- 知识内容方法论（沉淀判断、写法、知识组织）见 [content.md](content.md)。
- 保鲜与审计见 [audit.md](audit.md)。
- 技术债见 [debt.md](debt.md)。

## 第一步：盘点既有布局与规范偏差（迁移来源，不是遵循对象）

先盘点既有载体与规范结构的偏差：

| 既有形态 | 识别方式 | 迁移处置 |
| --- | --- | --- |
| 已有 `docs/` 结构 | 直接可见 | 对账标准目录：符合规范的保留，自造/错位目录迁进标准目录（项目结构重组执行），补 README 索引/知识地图/保鲜 |
| wiki / 内部文档站 | README / AGENTS.md 指向的链接 | 知识库在仓外：只把「入口链接 + 什么问题查哪里」写进 AGENTS.md 与 docs README，不在仓内复制建库 |
| 根目录散文档 / 代码目录内嵌 md | 散落的 `*.md` | 迁移来源：归拢进标准目录，不在根目录就地长期保留。标准根载体例外：`README.md` / `AGENTS.md` / `TODO.md` / `PREREQUISITES.md` / `project.example.yaml` / `project.local.yaml` 按职责就地保留，不迁进 `docs/` |
| 独立文档仓 / git 子模块 | sibling 仓、submodule | 知识库在那个仓，同 wiki 处理，本仓只留指针 |
| 仓库即知识库 | 产物本体是知识/文档（文档站源码、方法论仓、插件市场这类） | 知识库不在 docs/ 子目录而在仓库整体，治理对象是根结构（README 即索引、目录即章节），不套「应用 + docs/」 |

判定：发现任一既有载体 → 标准目录是目标结构，逐项对账出偏差清单（自造目录、错位文件、命名不合规），迁移方案与用户确认后由项目结构重组入口执行。无既有载体 → 直接按第二步初始化。

## 第二步：建根 + 按需建目录

初始化与按需创建都用脚本，确定性落盘：

```bash
# 建 docs/ 与 docs/README.md（幂等，已存在跳过）
python3 <插件>/scripts/knowledge-scaffold.py init

# 有真实知识要落时，按需建某个目录与其 README
python3 <插件>/scripts/knowledge-scaffold.py add decisions

# 列出标准目录与一句话定位
python3 <插件>/scripts/knowledge-scaffold.py list
```

- 目录名与 `nexusops-knowledge docs check` 的标准知识组一致，不自造顶层目录。
- 证据指向标准目录没覆盖的形态（CLI+SDK 双产物、数据平台、monorepo 前端包等）→ 用标准目录承载，必要时在目录内加子目录，不加顶层目录。
- 需求流目录（`requirements/` / `spec/` / `backlog/`）只在用户确认要跑需求流时建，不因扫到 DDD 自动建。
- 多模块形态：知识库集中根 `docs/`（multi = workspace 根、monorepo = 仓根），模块目录默认不建，见「落位」节。

## 标准知识目录（按需创建）

| 目录 | 定位 | 什么时候建 |
| --- | --- | --- |
| `domain/` | 业务是什么：概念与元语消歧、业务规则与不变式、状态流转 | 业务名词密集、DDD 分层、业务规则反复被问 |
| `flows/` | 业务如何流转：场景 → 链路（入口 / 同步 / 异步 / 异常补偿） | 跨系统链路、异常补偿复杂 |
| `services/` | 系统对外承诺什么：职责边界、契约语义、依赖所有权、SLA | 多服务 / 多模块、被下游依赖 |
| `decisions/` | 决策动因：已拍板的 ADR 与兼容原因 | 有架构决策要留痕 |
| `references/` | 权威参考：PRD、外部规范、官方文档快照 | 外部文档多 |
| `architecture/` | 查机制：系统架构、模块划分、中间件与部署、子系统详设 | 后端应用 / 平台 |
| `ui/` | 前端呈现：页面路由、交互流程、组件与视觉规范 | 有前端 / 工作台界面 |
| `sop/` | 走流程：会重复、做错有代价、可步骤化的操作规范 | 有需人工按流程执行的重复操作 |
| `troubleshooting/` | 排错：现象 → 根因 → 处理 → 复验的故障案例库 | 系统已运行，故障反复出现 |
| `debt/` | 还技术债：已存在实现的可描述维护成本台账 | 存量系统持续演进、架构评审产债务 |
| `guide/` | 面向使用者的快速开始与使用指南 | 产物被消费或工具被使用 |
| `examples/` | 有教学价值的示例工程与用例 | 示例有教学价值 |
| `changelog/` | 面向使用者的分版本变更说明 | 发版项目（与版本模块联动） |
| `topics/` | 按主题组织的开发知识 | 纯 `*.md` 知识仓或主题调研多 |
| `api/` | 对外接口契约：CLI / HTTP 契约与语义承诺 | 有对外协议要说明 |
| `requirements/` | 需规：用户故事 + AC + 业务规则与字段约束 + 非目标 | 用户确认要跑需求流 |
| `spec/` | 技术交付设计：story 设计 + feature 共享基线 | 同上 |
| `backlog/` | 需求池：未确认要做的候选需求 | 同上 |

- 一篇一主题：一个业务概念 / 一条链路 / 一个服务或模块 / 一个决策，文件名即检索入口。
- 术语表（`domain/glossary.md`）：懒填充，被反复误读的术语才收；每词条一小节（定义 + 「别这么用」清单）；audit 对 glossary 免深度契约。
- 中间件与配置不进 `domain/`：缓存/MQ/定时任务的使用机制归 `architecture/<子系统>/`，选型理由归 `decisions/`。
- `services/` 只写承诺不写清单：契约 = 行为承诺；模块分层与类落点归 `architecture/` 或 rules。
- 数据架构设计不在独立目录：ER、约束 / 索引推导、数据形态取舍归 `architecture/<子系统>/`；字段 / 列结构与 DDL 以模型代码 / 迁移脚本为唯一真相源，不写字典。

## 需求流目录（用户确认后装配）

- 落点约定真相源：装配时把 AGENTS.md「目录结构」段补丁落盘（agile-dev 各角色读它拿落点），不另产 rules 薄索引。
- 目录形态：spec 目录镜像 requirements（逐字一致，禁在 `docs/spec/` 根下平铺）。
  - story 文件名 `story-<简短标识>.md`，与需规 story 同名。feature 共享基线固定 `_baseline.md`。
  - 命名细则与内容规约见 `product-design:product-design-method` 的 `requirements-lifecycle` §4–5。
- DDD 分层不是本组信号（那是 `domain/` 的），不因扫到 DDD 自动建需求目录。
- AGENTS.md 目录段补丁（本组装配时追加）：

  ```markdown
  - `docs/` —— 项目文档库（详见 docs/README.md）。
    - **敏捷需求流形态**（跑敏捷需求流技术链的项目）：
      - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规（产品视角：用户故事 + AC + 业务规则与字段约束表 + 非目标）
      - `docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— story 交付设计（每 story 必产，与需规 story 同名同层）
      - `docs/spec/epic-<kebab>/feature-<kebab>/_baseline.md` —— feature 共享基线（按需：同 feature 两个及以上 story 共享非平凡设计时建）
      - `docs/flows/<链路名>.md` —— 域级关键链路时序图（设计稿 → 实现后校准）
      - `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇 + 子系统蓝图
      - `docs/backlog/` —— 需求池（未确认要做）
      - 工程产物（tasks/review/test）落 `.claude/specs/<specId>/`；项目级任务清单 → 根 `TODO.md`；会话 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`
      - 内容规约（story/AC/字段约束/spec 内容/D 编号/文头）见 `product-design:product-design-method` 的 `requirements-lifecycle`；flow 图方法见架构方法论
      - <扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">
  ```

  > 扫不到项目既有 epic/feature 清单时保留占位符，不臆造。

## 落位（正交维度，对所有目录生效）

### 单仓与多模块形态

- 单仓：`docs/` 在仓根。
- 多模块形态两变体（判定口径 = 模块是否独立 git 仓，`git -C <模块> rev-parse` 成功即独立仓。multi 检测逻辑同 CRG multi，两处共用）：
  - multi 工作区（根 git + sibling 独立 git 子仓）：知识库集中 workspace 根 `docs/`。
    - 跨模块知识（产品域/端到端链路/模块契约/跨模块决策/共享基建）都在工作区根。
    - 模块仓默认不建，某模块确有独有复杂度经用户确认后按需薄建（只建需要的目录，不搬全套）。
    - 两级分流：模块知识留模块，跨模块知识留工作区，接口处互相链接不复制。
  - monorepo（单 git 仓多模块）：知识库集中仓根 `docs/`，模块目录默认不建 docs/，分流原则同 multi 工作区。
    - 信号（JS 生态）：`pnpm-workspace.yaml`、根 package.json `workspaces`、lerna·turbo.json。
    - 信号（多模块构建）：根 pom.xml 多 `<modules>`、`go.work`、apps·packages·services 目录各含构建文件。
    - 模块特有上下文走模块级 `<module>/AGENTS.md` 薄版（~30-60 行），该子树工作（Read 该目录文件）时按需加载。
    - 薄版与根 AGENTS.md 常驻分层加载，上下文不互相污染。无独有复杂度的模块不建（根「仓库布局」表一句话够）。
    - 模块专属红线可在根 `.claude/rules/` 用 `paths: <module>/**` frontmatter 限定加载。
    - 集中管理优于嵌套 `.claude/rules/` 目录。

### 多模块形态 AGENTS.md 增补

- 多模块形态 AGENTS.md 增补「仓库布局」表（工作区地图职责，multi 行对象 = 子仓、monorepo 行对象 = 模块目录）：

  ```markdown
  ## 仓库布局

  | 目录 | 技术栈 | 职责 |
  | --- | --- | --- |
  | `<module-a>/` | <栈> | <一句话职责；对外契约见 docs/services/> |
  | ... | | |

  > <multi：各模块是独立 git（操作 `git -C <repo>`），跨模块知识在本工作区 docs/；模块内部知识留模块（如有模块 docs/），接口处互相链接不复制。>
  > <monorepo：单 git 仓多模块（git 操作同仓）；跨模块知识在仓根 docs/；模块特有上下文在 `<module>/AGENTS.md`（若有），接口处互相链接不复制。>
  ```

- monorepo 模块级 AGENTS.md 薄版模板（经用户确认、为确有独有复杂度的模块生成，initialize 步骤 3 扫模块实际填实）：

  ```markdown
  # <模块名>

  <一句话模块定位——根 AGENTS.md「仓库布局」表该行职责的展开。>

  ## 技术栈（只写与根不同的）

  ## 起停/构建（模块内命令，根级已有的不重复）

  ## 目录结构（AI 不知道会写错的）

  ## 禁止事项（模块特有红线；通用红线在根 AGENTS.md / .claude/rules/）
  ```

### 不进知识库的归置

- 执行用任务清单不进知识库：「写个 todo / 任务清单 / 开发顺序 / 排期」这类勾选执行的清单 → 仓库根 `TODO.md`。
  - TODO.md 是勾选制工作文件，干完删或归 git 历史，项目已有任务载体如 issue/看板则沿用既有。
  - 与 specId 绑定的批次任务 → 工作空间 `.claude/specs/<specId>/`。
  - 会话/未完成工作 todo → `.claude/todo/<YYYYMMDD>-<slug>.md`（日期在前，一个批次/会话一个文件）。
  - 条目写清背景 / 现状 / 处理动因 / 选项与建议 / 回退 / 证据或文件落点，编号只是锚点。
  - 条目用多级标题组织，表格只用于真正的矩阵或对照，不作为条目容器。只留一句话或一个编号的条目不收。
  - todo 只放未完成事项：做完的立即删除，文件保持能一眼扫完。
  - 已实现落代码/测试、已决策落 `decisions/` ADR、已沉淀落 `debt/`/`backlog/`。
  - 禁落 docs/ 知识目录：architecture/、ui/、decisions/ 都不是计划的家。
  - AGENTS.md「目录结构」段给根 `TODO.md` 列一行（存在时）。
- 环境预装清单不进知识库：外部依赖（工具链版本/CLI/依赖服务/一键体检）落仓库根 `PREREQUISITES.md`（标准根载体，团队共享入库）。
  - PREREQUISITES.md 由项目初始化生成、项目上下文对账维护。机器私有值仍在 `project.local.yaml`。

## 创建动作（初始化 / 按需 / 结构重组）

- 初始化：`knowledge-scaffold.py init` 建 `docs/` + `docs/README.md`（唯一入口），不建子目录。
- 按需：有真实知识要落时 `knowledge-scaffold.py add <类型>` 建目录，不建目录 README。
  - 目录已存在跳过，不覆盖。
  - 目录定位统一在根 README，不另设逐目录手册。
- 根 README 的目录表由脚本按标准目录生成，不手改单目录规范。
- 知识地图段随根 README 一起产出，给 AI 确定性阅读路径（写法见 [content.md](content.md)「知识地图」节）。
- AGENTS.md「目录结构」段写 `docs/` 一行指针，按需列已建目录。
  - 多模块形态增补「仓库布局」表（见「落位」节）。monorepo 另按需生成模块级 `<module>/AGENTS.md` 薄版（模板见「落位」节）。
- 确认要跑需求流 → AGENTS.md 目录段追加「需求流目录」补丁。
- 存量系统（已有代码）→ 不从代码反向生成现状文档，只从既有方案/复盘提炼决策与规则线索（经用户确认，空项目跳过）。
  - 提炼方法见 [content.md](content.md) 的「存量系统：不反向生成文档」节。
- 没有子目录 → 仅 `docs/README.md` 兜底，AGENTS.md 目录段写「子目录按需创建」。

## docs/README.md 骨架（唯一入口：目录定位 + 索引 + 知识地图 + 全局约定）

根 README 只回答四件事：

- ① 知识库怎么用（本文件 → 目录 → 文件）。
- ② 每个目录放什么、什么时候建（目录表）。
- ③ 有哪些文件（生成索引）。
- ④ 所有目录都适用的全局约定。

不写：逐目录手册、状态跟踪、内容正文。生成器接管 `## 索引` 标题到下一个二级标题之间的内容（README 里不需要 HTML 注释）。索引用缺省 `files` 模式（逐文件列举），不依赖目录 README。

```markdown
# docs/ —— 项目知识库

> 项目知识库唯一入口：本文件维护全局介绍、目录定位、知识地图与跨目录约定。子目录按需创建，不另设 README。

## 目录（按需创建）

| 目录 | 放什么 | 什么时候建 |
| --- | --- | --- |
| `domain/` | 业务概念与元语消歧、业务规则与不变式、状态流转 | 业务名词密集、DDD 分层 |
| ... | ... | ... |

## 索引

## 知识地图（按需查阅路径）

- 懂名词 → domain/ · 动链路 → flows/ · 动接口 → 代码/OpenAPI 看明细、services/ 看语义 · 问动因 → decisions/ · 查机制 → architecture/（中间件/部署） · 走流程 → sop/ · 排错 → troubleshooting/ · 还技术债 → debt/ · 找原始资料 → references/

## 全局约定（跨目录）

- **准入三判据**：长期有效 / 代码表达不了 / 唯一真相源。
- **载体分流**：决策→decisions/、业务规则→domain/、契约语义→services/、字段级 schema/端点清单→直接读代码/OpenAPI（不写、不生成）、过程态→工作空间或 TODO。
- **命名与文头**：文件名=内容语义（日期前缀例外：ADR/debt）；文头按文档类型补元数据。
- **保鲜与清理**：过期即删（git 兜底）；被取代且仍有存活引用的，注明取代者并保留到复核，到期删除。文档增删后跑 `nexusops-knowledge docs index` 同步 `## 索引` 段，`--check` 拦漂移。
- "AI 不知道就会写错"的进 AGENTS.md，"只是写不够好"的进本目录；living 文档禁墓碑句。
```

- 目录表随标准目录清单维护，不逐目录建 README。
- `## 索引` 段由 `nexusops-knowledge docs index` 从文头/标题生成，`--check` 拦漂移。
