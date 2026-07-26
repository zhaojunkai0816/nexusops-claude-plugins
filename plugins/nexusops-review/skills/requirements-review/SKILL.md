---
name: requirements-review
description: Review requirements documents (epic _index.md / story-*.md / spec) against the project's own .claude/rules/requirements-lifecycle.md. Use when the user asks to review PRD, requirements docs, story files, or before finalizing a feature's requirements. Triggers on phrases like "审查需求文档", "PRD 审查", "review requirements", "审一下这个 story/epic", "看看需求文档合不合规".
argument-hint: "[文件或目录路径，缺省则审 docs/requirements 下 git diff 改动]"
allowed-tools: Read, Glob, Grep, Bash, Write
---

# requirements-review —— 需求文档规则审查

对需求文档（`_index.md`/`story-*.md`/`spec/*.md`）逐条核对项目本地 `.claude/rules/requirements-lifecycle.md`，输出分级报告。**规则真相源是项目内的规则文件，本 skill 不复制规则内容**——两边项目（nexusops devops / test-ledger）各自的 `.claude/rules/` 是真相源，一套 skill 装两边都生效，规则各自演进不漂移。

## 一、确定审查范围

1. 若用户给了路径（文件或目录），审查该范围。
2. 若未给路径，fallback 到 git diff 改动，只筛需求文档相关：
   ```bash
   git diff --name-only --diff-filter=ACMR HEAD 2>/dev/null | grep -E 'docs/(requirements|spec|backlog|architecture)/.*\.md$|requirements/.*\.md$|spec/.*\.md$' || true
   ```
   无改动则告知用户「无改动，请指定路径或先改文档」并结束。
3. 审需求文档：`_index.md`/`story-*.md`/`spec/*.md`/`backlog/*.md`/`architecture/*.md`。排除非文档（代码/配置）。

## 二、定位并读取项目规则文件

规则文件在项目根 `.claude/rules/`。**先确认存在再读**，缺失则跳过：

- `requirements-lifecycle.md` —— 文档体系规范（四个目录分流、story vs spec 边界、产品视角不掺代码、三层结构 feature 不带序号、卡片优先、生命周期状态、产出工作流）

用 Read 工具读。**不要**凭记忆审——以项目当前规则文件原文为准（规则会演进，两项目规则有差异，以被审项目本地规则为准）。

## 三、逐条核对（按规则文件顺序，每文件扫）

对审查范围内每个文档，按读到的规则逐条检查。核心核对点（规则文件里有更完整的，以此为准）：

### 目录分流（是否放对目录）

- **`backlog/`**：未开发的需求（讨论中/待实现）。已开发/确认要做的**绝不放** backlog。
- **`requirements/`**：已动手开发 或 已确认要做。强制 epic-feature-story 三层。**还未开发的不放**（放 backlog）。
- **`spec/`**：feature 级「怎么呈现」（交互/字段/状态机/文案/边界）。映射 feature/story。
- **`architecture/`**：系统架构与 HLD（跨多个 epic/feature，不映射单个 story）。

判定口诀：**还没动手开发 → backlog；确认要做/已开发 → requirements（+spec）；系统架构 → architecture。**

### requirements 产品视角（不掺代码实现）—— 最重要

requirements 文档（`_index.md`/`story-*.md`）是**产品设计规格**，从产品/用户视角写，**禁掺代码实现**：

- ❌ 权限码（`organization:workspace:edit`、`platform:*`、`@RequirePermission`）—— 应写「需要 XX 权限」
- ❌ API 路径（`/workspace/{wid}/status`、`POST /batchDelete`）—— 应写业务行为
- ❌ 类名/方法名（`GlobalRole`、`ensureWorkspaceRole`、`validateOwnership`、`SecurityScope`）
- ❌ 技术机制（scope 隔离、乐观锁、联删 UserRole、播种内置角色、Flyway 迁移）—— 实现方案归 architecture
- ❌ DB 字段/表结构（`adminUserId`、`scopeId`、`deleted`）—— 归数据设计
- ❌ 字段级呈现细节（展示哪些字段、字段限制）—— 归 spec，不归 story

判定：一句话问自己——**「这是产品经理/用户关心的，还是程序员关心的？」** 前者留，后者去。业务规则（如「留一个管理员」）是产品级要留；实现该规则的手段（如「ensureWorkspaceRole 校验」）是技术级要去。

### story vs spec 边界

- **story 讲「做什么」**：用户故事（作为谁、我希望、以便）、验收标准（业务行为 Given-When-Then）、业务规则。
- **spec 讲「怎么呈现」**：字段规格（必填/类型/校验/默认值）、交互结构、状态机、文案清单、边界细节。
- story 写不下的实现级细节进 `spec/`，**不塞回 story**。

### 三层结构与命名

- **epic 文件夹** `epic-<english-kebab>`（`epic-` 前缀）
- **epic 索引** `_index.md`（固定名，epic 内唯一）
- **feature 文件夹** `feature-<english-kebab>`，**不带序号**（旧 `f0x-`/`f01-` 是待迁移旧结构）
- **story 文件** `story-<简短标识>.md`（`story-` 前缀）
- **feature 无独立索引**：feature 描述只在 epic `_index.md` 写一次
- **实现顺序写 epic `_index.md`**（ordered 列表或「实现顺序」小节），不编码进文件夹名

### 生命周期状态

- **backlog 文档**：自由标注（讨论中/待实现）
- **requirements 的 epic `_index.md`** 顶部必标 `状态：实现中` / `已实现` 之一。**不再用**「待实现/草稿/评审中/已确认」（待实现归 backlog）。
- **「已实现」判定**：对应功能已代码落地 + 测试覆盖（pytest/JUnit）且通过。缺测试不算已实现，只能停「实现中」。
- 状态是 epic 级（写 `_index.md` 顶部），不要求每 story 单独标。

### 文档风格：卡片优先，少用表格

- 需求/详细设计文档（`_index.md`/`story-*.md`/`spec/*.md`/backlog PRD）**尽量不用表格**，用「卡片」（一个条目一个带标题小块，标题加粗或 `###`，内容用列表）。
- 什么时候**可以**用表格：真正需要二维对照的少量场景（如权限矩阵：角色×功能×数据范围）。能卡片化就卡片化，不要把「列表 of 属性」硬塞进表格。
- **字段卡片**（spec 必用）：字段名加粗 + 列表列必填/类型/默认值/校验。

### 依赖链接

- 依赖用可跳转 markdown 链接（story 间/feature 间/spec→story 正向），不用纯文本代码块。
- **story 不反向挂 spec 链接**（需求文档不感知其详细设计归属）；spec 文头可正向挂所设计 story 的链接。

### 产出方式

- story 只能由 `/pm-story-split` 产出（不手写，保证 INVEST + 纵向切片）。
- epic `_index.md` 由 `/pm-prd` 产出。
- **不从代码反向梳理**产 as-built 文档（那是代码注释/技术文档范畴，不属于 requirements）。

## 四、输出报告

### 对话输出（分级 markdown）

```
## 需求文档审查报告：<范围>

审查文件：<n> 个 | 规则文件：requirements-lifecycle.md（已读）

### ❌ 违反（必须修）
- **<file:line>** 违反 `requirements-lifecycle §三`：story 里掺了权限码 `organization:workspace:edit`
  → 删除权限码，改写「需要空间管理员权限」（产品视角）；权限码归 architecture/权限架构设计.md
- **<file:line>** 违反 `§四`：feature 文件夹带序号 `f01-lifecycle`
  → 改 `feature-lifecycle`（无序号）；实现顺序整理进 epic `_index.md` 的「实现顺序」小节
- ...

### ⚠️ 待确认（建议修）
- **<file:line>** `§八`：用了表格列字段属性
  → 改卡片化（字段名加粗 + 列表），除非真二维对照
- **<file:line>** `§七`：epic `_index.md` 顶部标「草稿」
  → 改「实现中」或「已实现」（待实现归 backlog）

### ✅ 通过
- 目录分流：未开发需求在 backlog ✓
- 产品视角：业务规则保留、无技术机制 ✓
- ...

### 汇总
❌ <a> 项违反 | ⚠️ <b> 项待确认 | ✅ 通过
```

### 落档报告

写到 **项目根** `.claude/review-reports/<时间戳>-requirements-<范围名>.md`（项目内，跟项目走；若 `.claude/review-reports/` 不存在则创建）。时间戳用 `date +%Y%m%d-%H%M%S` 取（一次审查一个文件）。

落档报告内容 = 对话输出的完整版 + 顶部元数据：

```
---
type: requirements-review
timestamp: <时间戳>
scope: <审查范围>
files: <文件列表>
rules: <读到的规则文件>
---

<对话输出的完整报告>
```

落档后在对话里给摘要 + 落档路径，让用户可追溯。

## 五、约束

- **只读**：审查只读文档与规则，不修改被审文档（修是用户的事）。
- **规则缺失处理**：若项目 `.claude/rules/requirements-lifecycle.md` 不存在，告知「未找到需求文档规则文件，本 skill 依赖项目本地规则」并结束——**不凭 skill 自带记忆审**，避免规则漂移。
- **不评产品决策本身**：只对照规则文件可验证的条目（目录分流/产品视角/结构/风格），不评「这个需求该不该做」「这个功能设计得好不好」。
- **历史遗留违规不擅自大改**：遇到既有文档里已有权限码/技术机制，**新增/追加内容保持干净**（不新引入），历史遗留违规单独报告给用户，不在当前审查里擅自建议大改（按 known-bad-patterns `requirements 文档禁掺权限码` 条目处理）。
