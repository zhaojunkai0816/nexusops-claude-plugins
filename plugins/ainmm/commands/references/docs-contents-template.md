# docs/ainmm-docs-contents.md 文档库结构索引模板

> init 生成"文档库结构索引"时参照。这个索引文件是 ainmm 与 feature-e2e-dev 的**协作交接点**：init 产它描述本项目文档库长啥样、各类产物往哪落，feature-e2e-dev workflow 读它决定需规/详设落盘路径。
> 占位符 `<...>` 标注"按项目实际填"，不臆造；扫到真实结构则替换占位符。

## 为什么有这个文件

feature-e2e-dev 引擎跑需求时会产出需规（story）、呈现详设（spec）、工程产物（plan/tasks/review/test）。前三者是**项目文档资产**，该进项目文档库（`docs/`），不散落工作空间（`.claude/specs/`）；工程产物是过程记录，落工作空间即可。

但每个项目的文档库结构不完全一样（目录名、命名前缀、是否分 epic-feature-story），引擎不能假设统一结构。所以由 ainmm init 扫项目 `docs/` 现状，把**本项目实际的文档库结构与落点约定**写进 `docs/ainmm-docs-contents.md`，引擎读它按项目实际落盘。

**这个文件只描述"本项目文档库长啥样/东西往哪落"，不复制文档体系规约**。详细规约（requirements/spec/architecture 各自放什么、什么视角、怎么命名、怎么互链）查 `product-design:product-design-method` skill 的 references/requirements-lifecycle.md——那是规约真相源，本文件只描述本项目实际结构 + 指向规约。

## docs/ainmm-docs-contents.md 骨架

```markdown
# 文档库结构索引

> 本文件描述本项目文档库结构与各类文档落点，供 feature-e2e-dev 引擎落盘需规/详设时读。
> 文档体系规约（requirements/spec/architecture 各自放什么、什么视角、命名、互链）查 `product-design:product-design-method` skill 的 references/requirements-lifecycle.md——本文件只描述本项目实际结构 + 落点约定，不重复规约。

## 目录结构

<扫项目 docs/ 现状填。列出实际存在的目录 + 一句话用途。>

- `requirements/` —— 需求规格（已确认要做，产品视角，epic-feature-story 三层）
- `spec/` —— 呈现详设（平铺，feature-*.md / story-*.md，文头反向链接 story）
- `architecture/` —— 架构与高阶设计
- `backlog/` —— 需求池（未确认要做）
- `<其他按项目实际，如 uiux/ data-model/ 等>`

## 落点约定（引擎落盘时按此）

### 需规（story）→ requirements/

- 路径形态：`requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md`
- 视角：产品（用户故事 + GIVEN-WHEN-THEN AC + 业务规则 + 非目标），禁掺代码实现
- 落点判定：按需求归属的 epic/feature 放对应文件夹；归属不清则建/归到最近 epic，引擎在 pending_questions 提示用户确认
- 项目实际 epic/feature 清单：<扫项目 docs/requirements/ 列实际 epic 与 feature，如 epic-organization-management / feature-org-member-and-admin 等；空项目则写"暂无，按规约新建 epic-feature-story 三层">

### 呈现详设（spec）→ spec/

- 路径形态：`spec/story-<简短标识>.md`（story 级，每需求一份；feature 级共享一份 `spec/feature-<name>.md` 用于多 story 共用页面/字段/状态）
- 视角：呈现（线框/字段规格/状态机/文案/边界），文头反向链接对应 story
- 红线：不含权限码/类名/CSS 实现细节（呈现层规格，非技术实现）
- 无呈现细节的需求不产（story 的 AC 够用则不建 spec）

### 架构 → architecture/

- 路径形态：`architecture/<子系统或域>/<主题>.md`（按子系统组织）
- 视角：技术蓝图，跨多个 epic/feature
- 引擎一般不产架构文档（归架构师人工/架构评审），只在 plan.md 里引用既有架构

### 工程产物 → .claude/specs/<specId>/（工作空间，不入文档库）

- `plan.md` / `tasks.md` / `check_reports/` / `test-coverage.md`
- 性质：开发过程产物，非项目文档资产，落工作空间不进 docs/

## 与规约的关系

本文件只描述本项目实际结构 + 落点。规约细节（story vs spec 边界、命名卡片、状态流转、卡片风格、红线）查 `product-design:product-design-method` 的 requirements-lifecycle reference。两者各司其职：本文件=本项目地图，规约=通用法则。
```

## init 生成时的判定

- **已有 `docs/` 且有 requirements/spec 等子目录**：扫实际结构填实——列实际 epic/feature 清单、实际目录名、实际命名前缀（如项目用 `story-` 还是 ` Story-`）。不臆造，按 `docs/` 真实长啥样写。
- **没有 `docs/`**：按规约骨架建空目录（`docs/requirements/`、`docs/spec/`、`docs/architecture/`、`docs/backlog/` 各一个 `.gitkeep`）+ 本文件写"标准结构约定"（让后续 feature-e2e-dev 照着落，落第一个需求时自然建起 epic-feature-story）。
- **已有 `docs/ainmm-docs-contents.md`**：不覆盖（同 init 一贯原则），`--force` 才重生成。
- **占位符原则**：扫到的填实，扫不到的留 `<按项目实际填>`，不臆造。

## update 时的对账

`/ainmm:update` 扫 `docs/ainmm-docs-contents.md` 与 `docs/` 实际结构对账：
- 新增了 epic/feature 目录但索引没更新 → 漂移，用扫到的实际结构更新索引（机械同步，可自动修）
- 索引列的目录在 `docs/` 不存在 → 漂移，标记修正
- 这是结构对账（机械一致性），非规约语义改动。
