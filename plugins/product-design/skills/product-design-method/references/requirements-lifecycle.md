# 文档体系规范

> 文档放哪、怎么命名、怎么流转、什么风格、什么视角（architecture / backlog / requirements / spec）。本规则是「必须 / 禁止」。
> 体系总览见项目文档目录的 README（若有）。产出模板不在这里重复：epic `_index.md` 走 `product-design:pm-prd` skill、story 走 `product-design:pm-story-split` skill，本规则只管约定。

## 一、四个目录（按「实现状态 + 文档视角」分）

### `backlog/` -- 需求池（方案未定 / 待讨论 / 可能不做）

- 放什么：还没确认要做的需求，三类：
  - 讨论中：还没想清楚，idea、草稿、模糊方向、待探讨的问题。
  - 方案可变：有雏形但方案随时可能推翻重做。
  - 可能不做：暂存备查、未必落地。
- 结构：自由（一句话 idea / 半成品草稿 / 待讨论草稿均可），不强求 epic-feature-story。
- 落盘：跑 `nexusops-knowledge docs new backlog --slug <kebab>` 建骨架（背景 / 价值 / 代价 / 触发条件），再按成熟度填；未成型的 idea 留会话草稿，不落知识库。
- 去向：确认要做时，迁入 `requirements/`（标 `planned`），用 pm 技能写规格。
- 与 requirements 的分界：分界线是「是否已确认要做」，不是「是否已动手开发」。确认要做（哪怕还没动手）就进 `requirements/` 标 `planned`，未确认 / 方案飘忽 / 可能不做就留 `backlog/`。

### `requirements/` -- 需求规格（已确认要做 / 已开发）

- 放什么：已确认要做的需求（含「准备实现但还没动手」的）。强制 epic-feature-story 三层（见「requirements/ 三层结构与命名」节）。
- 三态（epic `_index.md` 顶部标其一，见「生命周期与状态流转」节）：`planned` / `in_progress` / `implemented`。
- 视角：产品视角（用户故事 + 验收标准 + 业务规则 + 字段约束取值），不掺代码实现（见「requirements/ 是产品设计文档」节）。
- 红线：还没确认要做的需求绝不放 `requirements/`（放 `backlog/`）。

### `spec/` -- story 契约 + feature 共享基线（长期）

- 目录镜像 requirements，禁止平铺：spec 路径 = `docs/spec/epic-<kebab>/feature-<kebab>/`，目录名与需规侧逐字一致。给定需规 `docs/requirements/epic-<kebab>/feature-<kebab>/story-x.md`，story 契约就是 `docs/spec/epic-<kebab>/feature-<kebab>/story-x.md`，不用搜、不用猜。
- 分两层：
  - story 契约（每 story 必产）：`story-<简短标识>.md`。只装长期事实：范围边界（做什么 / 明确不做什么）、结果锚点（产物与消费方 / 证据类型 / 关联 AC/R / 可破坏点）、技术决策 D 表、技术债与临时实现索引、验收锚点索引。不装实现叙事。
  - feature 共享基线（按需）：`_baseline.md`。仅当同 feature 有 ≥2 个 story 共享非平凡设计时建，装跨 story 稳定的呈现/交互结构、共享状态机、共享契约与模型指针、跨 story 技术决策。
- 实现设计不进 `docs/spec`：核心链路叙述、复杂链路图/状态表、分层落位、组件/接口契约、Props、文件落位、API/数据模型细节、性能热点评估，落交付工作空间的 `DESIGN.md`（过程产物，实现后以代码/DDL/OpenAPI 为准）。分工见「story 契约 vs 交付设计」节。
- 单源：共享内容只在 feature 基线写一次，story 契约引用基线节锚点，只写增量与偏离。约束取值不在这里（必填 / 长度 / 唯一 / 默认值属业务定值，真相源在 story 的字段约束表，见「story vs 契约 vs 交付设计」节）。
- 视角：长期契约视角，映射 `docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` 与同目录 `_baseline.md`。
- 核心边界：见「story vs 契约 vs 交付设计」节。

### `architecture/` -- 架构与高阶设计（HLD）

- 放什么 / 视角：系统整体长什么样，总体架构、技术栈、子系统 / 域设计、权限 / IDOR 等跨切面架构规范。技术蓝图，跨多个 epic / feature，不映射单个 story。

> 判定口诀：
>
> - 未确认要做 / 方案飘忽 → `backlog/`
> - 已确认要做（含准备实现）→ `requirements/`（标 `planned` 起，+ `spec/` 写 story 契约）
> - 系统架构 → `architecture/`
>
> 一句话总览：`backlog/` 方案未定 / 待讨论 · `requirements/` 做什么（`planned` / `in_progress` / `implemented`）· `spec/` 长期契约（范围 / 决策 / 锚点）· `architecture/` 系统怎么构建。

## 二、story vs 契约 vs 交付设计：最重要的边界

`requirements/` 的 story 与 `spec/` 的详细设计分工，是新体系的核心：

### story（`requirements/`）：讲「做什么」

- 用户故事（作为谁、我希望、以便）
- 验收标准（业务行为：给定情境、用户操作，预期业务结果）
- 业务规则（如「空间必须保留至少一名管理员」「项目只能从空间内创建」）
- 字段约束表（业务定值：必填与否 / 长度上限 / 唯一性 / 格式 / 取值范围 / 默认值 / 枚举取值），以 `R<n>` 编号，逐行可被前后端契约、DB 字段字典、测试对账矩阵追溯
- 规则原子性：一条 R 一个可独立失败的谓词（一个失败原因）。构造一个输入能让子句 A 失败而 B 成立就必须拆。限定语（大小写不敏感、是否忽略首尾空格）属于谓词语义，随谓词一起写。同一谓词的多组边界值（min-1/min/max/max+1）是用例集，不是多条规则
- AC 粒度：一条 AC 一个可独立判定的结果、一个 Given 分支。多个独立结果 / 多个场景混装要拆条（同一业务结果的多个自然 UI 效果算一条）
- 规则与 AC 分工：R 与 AC 互补不复述。AC 验用户可观察行为，R 写 AC 表达不了的产品级约束（含字段约束取值），同一约束只在一处定义
- 非功能要求（性能 / 容量 / 并发）：有可量化指标时写进 AC（如「列表页 P95 ≤ 300ms @100 并发」），成为开发编码评估与性能专项验证的依据。没有指标不臆造，交技术侧评估后回填，不把「要快」当性能目标

### story 契约（`spec/`）：讲「长期怎么约束」

- story 契约（每 story 一份）：范围边界、结果锚点、技术决策 D 表、技术债与临时实现索引、验收锚点索引。只装长期事实，不写实现叙事。
- feature 共享基线（按需）：跨 story 稳定的呈现/交互结构（页面布局 / 字段顺序与分组 / 空态 / 文案）、共享状态机、共享契约与模型指针、跨 story 技术决策。
- 字段约束的取值不重抄，统一引用 story 的 `R<n>`。

### 交付设计（`DESIGN.md`）：讲「这次怎么实现」

- 落调用方指定的工作空间 `DESIGN.md`，过程产物，不进 `docs/spec`。
- 装实现叙事：核心链路（先什么后什么 / 失败怎样 / 并发怎么兜）、复杂链路时序图/状态表、分层落位、组件/接口契约、Props、文件落位、API/数据模型设计期细节、性能目标与热点评估。
- 实现后以代码 / DDL / OpenAPI 为准；交付期之外不把它当长期基准。

> 一句话：story 定值与行为，story 契约定长期约束，交付设计定本次实现。字段约束的取值（必填 / 长度 / 唯一 / 默认值）是业务决策，真相源是 story 的字段约束表；story 契约与交付设计只引用 R 编号，不复制取值。
>
> 单源：同 feature 多 story 共用的呈现/交互/契约只在 feature 基线写一次；story 契约引用基线节锚点、只写增量与偏离。偏离写成 story 级技术决策（结论 + 理由 + 回退）并标「基线待同步」，退役仪式统一校准。

> 反例（错）：story 里堆「创建用户表单含 userCode、username、email…」这种字段清单当 AC，字段清单是信息架构，归交付设计或共享基线。
> 正例（对）：story 的字段约束表只收业务定值（userCode 必填、全局唯一、≤20 位，对应 R2~R4），交付设计的字段卡片写「用户编码：第一行，失焦即校验」，引用 R2~R4。

## 三、requirements/ 是产品设计文档，不是技术实现文档

`requirements/` 下的文档（`_index.md` / `story-*.md`）是产品设计规格，从产品 / 用户视角写，不考虑代码实现。这是 requirements 文档的灵魂，违反即错。

该写的（产品视角）：

- 用户故事（作为谁、我希望、以便）
- 验收标准（业务行为：给定业务情境，用户操作，预期业务结果）
- 业务规则（如「空间必须始终保留至少一名空间管理员」）
- 字段约束取值（必填与否 / 长度 / 唯一 / 格式 / 默认值，业务定值，进字段约束表）
- 筛选项、交互流程、异常的业务反馈

禁写的（代码实现）：

- 权限码（`organization:workspace:edit`、`workspace:user:add`）：产品文档写「需要空间管理员权限」，不写权限码
- API 路径（`/workspace/{wid}/status`、`POST /batchDelete`）：写「批量启停空间」，不写接口
- 类名 / 方法名（`GlobalRole`、`ensureWorkspaceRole`、`validateOwnership`、`SecurityScope`）：这些是代码，不是需求
- 技术机制（scope 隔离、乐观锁、联删 `UserRole`、播种内置角色、Flyway 迁移）：实现方案归 `architecture/`，不归产品需求
- DB 字段 / 表结构（`adminUserId`、`scopeId`、`deleted`）：归数据设计
- 实现口径（数据更新策略「只更新非空字段」、存储 / 序列化口径「统一为多值」、操作顺序「先删明细再删主单」、并发策略、单号生成机制）：归 `spec/` / `architecture/`，产品侧只写用户可观察结果（如「未修改的字段保持原值」）
- 字段清单当 AC（把「表单含哪些字段」写成验收条款）：字段清单是信息架构，归交付设计或共享基线。字段的约束取值（必填 / 长度 / 唯一 / 默认值）是业务约束，留在 story 的字段约束表（见「story vs 契约 vs 交付设计」节）
- 字段呈现细节（顺序 / 分组 / 空态 / 文案措辞 / 控件选型 / trim 与校验时机）：归 `spec/`，不归 story

> 区分准则：一句话问自己「这是产品经理 / 用户关心的，还是程序员关心的？」前者留，后者去。业务规则（如「留一个管理员」）是产品级，要留；实现该规则的手段（如「ensureWorkspaceRole 校验」）是技术级，要去。

> 怎么保证产品视角：requirements 文档一律用 [/product-design:pm-prd](../../pm-prd/SKILL.md) + [/product-design:pm-story-split](../../pm-story-split/SKILL.md) 等 pm 技能产出，不手写、不从代码反向梳理。「基于代码反向梳理」产出的 as-built 文档不属于 requirements（那是代码注释 / 技术文档的范畴）。

## 四、requirements/ 三层结构与命名（feature 文件夹不带序号）

```text
requirements/
  epic-<english-kebab>/            ← 第 1 层：epic 文件夹（一个业务大块一个）
    _index.md                      ← epic 索引：epic 概述 + 各 feature 描述 + 实现顺序 + 状态
    feature-<english-kebab>/       ← 第 2 层：feature 文件夹（不带序号！）
      story-<简短标识>.md          ← 第 3 层：story 文件，平铺在 feature 文件夹内
      story-<简短标识>.md
```

命名卡片：

- epic 文件夹：`epic-<english-kebab>`，小写英文 + 连字符，`epic-` 前缀。一个业务大块一个。
- epic 索引：`_index.md`，固定文件名，epic 内唯一一个。
- feature 文件夹：`feature-<english-kebab>`，不带序号（旧 `f0x-` 是待迁移的旧结构）。一个 feature 一个文件夹。
- story 文件：`story-<简短标识>.md`，`story-` 前缀 + 简短标识（英文 kebab 或中文短语均可，同文件夹内不重复）。story 的稳定 ID 写在文头 `metadata.id`（`<域>-<NNN>`，全小写，如 `order-003`），文头统一 schema 见「需求文档文头 schema」节。文件名不承载 ID，禁 `story-<域>-<NNN>` 这类编号名（如 `story-todo-001`、`story-order-003`：编号只用于多 story 之间区分，不承载内容语义，文件名是检索入口，三个月后没人知道 001 是什么）。标识符定义与编号规则见「需求与决策标识符」节。
- feature 层单源（模型二选一）：
  - 两层模型（默认）：不建 `_feature.md`；feature 描述与 feature 级业务规则只在所属 epic 的 `_index.md` 对应小节写一次，story 引用该小节，不重抄。
  - 三层模型（项目显式采用时）：`_feature.md` 是 feature 级真相源；`_index.md` 只放 feature ID / 名称 / 状态 / 指针，不重抄规则正文；story 引用 `_feature.md`，不重抄。
  - 一个项目只选一种；`/project:new` 按项目现状检测并沿用，`/ainmm:harness-update` 不做强制迁移，只按所选模型查重并收敛重复。

实现顺序写在 epic `_index.md` 的「实现顺序」小节：ordered 列表一项一行、一项只挂一个链接（feature 级；feature 内 story 有先后时直接列 story 级），先后关系用列表序号表达，禁列表项内 → 串联多个链接；批次/补充说明放列表后的独立行。不编码进文件夹名。

## 五、spec/ 目录、命名与内容

### 目录与命名

- 目录与命名（镜像 requirements，禁平铺）：

  ```text
  docs/spec/
    epic-<kebab>/              # 与 docs/requirements/epic-<kebab>/ 逐字一致
      feature-<kebab>/         # 与 docs/requirements/epic-<kebab>/feature-<kebab>/ 逐字一致
        _baseline.md           # feature 共享基线（按需）
        story-<简短标识>.md    # story 契约（每 story 必产）
  ```

  - story：`story-<简短标识>.md`，与需规 story 同名（不跟 `<域>-<NNN>` ID）。
  - 基线：固定 `_baseline.md`，不用 `feature-<名称>.md`。目录已表达 feature，文件名只表达职责，避免与需规文件混淆。
  - 禁止在 `docs/spec/` 根下放 `story-*.md` / `feature-*.md`；`docs/spec/README.md` 可作可选索引，不替代目录层级。

### 何时建与内容

- 何时建：
  - story 契约每 story 必产。story 进入技术设计时随 spec 落盘，是合规门的长期基准。
  - feature 共享基线按需。仅当同 feature 有 ≥2 个 story 共享非平凡呈现/交互/契约设计时建；共享内容一两行能说完则不建，直接留在 story 契约或全局架构篇，不塞空壳。
  - 交付设计 `DESIGN.md`：代码交付必产，落调用方指定的工作空间；交付期内是实现与合规核对的实现基准，交付后以代码/DDL/OpenAPI 为准。
- 内容：
  - story 契约：范围边界（做什么 / 明确不做什么）、结果锚点（产物与消费方 / 证据类型 / 关联 AC/R / 可破坏点）、技术决策 D 表、技术债与临时实现索引、验收锚点索引、对 feature 基线的引用与偏离。禁写实现叙事（核心链路叙述、组件/接口契约、Props、文件落位、时序图/状态表、API/数据模型细节、性能热点评估）。
  - feature 共享基线：跨 story 稳定的呈现/交互结构、共享状态机、共享契约与模型指针、跨 story 技术决策；不装 story 级落位与单 story 决策。
  - 交付设计：核心链路叙述、复杂链路图/状态表、分层落位、组件/接口契约、Props、文件落位、API/数据模型设计期细节、性能目标与热点评估；可引用知识库，不重抄长期契约。
  - 字段呈现卡片引用 story 的 `R<n>`，不重抄必填/长度等取值；跨 story 稳定的呈现规格进基线，单次实现细节进交付设计，探索稿 / 单次设计稿留调用方指定的工作空间。
  ### 技术决策

- 技术决策带编号（代码追溯锚）：
    - 粒度：一次「有备选、被拍板」的技术选择，不是每条实现规则。同一决策下的多条行为 / 参数归一条，一个 feature 通常 5–15 条（如「保存按行标识三态 upsert」「写语义 null 跳过 / 空串照写」各一条）。只有「代码不查 spec 就会做错」的才编号，常规实现细节不编号。
    - 编号规则：story 级决策用 `<STORY-ID>-D<n>`（定义在本 story 契约），一开始就是跨 story 共享的决策用 `<DOMAIN>-D<n>`（定义在 feature 基线，全域连续编号，禁各 feature 从 1 重编）。
    - 上收基线：story 级决策上收时保持原 ID、只换定义位置、不改域前缀。必须换前缀时同批原子重映射（旧号标废弃不复用）。
    - 引用方式：代码 / 测试引用决策用 D 编号、引用产品行为用 AC/R，禁引章节号（`§2.3`）。跨域 / 架构级取舍仍走 ADR。决策行固定为 `| 编号 | 结论 | 理由与被否备选 | 关联 |`，供脚本提取，ID 不再抄进 frontmatter。

### 单源与协同

- 自包含与单源：交付期的「story 契约 + 交付设计」合起来自包含（实现细节查 DESIGN，长期约束查契约，读者不必追 3 个以上链接）；story 契约本身不重复实现叙事。共享呈现/契约允许一跳引用 feature 基线，基线必须给节锚点。共享内容只在基线写一次，story 契约或交付设计重抄 = 双源违规。
- 机械样板不进基线：覆盖矩阵说明、基线文头格式、机械契约说明（如「以 Controller 为准」）等跨 feature 通用样板放 `docs/spec/README.md`，各基线只留一行指针。同一段样板在 ≥3 个基线出现 = 双源违规，`nexusops-insight harness` 的 `spec-duplicate`（`baseline-boilerplate`）会报。
- 与 story 协同（单向 spec → story）：对应需规由文头 `sources` 承载（机器校验，见「需求文档文头 schema」节），基线由同目录固定名 `_baseline.md` 表达——正文不写「需规真相源 / 对应需规」指针句，与文头双写必漂移。story 不反向挂 spec 链接（需求文档不感知其详细设计归属）。需求变改 `requirements/`、长期呈现/共享约束变改 spec 契约或基线、单次实现变改交付设计，互不影响。

## 六、architecture/ 定位

- 放什么：系统架构与高阶设计（HLD），架构 / 模块 / 接口 / 技术栈 / 数据流 / 非功能。
- 命名（平铺）：按子系统 / 域命名（如 `系统架构设计.md`、`权限架构设计.md`），跨 epic / feature，不映射单个 feature / story。
- 何时建：子系统 / 大域进入技术设计时建（架构决策、模块划分、接口定约）。
- 与 requirements / spec 协同：requirements 定需求 → architecture 定系统架构 → spec 定长期契约（范围 / 决策 / 锚点），交付设计定本次实现。需求变改 requirements、架构变改 architecture、长期呈现/共享约束变改 spec 契约或基线、单次实现变改交付设计，互不污染。

## 七、生命周期与状态流转

```text
backlog（需求池 · 未确认要做：方案未定 / 待讨论 / 可能不做）
   │  确认要做（迁入 requirements，标 `planned`）
   ▼
requirements（需求规格 · 做什么）+ spec（story 契约 · 长期约束）
   │  status: planned → 代码动手开发 → in_progress
   │                    交付设计（DESIGN.md）随交付落盘，交付期自包含
   │                    代码落地 + 测试通过（pytest / 单测绿）
   │                    implemented
   ▼
requirements 的 epic _index.md · status: implemented
```

状态卡片（requirements 的 epic `_index.md` 顶部必标其一）：

- `planned`：已确认要做、准备实现，但还没动手开发。需求规格（epic-feature-story）已写、已评审定稿，等排期 / 等开工。一旦动手写代码即升 `in_progress`。
- `in_progress`：已动手开发，代码部分落地但未全部完成（含缺测试、缺前端、缺 scope 端点等 story 级缺口）。
- `implemented`：对应功能已在代码中实现，且有测试覆盖（pytest 或 JUnit 单测）且通过。缺测试不算 `implemented`，只能停在 `in_progress`。
- backlog 文档：自由标注（讨论中 / 方案可变 / 可能不做），不强求状态字段。

> story 契约的 `status: implemented` 只表示长期契约与实现一致；实现叙事不在契约里，交付设计交付后以代码/DDL/OpenAPI 为准，不设长期状态。

> 不再用 `target-model` / `tobe` / `draft` / `in-review` / `confirmed` 等状态词。`target-model`（`tobe`）一律按代码实际改标 `planned` / `in_progress` / `implemented` 之一（见「现状迁移」节）。

> story 是叶子，在文头写 `metadata.status`（`planned` / `in_progress` / `blocked` / `implemented` 其一）；epic 的 `status` 是各 story 汇总值：全部 `implemented` → `implemented`，全部 `planned`（或无 story）→ `planned`，其余 → `in_progress`（`blocked` 计入 `in_progress`）。待确认事项统一在 epic `_index.md` 维护，story 不重复登记。

## 八、文档风格：卡片优先，少用表格

需求 / 详细设计文档（`_index.md` / `story-*.md` / `spec/*.md` / backlog 下的 PRD）尽量不用表格，用「卡片」展示信息。

卡片范式：一个条目一个带标题的小块，标题加粗或用 `###`，内容用列表：

```markdown
### 目标用户：平台管理员

- 特征：维护平台账号的运维人员
- 核心诉求：集中管理账号生命周期
- 场景：日常账号增删改查、批量启停
```

字段卡片（`spec/` 必用，约束取值引用 story 的 R 行，不重抄）：

```markdown
**用户编码**

- 约束：见 order-003-r2~r4（必填 / 全局唯一 / ≤20 位）
- 类型：单行文本
- 默认值：系统生成（业务默认值见 order-003-r5）
- 呈现：列表第一行；失焦即校验，错误挂字段下方
```

什么时候可以用表格：真正需要二维对照的场景，权限矩阵（角色 × 功能 × 数据范围）、story 的字段约束表（字段 × 约束值 + 越界 AC）。后者是规约要求的固定形态（逐行要能对账、能被代码与测试追溯），不按「表格滥用」处理；`spec/` 的字段呈现仍用卡片。能卡片化就卡片化，不要把「列表 of 属性」硬塞进表格。

正文结构：

- 卡片与列表项单块 ≤300 字，长内容先拆小节、再拆子列表
- 标题短句化（≤50 字、不跳级），列举 ≥2 项用列表，禁嵌套全角括号
- 要求文档能被人和 AI 扫读，文字墙里读不出约束
- 落盘后跑 `ainmm:ainmm-knowledge 的知识库检查（nexusops-knowledge docs check）`（ERROR 零命中）

## 九、产出工作流（pm- 系列 skill）

产出工作流与分工明细唯一持有处见 `product-design:product-design-method` skill 的「产出工作流」节，模板在各 skill 内。

## 十、现状迁移（接触时拉齐）

> 目录级迁移映射：旧 `software-requirements-specification/` → `requirements/`、`high-level-design/`+`low-level-design/` → `architecture/`+`spec/`。下列为接触单个文档时的渐进拉齐。
>
> 迁移范围：只补 `planned` / `in_progress` 的 epic，`implemented` 的 epic 默认不动（除非该 feature 本次要改），不为补格式去翻老需求。

迁移卡片：

- `f0x-<name>/` → `feature-<name>/`：接触到带序号的 feature 文件夹时去掉前缀，原实现顺序整理进 epic `_index.md` 的「实现顺序」小节，同步改相对链接。
- 旧状态字段：`_index.md` 顶部 `draft` / `in-review` / `confirmed` / `target-model` / `tobe` 一律按代码实际改标 `planned` / `in_progress` / `implemented` 之一（代码已全实现 + 测试绿 = `implemented`，已动手但未全完 = `in_progress`，已确认要做但未动手 = `planned`）。
- as-built 代码细节 → 剥离：接触到「基于代码反向梳理」的 requirements 文档（含权限码 / API / 类名 / scope / DB 字段等），把代码实现细节剥离，回归产品视角（业务规则保留、实现手段移 `architecture/`）。
- 字段呈现 → 移交付设计或基线：接触到 story 里塞了字段呈现细节（展示哪些字段 / 顺序 / 分组 / 空态 / 文案）的，跨 story 共用的呈现结构进同目录 `_baseline.md`，单次实现细节进当前交付 `DESIGN.md`；story 只留功能与约束取值。
- story 契约含实现叙事 → 拆到交付设计：接触到 story 契约里写核心链路叙述 / 分层落位 / Props / 文件落位 / 时序图 / API 细节的，把实现叙事移当前交付 `DESIGN.md`；story 契约只留范围边界 / 结果锚点 / D 表 / 技术债索引 / 验收锚点。已实现 epic 默认不动，除非该 feature 本次要改。
- spec 平铺 → 镜像目录：接触到 `docs/spec/` 根下平铺的 `story-*.md` / `feature-*.md` 时，按对应需规的 `epic-<kebab>/feature-<kebab>/` 迁入镜像目录（story 同名，feature spec 改 `_baseline.md`），文内相对链接同批修正。纯路径迁移不受「只补 `planned` / `in_progress`」限制，一次性全量迁、不改内容。
- 字段约束值 → 补 story 约束表：接触到 story 缺字段约束表、而约束只散落在交付设计字段卡片或代码注解里的，补一张字段约束表（编号续编 `R<n>`，已有 R 引用的编号保持不变）。取值必须产品侧确认，不从代码反向抄（as-built 会把现状错误固化成需求）；确认不了的行标 `[约束待确认]` 并列进 epic `_index.md` 待确认事项，不阻塞。补完后交付设计或基线字段卡片只留呈现并引用 R 编号，取值不再重抄（单源）。
- 表格 → 卡片：接触到的需求 / 详细设计文档，把可卡片化的表格转成卡片。

## 十一、红线

- `requirements/` 禁放未确认要做的需求（放 `backlog/`）。分界线见「四个目录」节的「与 requirements 的分界」：未确认 / 方案飘忽 / 可能不做的，留 `backlog/`。
- requirements 文档禁掺代码实现细节（权限码 / API 路径 / 类名 / scope / DB 字段 / 技术机制），产品视角。业务规则可留、实现手段不留；用 pm 技能产出，不从代码反向梳理。
- story 禁塞字段呈现细节（展示哪些字段 / 顺序 / 分组 / 空态 / 文案），归交付设计或共享基线。字段的约束取值（必填 / 长度 / 唯一 / 默认值）留 story 字段约束表。
- 含输入的 story 必产字段约束表。表单 / 筛选 / 数据写入 / 状态流转类 story 无字段约束表 = 需求不全（纯查询、纯展示可省）；每行须有约束值 + 业务理由 + 越界 AC 承接（或注明内部不变式、不可直接验收）。
- 字段约束取值单源在 story。交付设计 / 基线字段卡片、契约字段表、DB 字段字典只引用 `R<n>`，不重抄取值；同一约束多处写值即漂移源。
- 共享设计单源在 feature 基线。同 feature 多 story 共用的呈现/交互/契约只在 `spec/epic-<kebab>/feature-<kebab>/_baseline.md` 写一次，story 契约引用基线节锚点，重抄即双源违规。偏离基线未写 story 决策 / 未标「基线待同步」= 返工。
- story 契约每 story 必产。story 进入技术设计即落 `spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md`，是合规门的长期基准。「简单 story 不建 spec」不再是合法形态（字段约束仍在 story，契约写范围 / 决策 / 锚点，实现切片在交付设计）。
- story 契约禁写实现叙事（核心链路叙述 / 组件契约 / Props / 文件落位 / 时序图 / API 细节）；交付设计禁写长期语义与决策（D 定义在契约或基线）。
- spec 禁平铺。一律落镜像目录 `docs/spec/epic-<kebab>/feature-<kebab>/`，目录名与 requirements 逐字一致；`docs/spec/` 根下禁放 `story-*.md` / `feature-*.md`（查找靠路径映射，不靠搜索）。
- feature 文件夹禁带序号（`f01-` / `f0x-` 是旧结构，待迁移）。顺序写进 `_index.md`，不进目录名。
- `implemented` 状态禁虚标。必须代码落地 + 测试通过；缺测试只能标 `in_progress`，还没动手只能标 `planned`（仍未确认要做的应退回 backlog）。
- 需求 / 详细设计文档禁滥用表格。用卡片；仅权限矩阵、story 字段约束表等真正二维对照场景例外。
- story 只能由 `/product-design:pm-story-split` 产出，不手写，保证 INVEST + 纵向切片。
- AC 一条一个可判定结果。多个独立结果 / 多个 Given 分支混装要拆条；同一业务结果的多个自然 UI 效果算一条。
- 含输入或状态流转的 story 至少一条边界 AC。空值 / 超限 / 重复提交 / 状态非法转换至少覆盖其一。「至少一条异常 AC」的老下限不够（异常是出错，边界是业务定值的两侧）。
- 业务规则与 AC 互补不复述。同一约束只在一处定义；R 不含实现口径（更新策略 / 存储口径 / 操作顺序 / 并发策略 / 单号生成机制归 `spec/`）。
- 一条 R 一个可独立失败的谓词。多约束混写（「子串匹配、区分大小写、不拼音匹配」写成一条）必须按失败独立性拆；同一谓词的多组边界值不拆。字段约束表一行一个维度（同一字段的必填 / 长度 / 格式各占一行）。
- 「内部不变式」只收领域不变量。数据形状 / 接口字段 / 序列化口径不是内部不变式，归 `spec/` / 契约 / `architecture/`。
- story 状态写 `metadata.status`（四态其一），epic 状态是各 story 汇总值（见「生命周期与状态流转」节）。待确认事项只在 epic `_index.md` 维护，story 重复项改为引用。
- 依赖用可跳转 markdown 链接。story 间 / feature 间 / spec→story（正向）依赖一律链接，不用纯文本代码块；story 不反向挂 spec 链接。

## 十二、需求与决策标识符（AC / R / BR / INV / D / ADR）

需求文档、代码注释、审查报告里出现的缩写与编号，含义与引用规则如下。文档与代码互相引用时一律用可解析 ID，禁只写 `AC5` / `§4.1` 这种离开所在文档就找不到的局部编号。

| 标识 | 全称 | 含义 | 作用域 | 编号形态（示例） |
| --- | --- | --- | --- | --- |
| Epic | — | 一条完整业务能力 | 项目 | `epic-<name>`（目录） |
| Feature | — | epic 下的功能分组 | epic | `feature-<name>`（目录） |
| Story | 用户故事 | 可独立验收的一条需求 | feature | `<DOMAIN>-<NNN>`（域前缀 + 域内序号） |
| AC | Acceptance Criteria 验收标准 | story 内 Given-When-Then 验收条款 | story | `<STORY-ID>-AC<n>` |
| R | Rule 业务规则 | story 内产品级业务规则（含字段约束取值） | story | `<STORY-ID>-R<n>` |
| BR | Business Rule 业务规则 | 跨 story 的 epic 级规则 | epic | `<DOMAIN>-BR<n>` |
| INV | Invariant 不变量 | 任何操作都必须保持成立的约束 | 域 | `<DOMAIN>-INV<n>`（所有不变量带域前缀；跨域约束归权威域或 `PLAT-INV<n>`，禁裸 `INV-N`） |
| D | Decision 决策点 | 技术方案里拍板的设计选择 | story / 域 | `<STORY-ID>-D<n>`；域级 `<DOMAIN>-D<n>` |
| ADR | Architecture Decision Record 架构决策记录 | 跨域 / 架构级决策档案（记录背景与备选） | 项目 | `adr-YYYYMMDD-<slug>`（文件名与规范 ID 同串、全小写；`name` 就是 ID，不另写 `id`；禁短号 `adr-0007`） |
| PO | Product Owner 产品负责人 | 需求最终拍板人（角色，不是标识符） | — | — |

## 十二.1 标识符编号规则

规则：

- Story 号在域内分配：写在 story 文档 `metadata.id`（如 `id: order-003`，全小写），分配后不重排、不复用；域前缀取 epic 短名并在需求索引登记。`metadata.id` 是 ID 的真相源，文件改名不动 ID；AC/R 标签随 ID 小写（`order-003-ac1`）。
- Story 子项一律带 story 前缀：AC / R 用 `<STORY-ID>-<类型><序号>`；story 级技术决策 D 也用同一前缀（`<STORY-ID>-D<n>`，定义在 story 契约而非 story 正文）。`grep <STORY-ID>` 同时命中需求定义与全部代码引用，跨文档追溯就靠这个前缀。
- 层 ↔ ID 对应（格式不混用）：
  - 需求层只用 AC / R（story 子项）与 BR / INV（epic / 域级）；技术契约层只用 D（story 级 `<STORY-ID>-D<n>` / 域级 `<DOMAIN>-D<n>`）；架构裁定用 ADR。
  - D 不出现在 requirements 文档，需求 ID 也不拿来当契约的技术锚点（story 契约引用产品行为时写 AC/R）。
  - story ID 是 `<DOMAIN>-<NNN>`（纯数字段），与 `<DOMAIN>-D<n>` 不会撞形；域前缀不得取保留词 `AC` / `R` / `BR` / `INV` / `D` / `ADR` / `PLAT`。
  - 禁裸 `D-<n>` 短号（必须带 story 或域前缀，否则 grep 无法定位、且与本地过程文件的 `D-005` 混淆）。
- D 决策 ID 归属 story 契约与基线：
  - story 级 `<STORY-ID>-D<n>` 定义在 `spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md`；一开始就跨 story 共享的决策用 `<DOMAIN>-D<n>` 定义在同目录 `_baseline.md`。
  - 全域连续编号：新增前 `grep -rn "<DOMAIN>-D[0-9]*" docs` 取最大值 +1，禁各 feature 从 1 重编，同域出现多个 `PDE-D1` 即撞号。
  - 同一决策只在定义处出现一次，story 契约引用基线写「D 编号 + 节锚点」。上收 / 下沉只换定义位置、ID 不变（story 级上收仍保留 `<STORY-ID>-D<n>`，不改域前缀）；换前缀须同批全量重映射，旧号不复用。
  - D 是一条有备选的拍板，不是逐条实现规则，常规细节不编号。

## 十二.2 引用与治理规则

- 字段约束用同一 R 空间：story 字段约束表的「编号」列就是 `R<n>`，与不变量共用连续序号，不新增 `C` 之类前缀（多一套前缀就多一次「该用哪个」的判断）。契约字段表、DB 字段字典、测试对账矩阵的业务依据列直接写 `R<n>`。
- AC 测试层级与追溯：story 正文每条 AC 标注适用测试层级（`层级：API/UI/E2E/UNIT`，可多选、斜杠分隔）；测试侧用例名 / Allure 标题 / Gherkin 场景注释写全 AC ID。
  - UI/E2E 型 AC 必须由对应层自动化测试引用，API 用例引用不能替代。机器核对：`autotest:test-design 的 AC 覆盖核对（nexusops-autotest ac）`（零配置可用；层级标注缺失默认报错，`--no-require-layer` 可放宽）。
  - 视觉/交互呈现类 AC 在条款里写明可观察验收点（元素可见/禁用、文案、aria、布局断点、浮层关闭路径）；像素级还原或主观动效验收显式标「人工验收」，不虚标自动化覆盖。
- 跨 story 的规则用域前缀：epic 级 BR 用 `<DOMAIN>-BR<n>`；域内不变量用 `<DOMAIN>-INV<n>`（禁裸 `INV-N`，不同域各自从 1 编号，裸号在多个域重复，grep 无法定位）；跨域约束归权威域或 `PLAT-INV<n>`。
- ADR 用日期制 ID：文件名 `adr-YYYYMMDD-<slug>.md`，规范 ID 就是 `name`（同串、全小写）；不另写 `id`；代码引用同一串；禁短号 `adr-0007`（短号没有对应文档，反向搜索必然落空）。
- 代码注释引用格式：一行即可，内容在前、ID 在尾，`// 已引用项只能停用：删除会让历史引用悬空（order-003-ac5）。` ID 写全（不写裸 `AC5`），不写 URL / 链接（没有可访问文档站点时链接是死链）；ID 不能代替说明，删掉 ID 后信息不能变少；限粒度（类 / 方法级非显然规则），不逐字段堆。
- ID 生命周期：文档改名 / 移动只改索引路径，ID 不变；story 拆分 / 合并时旧 ID 标 `superseded` 废弃、新 story 取新号，代码引用由校验脚本报出并重映射；已删 ID 永不复用。
- 存量迁移：已有文档里的 `AC1` / `R1` / `BR-1` / 域内决策短号 / 裸 `INV-N` / `ADR-0007` 短号，按「所属 story / 域 / 日期式 ADR + 原序号」渐进迁移；迁移前保持原样，不强制一次改完。缺字段约束表的存量 story 按「现状迁移」节的「字段约束值 → 补 story 约束表」条在接触时补，同样只补 `planned` / `in_progress`。

## 十二.3 ID 定义处与校验

### ID 定义处（反向搜索的锚）

文档里的定义处必须写出与代码引用完全相同的字符串：

| 类型 | 定义处 | 写法示例 |
| --- | --- | --- |
| Story | story 文档 `metadata` | `id: order-003` |
| AC / R | story 正文标签 | `**order-003-ac5** ...` |
| D | story 契约决策行（`<STORY-ID>-D<n>` / feature 基线 `<DOMAIN>-D<n>`） | `order-003-d2` / `order-d4` |
| 字段约束 | story「业务规则-字段约束」表编号列 | `order-003-r2` |
| BR | epic `_index.md` 规则小节 | `**order-br3** ...` |
| INV | `docs/domain/<域>.md` 不变量小节 | `**order-inv6** ...` |
| ADR | `docs/decisions/adr-...md` 文头 | `name: adr-YYYYMMDD-<slug>`（就是 ID） |

- `docs/domain/<域>.md` 跑 `nexusops-knowledge docs new domain --slug <域>` 建骨架（术语 / 不变式 / 规则 / 反例），INV 编号写进「不变式」节。
- 大小写、分隔符、域前缀必须与代码引用逐字一致；禁短号、裸序号、`§章节号`（如 `ADR-0007`、裸 `INV-06`、`AC5`、`§4.1`）。
- 验收：`grep -rn "<ID>" docs <code-root>` 必须同时命中定义处与引用处；只命中代码 = 文档没定义，只命中文档 = 代码没关联。

> 代码注释侧的完整纪律（内容在前、可解析、限粒度、禁过程语言、共享契约从严）见各栈编码 skill（如 `java:java-coding-style` 的 `java-code-style`「注释的追踪号」）；本节只管需求文档侧的标识符定义与编号。

## 十三、需求文档文头 schema（统一三键信封）

所有需求文档（epic `_index.md`、可选 feature `_feature.md`、`story-*.md`、`spec/epic-<kebab>/feature-<kebab>/*.md`）统一用 YAML frontmatter 承载文头元数据，固定三个一级键：`name` / `description` / `metadata`。正文不再重复 scalar 元数据（`status` / `version` / `epic` / `feature` 等）。

```yaml
---
name: <文件名去 .md>
description: <一句话简介>
metadata:
  type: <epic|feature|story|spec-baseline|spec-story>
  originSessionId: <nexusops-host session-id 输出>
  # 按类型补：
  # status / version / id / id_prefix / layer / sources / domain
---
```

| 类型 | 必需字段 | 说明 |
| --- | --- | --- |
| epic | `type: epic`、`status`、`originSessionId` | `status` 枚举：`planned / in_progress / implemented`；可选 `version`、`owner` |
| feature | `type: feature`、`id_prefix`、`originSessionId` | 禁 `status`；`id_prefix` 全小写（如 `order`） |
| story | `type: story`、`id`、`status`、`originSessionId` | `id` 全小写（如 `order-003`）；`status` 枚举：`planned / in_progress / blocked / implemented`；AC/R 标签随 ID 小写 |
| spec | `type: spec-baseline|spec-story`、`layer: feature|story`、`status`、`sources`、`originSessionId` | `status` 枚举：`draft / in_progress / implemented`；`sources` 用仓库根相对路径：`story` 层至少含对应 story 路径；`feature` 层含共享该基线的 ≥2 个 story 路径；域级 D 时 `domain` 必填（全小写，如 `pde`）；story 契约只装长期事实，实现设计落交付 `DESIGN.md`，不进 frontmatter |

- 会话 ID 取值：`originSessionId` 一律运行 `nexusops-host session-id` 取宿主注入的真实会话 ID，禁照抄存量文头；取不到时向用户要。
- 状态落点：story 文头必写 `metadata.status`（四态其一），feature 不写 `status`；epic `status` 是各 story 汇总值，汇总口径见「生命周期与状态流转」节。
- ID 全小写：story `id`、`id_prefix`、`domain`、决策 ID（如 `pde-005-d2`）一律小写；ADR 的规范 ID 就是 `name`（`adr-YYYYMMDD-<slug>`），不另写 `id`。
- 不写作者/日期/决策人：git 回答提交人、时间与拍板人；只保留 `metadata.owner`（运维责任）。
- spec 的 `sources` 是对应需规的唯一载体（机器校验）；正文不重复 `sources` 指针，也不重复 `status` / `trace` / `migration` 等 scalar 元数据。story 契约不写「呈现详设附录节」；跨 story 稳定的呈现规格进 feature 基线（组件/令牌级上收进项目 `DESIGN.md`），单次实现细节进交付 `DESIGN.md`，探索稿 / 单次设计稿留调用方指定的工作空间。
- 决策定义格式固定：表行 `| 编号 | 结论 | 理由与被否备选 | 关联 |`（story 契约与基线同形），供 `grep` / 脚本提取。不把决策 ID 再列进 frontmatter（正文表是唯一定义处，列进元数据即双源）。
- `migration` / `legacy_input` / `related` / `rules` 为可选字段，按需使用。
- 机器检查：`ainmm:ainmm-knowledge 的知识库检查（nexusops-knowledge docs check）` 的下列规则；规则未发版前由 product-reviewer 人工核对。
  - docs-story-status-field（epic 状态汇总）、docs-spec-metadata（spec 文头）、docs-spec-decision-id（spec 决策 ID）。
  - docs-spec-mirror-layout（spec 目录镜像）、docs-header-schema（三键信封）、docs-header-status（固定英文状态）。
  - docs-header-version（version）、docs-header-session（originSessionId）。

## 自检（写 / 迁文档时）

- [ ] 需求文档文头是三键信封（`name` / `description` / `metadata`），字段按「需求文档文头 schema」节；story 写了 `metadata.status`（四态其一），feature 没有 `status`？
- [ ] 这个需求已确认要做？未确认 / 方案飘忽 / 可能不做落 `backlog/`，已确认要做（含准备实现未动手）落 `requirements/` 标 `planned`
- [ ] requirements 文档是产品视角（无权限码 / API / 类名 / scope / DB 字段 / 技术机制），story 无字段呈现细节？
- [ ] 含输入的 story 有字段约束表（每行有约束值、业务理由、越界 AC 承接）且至少一条边界 AC？字段约束取值只在 story 一处定义？
- [ ] spec 落镜像目录 `docs/spec/epic-<kebab>/feature-<kebab>/`，story 契约每 story 必产且无实现叙事（核心链路 / Props / 文件落位 / 时序图 / API 细节不在契约）；基线只在 ≥2 story 共享非平凡设计时建（固定名 `_baseline.md`）且共享内容无重抄？
- [ ] 代码交付有交付设计 `DESIGN.md`（核心链路 / 分层落位 / 组件契约 / 文件落位 / 性能热点），且未把长期语义与 D 决策写进 DESIGN？
- [ ] 非平凡技术决策带 D 编号（story 级 `<STORY-ID>-D<n>` / 域级 `<DOMAIN>-D<n>`），代码 / 测试引用全 ID、无章节号引用？
- [ ] spec 文头有 `layer` / `sources`（feature 层含 ≥2 共享 story 路径）、域级 D 时有 `domain`？决策用固定四列表行，ID 未抄进 frontmatter？
