---
name: product-design-method
description: 产品设计方法论：需求优先级决策、产品视角 spec 产出（用户故事+Given-When-Then AC+业务规则+非目标）、独立会话质检、需求文档体系分流。当用户要「需求拆解、产品设计、写 spec、用户故事、验收标准 AC、优先级排序、story 拆分、需求文档放哪、产品视角 vs 技术视角」，或提到产品设计方法论、需求生命周期、epic-feature-story 时使用。 不要用于：单个 PM 动作实操（脑暴查 product-design:pm-brainstorm、写 epic 查 product-design:pm-prd、拆 story 查 product-design:pm-story-split、排序查 product-design:pm-prioritize）、技术方案设计。
user-invocable: false
---

# product-design-method —— 产品设计方法论

本 skill 只给**方法论与流程**，规则细节（文档体系/判例）在同插件的 references，自包含、不读项目本地文件、不凭记忆。

## 一、决策入口（什么需求进哪条链）

按需求成熟度路由（与 §四 分流口诀、§六 工作流衔接），决策输出一律带理由（做/不做/先做/后做）：

- **还在脑暴、方案飘忽未确认** → `product-design:pm-brainstorm` 产创意清单入 `backlog/`，不提前结构化
- **已有需求池要排序取舍 / 规划 Sprint** → `product-design:pm-prioritize`（排序入 `backlog/`，不入 requirements story）
- **讨论清楚、可写成产品规格** → `requirements/`：`product-design:pm-prd` 建 epic `_index.md` → `product-design:pm-story-split` 拆 story；story 进入技术设计时补 `spec/`（边界见 §五）
- **跨多个 epic/feature 的系统架构与 HLD** → `architecture/`

单个 PM 动作实操直接调对应 pm-* skill；本 skill 管方法论、边界判据与独立质检。

## 二、产品视角 spec 产出（核心）

spec 是**产品设计规格**，从产品/用户视角写，禁掺代码实现：

### 必含结构
- **用户故事**：作为<真实用户角色>，我希望<做某事>，以便<业务目的>——主语必须是真实用户，禁"系统/平台/后端"
- **验收标准（AC）**：Given-When-Then 业务行为——主语是用户行为，禁接口动词（拉取/返回/调用），禁字段清单当 AC
- **业务规则**：分两节——「不变量 / 跨 AC 约束」写产品级行为约束（如"留一个管理员"）；「字段约束」表写业务定值（必填 / 长度 / 唯一 / 格式 / 默认值，编号共用 `R<n>`，一行一个约束维度）。不是实现手段（如"ensureWorkspaceRole 校验"）。**一条 R 一个可独立失败的谓词，多约束混写要拆**
- **非目标**：明确不做什么，划边界

### 产品视角红线
- ❌ 权限码 / API 路径 / 类名方法名 / 技术机制（scope/乐观锁/Redis/Flyway）
- ❌ DB 字段表结构 / 接口字段清单当 AC
- 判定口诀：**"这是产品经理/用户关心的，还是程序员关心的？"** 前者留，后者去。业务规则留，实现手段去。
- 边界拿不准（AC 写成接口契约、spec 掺实现细节）时必读 [`references/cases-e2e.md`](references/cases-e2e.md) 的正反判例；本节判据已够用时**不加载**。

## 三、独立会话质检

产品分析师写完 spec 后，业务分析师**独立会话**质检（不共享上下文）：
- **业务规则**：遗漏分支？矛盾规则？未覆盖边界？含输入的 story 有字段约束表吗（值 / 理由 / 越界 AC 三列齐）？
- **产品视角**：AC 是用户行为还是接口契约？
- **业务完整性**：依赖说清？非目标划了？字段约束取值单源在 story、`spec/` 只引用 `R<n>`？
- 输出违规清单（位置+证据+改法）+ 漏洞 + 判定（PASS/CONDITIONAL_PASS/FAIL）

## 四、需求文档体系分流（按 requirements-lifecycle）

- **backlog/**：未开发的需求（未确认 / `planned`）
- **requirements/**：已开发/已确认要做，强制 epic-feature-story 三层
- **spec/**：两层，目录镜像 requirements（`docs/spec/epic-<kebab>/feature-<kebab>/`，禁平铺）——story 交付设计（每 story 必产：范围边界 / 核心链路 / 分层落位 / 决策 / 债务 / 验收锚点）+ `_baseline.md` feature 共享基线（按需：跨 story 稳定的交互 / 字段呈现 / 状态机 / 文案）；约束取值在 story
- **architecture/**：系统架构与 HLD（跨多个 epic/feature）

口诀：还没动手 → backlog；确认要做/已开发 → requirements(+spec)；系统架构 → architecture。

## 五、story vs spec 边界

- **story 讲"做什么"**：用户故事、AC（业务行为 Given-When-Then）、业务规则（不变量 + 字段约束表）
- **spec 分两层**：story 交付设计（每 story 必产：范围边界 / 核心链路 / 分层落位 / 技术决策 / 债务 / 验收锚点）+ feature 共享基线（按需：跨 story 稳定的字段呈现与交互结构 / 状态机；字段约束引用 `R<n>`）
- 实现级细节进 story 交付设计，跨 story 共享部分进 feature 基线——**不塞回 story，也不在 story spec 重抄共享内容**
- **技术决策带编号**：一次「有备选」的拍板一条 D（不逐条实现规则编号，一个 feature 通常 5–15 条）；story 级 `<STORY-ID>-D<n>`、一开始就跨 story 共享的 `<DOMAIN>-D<n>`（全域连续）；story 级上收基线保持原号；代码/测试引编号不引章节号

## 六、产出工作流（pm- 系列 skill）

四件事各对应一个 skill，按需求成熟度顺序走（详见 references/requirements-lifecycle.md §九，模板在各 skill 内）。本节是 pm-* 家族编排与分工明细的唯一持有处，各 pm-* skill 只一句互指、不重复编排明细：

- `/product-design:pm-brainstorm` —— 产创意清单（上游脑暴，**入 backlog/，不入 requirements/**）。
- `/product-design:pm-prd` —— 写 **epic `_index.md`**（epic 概述 + 各 feature 描述 + 实现顺序 + 状态）。每个 feature 模块对应一个 `feature-<name>/` 子文件夹（不建 feature 索引）。
- `/product-design:pm-story-split` —— 对每个 feature，在 `feature-<name>/` 下拆 `story-*.md`（纵向切片 + INVEST）。**story 只写功能与约束值**，字段呈现 / 交互细节另入 `spec/`；字段约束取值留 story 字段约束表。
- `/product-design:pm-prioritize` —— 对 backlog 排优先级、规划 Sprint（排序结果入 backlog，不入 requirements story）。

> 需求**讨论清楚、可写成产品规格**时，进入 `requirements/` 走 `/product-design:pm-prd` + `/product-design:pm-story-split`；story 进入技术设计时补 `spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md`（每 story 必产），同 feature 多 story 共享非平凡呈现/交互/契约设计时另建同目录 `_baseline.md` 共享基线；还在 `backlog` 孵化的需求不必提前结构化。

## 规则来源（同插件 reference，非项目本地文件）

本 skill 给方法论。具体规范查同插件 reference：

- **文档体系分流**（通用）：[`references/requirements-lifecycle.md`](references/requirements-lifecycle.md)——文档放哪/命名/流转/视角（architecture/backlog/requirements/spec 四目录、epic-feature-story 三层、story vs spec 边界）。
- **产品视角判例**（通用）：[`references/cases-e2e.md`](references/cases-e2e.md)——正例+反例判例（产品视角 vs 技术设计边界、spec 正确写法与常见错误）。

不凭记忆，以 reference 原文为准。
