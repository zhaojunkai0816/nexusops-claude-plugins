---
name: pm-prd
description: >
  写 epic `_index.md`（epic 概述 + 各 feature 描述 + 实现顺序 + 状态），建立需求文档体系 epic-feature-story 三层中的 epic 层。
  落盘到 requirements/epic-<name>/_index.md，建对应 feature-<name>/ 子文件夹（不建 feature 索引文件）。
  当用户说"写PRD"、"需求文档"、"产品需求"、"建epic"、"epic索引"、"feature规划"、"写epic _index"、
  "产品需求文档"、"需求规格"、"写需求"、"出需求文档"时触发。
  不要用于：创意发散（查 product-design:pm-brainstorm）、story 拆分（查 product-design:pm-story-split）。
argument-hint: "输入 epic 级需求描述，如：做认证管理 epic，覆盖登录/当前用户/个人资料/偏好"
---

# pm-prd —— 写 epic `_index.md`

把一个 epic 级需求写成 `requirements/` 下的 epic `_index.md`——epic 概述 + 各 feature 描述 + 实现顺序 + 状态，并建对应 feature 文件夹。这是需求文档体系 epic-feature-story 三层中的 **epic 层**（不是单份大 PRD，也不是 story）。

> 文档体系规约（四目录 / 三层结构 / 命名 / 状态流转 / 卡片风格 / 红线）见同插件 `product-design:product-design-method` 的 references/requirements-lifecycle.md，本 skill 只给产出流程与模板，不重复规约。

## 定位（在三层体系中）

- **epic 层**（本 skill 产）：`requirements/epic-<name>/_index.md` —— epic 概述 + 各 feature 描述 + 实现顺序 + 状态。**feature 无独立索引**，feature 的描述只在 epic `_index.md` 写一次。
- **story 层**（`/product-design:pm-story-split` 产）：`requirements/epic-<name>/feature-<name>/story-*.md` —— 用户故事 + AC + 业务规则。
- **详设层**（story 进入技术设计时）：`docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` 每 story 必产（交付设计：范围边界 / 核心链路 / 分层落位 / 技术决策 / 技术债 / 验收锚点）；同目录 `_baseline.md` 仅当同 feature 有 ≥2 个 story 共享非平凡呈现/交互/契约设计时建（共享基线，story spec 引用不重抄）——spec 目录镜像 requirements，禁止平铺。

> 判据：本 skill 产 **epic 级**（一个业务大块的规划），不是 feature 级、不是 story 级。单份大 PRD 是老式写法，不用于三层体系——功能级详细设计归 story + spec，不塞回 epic。

## 工作方式

- 输入 epic 级需求描述 → 产 epic `_index.md` + 建 feature 文件夹
- feature 划分：把 epic 按业务边界拆成若干 feature（一个 feature = 一组相关 story 的容器）
- 产品视角：epic `_index.md` 是产品设计规格，禁掺代码实现（权限码/API/类名/技术机制/DB 字段）
- 卡片风格，少用表格（仅权限矩阵等真二维对照场景例外）

## 输入要求

| 字段 | 必填 | 说明 |
|------|------|------|
| epic 需求描述 | 是 | 这个 epic 做什么业务、解决什么问题、覆盖哪些功能域，至少一段话 |
| 目标用户 | 否 | 面向谁，未提供则根据需求推断 |
| 已知 feature 划分 | 否 | 用户若已有 feature 划分则按其；否则按业务边界自动拆 |
| 约束/依赖 | 否 | 与其他 epic 的依赖、技术/时间约束 |

> **信息完整度判断**：仅说"写个 epic PRD"未给需求 → 引导模式追问 epic 做什么；给了 epic 需求描述 → 快速模式直接生成。

## 执行流程

### 第一步：epic 需求解析

解析输入，明确：
- **epic 做什么业务**：一句话定位（如"认证管理 = 验明身份 + 登录后个人身份维护"）
- **业务背景**：为什么现在做、不做会怎样、做了能怎样
- **目标用户**：用"[角色]+[特征]+[场景]"卡片，不泛泛说"所有用户"
- **epic 边界**：归属本 epic 的功能 vs 不归属（划清，避免范围蔓延）

### 第二步：feature 划分

把 epic 按业务边界拆成若干 feature（通常 2-6 个）。**feature 划分原则**：
- 一个 feature = 一组高内聚的业务功能（如"认证管理" epic → `feature-authentication` / `feature-current-user` / `feature-personal-profile` / `feature-personal-preferences`）
- feature 名 english-kebab、`feature-` 前缀、**不带序号**（实现顺序写进 `_index.md`，不进文件夹名）
- feature 粒度：一个 feature 下通常 2-8 个 story
- **边界按业务对象划**：feature = 一个业务对象（或其一组高内聚操作）+ 一致的隔离维度 + 一个用户目标；共用接口 / 共用表 / 同一个页面是技术事实，不是合并 feature 的理由，归 spec。
- **体量均衡**：feature 内 story 体量应大致同量级；单 story 显著大于其余 story 之和 → 回看 feature 划分或回 `/product-design:pm-story-split` 拆分。

> 接触到带序号的旧 feature 文件夹（`f0x-<name>/`）→ 去前缀迁移为 `feature-<name>/`，原顺序整理进"实现顺序"小节。

### 第三步：生成 epic `_index.md`

按以下模板输出（卡片风格，占位符旁标填充逻辑）：

```markdown
---
title: Epic：{epic 中文名}
type: epic
version: V0.0.1
author: {用户未提供则写"[待填写]"}
date: {当前日期}
status: planned  # 按 requirements-lifecycle §七：planned / in_progress / implemented
---
# Epic：{epic 中文名}

## 1. 背景与目标

### 1.1 背景
<!-- 填充逻辑：为什么现在做？不做会怎样？做了能怎样？ -->
{问题现状 + 业务痛点 + 为什么现在是做的时机}

### 1.2 目标用户
<!-- 卡片格式：[角色]+[特征]+[场景]，不写"所有用户" -->

#### {目标用户1}

- 特征：{一句话}
- 核心诉求：{一句话}
- 使用场景：{一句话}

#### {目标用户2}
...

### 1.3 业务目标
<!-- 每个目标尽量可衡量，但产品视角不写技术指标 -->
{业务想达成什么}

## 2. epic 边界

**归属本 epic**：
- {功能1}
- {功能2}

**不归属本 epic**（划清，避免范围蔓延）：
- {功能X} → 归 {其他 epic}（[epic-xxx](../epic-xxx/_index.md)）
- {功能Y} → 归 {其他层}

## 3. 各 feature 描述
<!-- feature 的描述只在 epic _index.md 写一次，不建 feature 索引文件（红线） -->

### feature-{name1}：{中文名}

- 做什么：{一句话}
- 包含 story 概要：{列出预期拆出的 story，story 详写由 /product-design:pm-story-split 在 feature 文件夹下拆}
- 状态：planned

### feature-{name2}：{中文名}
...

## 4. 实现顺序
<!-- ordered 列表，不编码进文件夹名；顺序可调整不必重命名目录 -->

1. feature-{name1} —— {为什么先做}
2. feature-{name2} —— {依赖 name1}
3. ...

## 5. 依赖
<!-- 与其他 epic 的依赖用可跳转 markdown 链接（红线：依赖用链接不用纯文本） -->

- 依赖 [epic-xxx](../epic-xxx/_index.md) 的 {某 feature}
- 被依赖：{其他 epic 依赖本 epic 的什么}

## 6. 待确认（按需）
<!-- 跨 story 未决事项的单源：story 文档不重复登记，只引用本节 -->

- {未决问题}｜为什么需要决策：{一句}｜建议：{含推荐}｜回退：{一句}
```

> 待确认事项只在 epic `_index.md` 维护（单源），story 文末不重复登记；story 专属未决点才写在该 story。

> **文头 schema**：需求文档统一三键信封 `name` / `description` / `metadata`；epic 在 `metadata` 写 `type: epic`、`status`（`planned / in_progress / implemented`）、`originSessionId`，可选 `version` / `owner`。完整 schema 见 `product-design:product-design-method` 的 requirements-lifecycle 第十三节。

> epic 级业务规则（BR）按需在「epic 边界」后加 `## 业务规则（epic 级）` 节，条目编号 `<域>-BR<n>`（标识符规则见 requirements-lifecycle 第十二节）；没有跨 story 规则可省略整节。story 级 AC / R 由 `/product-design:pm-story-split` 产出并带 story ID 前缀。

### 第四步：epic `_index.md` 终态核对

落盘前对照「红线」逐条终态核对（folder 无序号 / 顺序在 `_index.md` / 三态状态 / feature 无独立索引 / 依赖用链接 / 产品视角 / 待确认单源），另核两项：文头 YAML schema（`title/type/version/author/date/status`，`title` == H1）、epic 级规则编号（有 BR 时编号 `<域>-BR<n>`，不带裸 `BR-1`，标识符规则见 requirements-lifecycle 第十二节）。不通过的项标注并提示修改建议。

## 落盘与文档体系

落盘到项目 `requirements/epic-<english-kebab>/_index.md`，并建对应 feature 子文件夹：

```
requirements/
  epic-<english-kebab>/
    _index.md                          ← 本 skill 产
    feature-<name1>/.gitkeep            ← 本 skill 建（空文件夹占位，story 由 /product-design:pm-story-split 后续拆）
    feature-<name2>/.gitkeep
```

- epic 文件夹 `epic-<english-kebab>`（`epic-` 前缀），feature 文件夹 `feature-<english-kebab>`（`feature-` 前缀、无序号）。
- **`.gitkeep` 只在 feature 文件夹为空时占位**：`/product-design:pm-story-split` 落首个 story 时删除同目录 `.gitkeep`（装了 ainmm 插件时其 hook 也会自动清理非空目录的 `.gitkeep`）。
- **不建 feature `_index.md`**（红线：feature 无独立索引，描述只在 epic `_index.md` 写一次）。
- 文档体系分流规则详见同插件 `product-design:product-design-method` 的 references/requirements-lifecycle.md。

## 红线

1. **epic `_index.md` 是产品视角**：禁掺权限码/API 路径/类名/技术机制/DB 字段/实现口径（"产品经理关心的还是程序员关心的"判据，业务规则留、实现手段去）。
2. **feature 无独立索引**：feature 描述只在 epic `_index.md` 写一次，禁建 `feature-<name>/_index.md`。
3. **feature 文件夹禁带序号**：`feature-<name>` 不是 `f0x-<name>`，顺序写进 `_index.md`。
4. **依赖用可跳转 markdown 链接**：不用纯文本代码块。
5. **状态用三态**：`planned` / `in_progress` / `implemented`，不用"目标模型/tobe/草稿/评审中/已确认"。
6. **不手写 story**：story 由 `/product-design:pm-story-split` 产，本 skill 只在 epic `_index.md` 列 story 概要。
7. **待确认事项单源**：跨 story 未决事项只在 epic `_index.md` 的「待确认」节维护，story 侧只引用不重复登记。

## 输入不足处理

- **仅说"写个 PRD"**：追问 epic 做什么业务、覆盖哪些功能域，给示例引导
- **需求太大（超过 6 个 feature）**：建议拆为多个 epic，先确定 epic 边界
- **feature 划分不清**：按业务边界给候选划分，标注"待用户确认"再落盘

## 相关技能

pm-* 家族的编排全貌（脑暴 → 排序 → epic → story 拆分的衔接与触发时机）由 `product-design:product-design-method` §六「产出工作流」唯一持有，本 skill 不重复。
