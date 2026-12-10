---
name: pm-prd
description: >-
  写需求文档体系 epic 层的 epic `_index.md`（epic 概述 + feature 划分 + 实现顺序），落盘 requirements/epic-<name>/_index.md 并建 feature 子文件夹。当用户说"写PRD"、"需求文档"、"产品需求"、"建epic"、"epic索引"、"feature规划"、"写epic _index"、"产品需求文档"、"需求规格"、"写需求"时触发。
argument-hint: "epic 级需求描述，如：做认证管理 epic，覆盖登录/当前用户/个人资料/偏好"
---

# pm-prd：写 epic `_index.md`

把一个 epic 级需求写成 `requirements/epic-<english-kebab>/_index.md`，并建 feature 子文件夹。

## 产出定位

- 只产 epic 层：epic 概述 + feature 描述 + 实现顺序；不写 status，状态由 feature `status.yaml` 汇总。
- feature 无独立索引，描述只在 epic `_index.md` 写一次。
- story 层归 `/product-design:pm-story-split`。
- story 落点：`requirements/epic-<name>/feature-<name>/story-*.md`。
- 功能级详细设计归 story 契约 + 交付设计，不塞回 epic。

## 输入

- 必填：epic 需求描述，说明做什么业务、解决什么问题、覆盖哪些功能域，至少一段话。
- 可选：目标用户、已有 feature 划分、与其他 epic 的依赖或技术时间约束。
- 目标用户缺失时按需求推断，feature 划分缺失时按业务边界拆。
- 用户已有 feature 划分时按其划分，不强行重拆。

## 执行流程

### 第一步：解析 epic 需求

只收敛四件事：

- 一句话定位 epic 做什么，如「认证管理 = 验明身份 + 登录后个人身份维护」。
- 背景写现状痛点、不做的代价、做的时机，各一句。
- 目标用户用「角色 + 特征 + 场景」卡片，不写「所有用户」。
- epic 边界列出归属与不归属，不归属的指到对应 epic 或层。

### 第二步：划分 feature

把 epic 按业务边界拆成 2-6 个 feature。一个 feature 是一组高内聚业务功能的容器。

判据：

- feature 等于一个业务对象（或一组高内聚操作）+ 一致的隔离维度 + 一个用户目标。
- 命名 `feature-<english-kebab>`，不带序号，实现顺序写进 `_index.md`。
- 一个 feature 下 2-8 个 story，story 体量大致同量级。

反例与代价：

- 按页面划：跨页面业务流程被切碎，单 feature 的 story 无法端到端交付。
- 按共用表划：表是技术事实，按表划让业务对象分散、隔离维度混乱。订单与退款共用表，仍按两个业务对象拆 feature。
- 按接口划：同一业务的多个入口散在多个 feature，story 边界反复跨 feature。

粒度违反案例：

- feature 只有 1 个 story：多半是别的 feature 的一部分，并入或升级为 epic。
- feature 超过 8 个 story：可能该拆 feature，或它本来就是 epic。
- 单 story 显著大于其余 story 之和：回看 feature 划分，或回 `/product-design:pm-story-split` 拆 story。
- feature 超过 6 个：建议拆成多个 epic，先定 epic 边界。

> 碰到带序号的旧 feature 文件夹（`f0x-<name>/`）：去前缀迁移为 `feature-<name>/`，把原顺序整理进「实现顺序」。

### 第三步：生成 epic `_index.md`

先跑 CLI 生成骨架，再填内容（模板与文头由 CLI 维护，不手写）：

```bash
nexusops-knowledge docs new epic --slug <epic-kebab> --title "<epic 中文名>" --session <会话 ID>
```

骨架落 `docs/requirements/epic-<kebab>/_index.md`，填四块：背景与目标（现状痛点 / 目标用户 / 业务目标）、epic 边界（归属与不归属）、feature 描述（每个 feature 一句话 + story 概要）、实现顺序（一项一行、一项只挂一个链接）。epic 不写 `status`；状态由 feature `status.yaml` 汇总。

内容约定：

- 待确认事项只在 epic `_index.md` 维护，story 文末不重复登记。story 专属未决点才写在该 story。
- 文头由 `nexusops-knowledge docs new epic` 生成，不手写。
- epic 级业务规则按需在「epic 边界」后加「业务规则（epic 级）」节，编号 `<域>-BR<n>`。
- story 级 AC / R 由 `/product-design:pm-story-split` 产出并带 story ID 前缀。
- 没有跨 story 规则时省略业务规则整节。
- 实现顺序有序列表一项一行、一项只挂一个链接；feature 内 story 有先后时直接列 story 级项；批次/补充说明放列表后的独立行，禁列表项内 → 串联多个链接。

### 第四步：终态核对

落盘前只查正文推不出的项，不通过即改：

- epic 级规则编号为 `<域>-BR<n>`，不带裸 `BR-1`。
- story 概要只列一行，不写 AC / 字段约束（归 `/product-design:pm-story-split`）。
- 实现顺序每项只挂一个链接，无 → 串联；批次/补充说明在列表后的独立行。

## 落盘

落盘到项目 `requirements/epic-<english-kebab>/_index.md`，并建 feature 子文件夹：

```text
requirements/
  epic-<english-kebab>/
    _index.md                          ← 本 skill 产
    feature-<name1>/.gitkeep            ← 本 skill 建
    feature-<name2>/.gitkeep
```

- epic 文件夹 `epic-<english-kebab>`，带 `epic-` 前缀。
- feature 文件夹 `feature-<english-kebab>`，带 `feature-` 前缀、无序号。
- `.gitkeep` 只在 feature 文件夹为空时占位。
- `/product-design:pm-story-split` 落首个 story 时删除同目录 `.gitkeep`。
- 装了 harness 插件时其 hook 自动清理非空目录的 `.gitkeep`。

## 红线

体系规约类（产品视角、依赖用链接、状态台账单源、待确认单源）以 `references/writing-rules.md` 与 `references/requirements-lifecycle.md` 的红线为准。本节只列文件操作类：

1. feature 无独立索引。feature 描述只在 epic `_index.md` 写一次，禁建 `feature-<name>/_index.md`。
   - 理由：两处写 feature 描述，改一处忘另一处即双源漂移，story 引用也会指向过期副本。
2. feature 文件夹禁带序号。写作 `feature-<name>`，不写 `f0x-<name>`，顺序写进 `_index.md`。
   - 理由：序号让实现顺序与目录名耦合，调整顺序就要重命名目录并改所有相对链接。
3. 不手写 story。story 由 `/product-design:pm-story-split` 产，本 skill 只在 epic `_index.md` 列 story 概要。
   - 理由：手写绕过 INVEST 与 AC/R 粒度校验，story 层质量门失效。

## 输入不足处理

- 仅说「写个 PRD」：追问 epic 做什么业务、覆盖哪些功能域，给示例引导。
- feature 划分不清：按业务边界给候选划分，标「待用户确认」再落盘。
- 需求太大，feature 超过 6 个：建议拆为多个 epic，先定 epic 边界。

## 生成后调整

- 用户调整背景、目标、边界：只改 `_index.md` 对应小节，不动 feature 文件夹。
- 增 feature：建 `feature-<name>/` 文件夹与 `.gitkeep`，同步改 `_index.md` 的 feature 段与实现顺序。
- 删 feature：先确认该 feature 下已拆 story 的处置，再删文件夹。
  - story 迁到其他 feature 或标待确认，不直接删用户产出。
- 漏了 feature：补 feature 段、建文件夹、插入实现顺序，复核依赖与 epic 边界。
- 用户推翻 feature 划分：重写 feature 列表与实现顺序，旧文件夹保留待确认或迁移 story。
