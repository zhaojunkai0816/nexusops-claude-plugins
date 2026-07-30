# product-design pm- 实操 skill 对齐 requirements-lifecycle

## 问题根因

product-design 插件四个 pm- 实操 skill 与自家规约 `requirements-lifecycle.md` 不对齐：

- **pm-prd**：产单份大 PRD（`# PRD：{功能名称}`，背景/功能详细设计/数据/排期），但 requirements-lifecycle §九规定 `/pm-prd` 写 **epic `_index.md`**（epic 概述 + 各 feature 描述 + 实现顺序 + 状态）。它产的是游离的老式 PRD，落盘只含糊说"按项目体系放置"——AI 落盘时乱建 `feature/_index.md` 塞进去，违反"feature 无独立索引"红线（§四第 101 行）。**这是用户看到"feature/_index.md(feature 级 PRD)"的根因**。
- **pm-story-split**：产 Story Map（US-001 编号 + Story Points + Sprint 规划 + 依赖图），但 §九规定拆 `story-*.md`（纵向切片 + INVEST + 只写功能 + Given-When-Then AC）。它产的是敏捷规划文档，带 Points/Sprint 规划——那是 backlog/敏捷管理的事，不是 requirements story 该有的。
- **pm-brainstorm**：✅ 已对齐（产创意清单入 backlog，§九如此规定）。
- **pm-prioritize**：✅ 基本对齐（RICE 排 backlog + Sprint 规划），落盘段含糊可顺手对齐。

真实业务项目（nexusops-devops-docs）的 story 文件形态：用户故事 + AC（GWT 编号）+ 业务规则 + 依赖（markdown 链接），可选轻量字段（优先级/Story Points/状态），**无 Sprint 规划/Story Map/US-编号**。这是 pm-story-split 重写目标。

epic `_index.md` 形态（已读 epic-security-management/_index.md）：版本/作者/日期/状态 + 背景与目标 + 目标用户 + 各 feature 描述 + 实现顺序。这是 pm-prd 重写目标。

## 改动清单

### A. 重写 pm-prd —— 产 epic `_index.md`

**目标**：输入 epic 级需求描述 → 产 `requirements/epic-<name>/_index.md`，建对应 feature 文件夹（各放 `.gitkeep`），不建 feature `_index.md`（红线）。

重写 SKILL.md：
- frontmatter description 改：从"生成结构化 PRD"改为"写 epic `_index.md`（epic 概述 + 各 feature 描述 + 实现顺序 + 状态），建立 epic-feature-story 三层中的 epic 层"。触发词保留"写PRD/需求文档"但加"建 epic/epic 索引/feature 规划"。
- 删除：B2C/B2B/内部工具/平台型四分支、单份大 PRD 模板（背景/功能详细设计/数据/排期/风险全套）、PRD 质量自检 10 项（这些是老式 PRD 的，epic `_index.md` 不需要功能级详细设计——那归 story 和 spec）。
- 新增：epic `_index.md` 模板（按 requirements-lifecycle §四 + 真实 epic 样本）：
  - 头部：epic 名 / 版本 / 作者 / 日期 / 状态（待实现/实现中/已实现，§七）
  - 背景与目标（为什么做这个 epic）
  - 目标用户（卡片，非表格，§八）
  - 各 feature 描述（每个 feature 一段：做什么 + 包含的 story 概要 + 状态）—— feature 描述只在 epic `_index.md` 写一次，不建 feature 索引
  - 实现顺序（ordered 列表，不编码进文件夹名，§四第 103 行）
  - 与其他 epic 的依赖（markdown 链接，红线：依赖用可跳转链接）
- 落盘：明写落 `requirements/epic-<english-kebab>/_index.md` + 建 `feature-<english-kebab>/` 子文件夹（各 `.gitkeep`），按 requirements-lifecycle §四命名（epic 文件夹 `epic-` 前缀、feature 文件夹 `feature-` 前缀无序号）。
- 保留优质部分：背景/目标/目标用户的写法（从老 PRD 模板迁来），产品类型分支可简化为"按 epic 性质调整 feature 划分粒度"一句话（不搞四套模板）。
- 自检清单改为 epic `_index.md` 的：feature 文件夹无序号？实现顺序写了？状态标了？feature 描述只在此写一次没建 feature 索引？依赖用链接？

### B. 重写 pm-story-split —— 产 story-*.md

**目标**：输入一个 feature 的描述（或 epic `_index.md` 里某 feature 段）→ 在 `feature-<name>/` 下拆 `story-<简短标识>.md`。

重写 SKILL.md：
- frontmatter description 改：从"拆 User Story + Story Map"改为"在 feature 文件夹下拆 story-*.md（纵向切片 + INVEST + 只写功能 + Given-When-Then AC），建立 epic-feature-story 三层中的 story 层"。触发词保留"用户故事/拆需求/AC"加"拆 story/写 story 文件"。
- 保留优质部分：INVEST 校验、5 种拆分模式（按工作流/业务规则变体/CRUD/角色视角/复杂度递进）、AC 的 Given-When-Then 格式与质量评估——这些是方法论核心，对。
- 删除：Story Point 估算参考表（Fibonacci）、Sprint 规划建议、Story Map 输出格式（US-001 编号 + Points + Sprint 分配）、Definition of Ready、依赖关系判断规则里的 Sprint 排期语境——这些是敏捷管理/排期的事，requirements story 不含（落 backlog 排期用 pm-prioritize）。
- 新增 story-*.md 模板（按真实 story 样本 + §二 §三）：
  - 头部：story 名 / Epic / Feature / 优先级（可选）/ 状态（可选，§七说状态收敛到 epic，story 可不标）
  - 用户故事（作为/我希望/以便，主语真实用户）
  - 验收标准 AC（Given-When-Then 编号，覆盖正常+异常）
  - 业务规则（产品级行为约束，不掺实现）
  - 依赖（markdown 链接到其他 story/feature/epic，红线：可跳转链接）
  - 非目标（按需，划边界）
- 红线对齐 §三 §十一：story 只写功能，字段/交互细节移 spec（不塞回 story）；story 不反向挂 spec 链接（§五单向）；产品视角禁掺权限码/API/类名/DB 字段。
- 落盘：明写落 `requirements/epic-<name>/feature-<name>/story-<简短标识>.md`。
- 自检：INVEST 通过？AC 是 GWT 业务行为非接口契约？story 只写功能没塞字段细节？依赖用链接？产品视角无技术污染？

### C. 顺手对齐 pm-brainstorm / pm-prioritize 落盘段

- **pm-brainstorm**：落盘段明写"创意清单落 `backlog/`（§九：脑暴不入 requirements/）"。
- **pm-prioritize**：落盘段明写"排序结果落 `backlog/`（§九：排 backlog 规划 Sprint）；排序后的高优先级需求进入 requirements/ 时走 pm-prd 建 epic `_index.md` + pm-story-split 拆 story"。

### D. product-design-method SKILL.md 串联四个 pm skill

§四"需求文档体系分流"后加一节"产出工作流（pm- 系列 skill）"，引用 §九的四个 skill 角色定位，让 method skill 把四个实操 skill 串起来（现在 method skill 没提 pm- 系列，割裂）。

### E. 与 feature-e2e-dev product-owner 的关系（不冲突，澄清）

pm-prd 产 epic `_index.md`（epic 层，人手工规划一个 epic 时用）；feature-e2e-dev 的 product-owner 产单个 story（story 层，引擎跑单个需求时用）。不同层级不冲突。pm-story-split 产 story 与 product-owner 产 story 是**同层同形态**——product-owner 是引擎自动跑、pm-story-split 是人手工拆，两者产出的 story-*.md 形态一致（都按 requirements-lifecycle）。无需改 product-owner agent，但可在其约束段补一句"产 story 形态同 pm-story-split skill"做交叉引用（可选）。

### F. 版本 bump + README

- product-design version 0.1.0 → 0.2.0（marketplace.json + plugin.json 两处同步，description 加"pm-prd 产 epic _index.md、pm-story-split 产 story-*.md，对齐 requirements-lifecycle 三层"）
- product-design README（若有）+ 根 README product-design 行同步

## 不做

- 不改 requirements-lifecycle.md（规约正确，是 pm- skill 没对齐它）
- 不改 product-design-method 的方法论主体（它对的，只补串联节）
- 不改 feature-e2e-dev product-owner（它产 story 形态已对齐，可选补交叉引用）
- 不删 pm-brainstorm/pm-prioritize（它们对齐）

## 红线遵守

- skill 自包含不读项目 rules（product-design 是通用方法论 skill，红线保留）
- story 只写功能不塞字段细节、feature 无独立索引、依赖用链接（§十一红线）
- 落盘路径明写不含糊

## 验证

改完读 pm-prd 确认产 epic `_index.md` 模板 + 落 `requirements/epic-<name>/_index.md`；读 pm-story-split 确认产 story-*.md 模板 + 落 `requirements/.../story-*.md` + 无 Sprint 规划/Points 估算。在 nexusops-devops-docs 实跑 `/pm-prd 做一个XX epic` 确认产 `_index.md` 不产 feature `_index.md`。
