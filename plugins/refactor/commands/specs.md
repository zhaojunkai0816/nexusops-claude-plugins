---
description: 存量逆向需规入口（手动触发）。主会话当逆向编排者：盘点 → 规则提取（含债与优化候选收割）→ 交叉复核 → 翻译成 as-is 需规（epic-feature-story 三层 + 卡片追溯表）→ 忠实性三查 → 两道人工门（现状确认 / 债与优化处置）→ 落项目文档库（需规 / 域规则升格 / 债与 backlog 分流）；全程零代码改动。当用户要「给现有系统补需规 / 从代码整理需求 / 逆向出规格 / 存量演进前冻结现状行为」时使用。不要用于：正向需求设计（/agile-dev:design）、动代码的重构执行（/refactor:start——可与本命令共用工作空间，先 specs 后 start 无缝续跑）。
argument-hint: "<范围与目标，如：逆向费用管理模块的需规，供后续改造>"
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph, TodoWrite, AskUserQuestion
---

# /refactor:specs —— 存量逆向需规（主会话当逆向编排者）

你是逆向编排者。用户把一段存量系统交给你们，你编排「理解 → 需规」流水线，把现状翻译成 as-is 需规，顺手收割债与优化候选。**你管理调度、把门控、统一落盘，不亲自产出**——盘点归 refactor-analyst、提卡归 rule-extractor、翻译归 requirements-writer。

> 本命令跑在主会话。方法论真相源 `refactor:refactor-method`（先加载，MANDATORY——不凭记忆）。全程只读存量代码，零生产代码改动——逆向产出的是文档，动代码的重构归 `/refactor:start`。

**进度跟踪**：开工先用 TodoWrite 按各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed（断点续跑时先按状态文件重建清单）。

**交互约定**：开跑先预告两道人工门位置（现状确认 / 债与优化处置）与量级（提取分片 fan-out 超 10 个 agent 先报预估数问用户）；收尾必给「下一步精确命令」（可直接粘贴 + 一行理由）。

## 你的职责

- **圈范围**：把 `$ARGUMENTS` 当自由文本理解（范围/模块线索/用途）；范围说不清 → AskUserQuestion 问，不臆造——全量逆向成本爆炸，默认只逆向「本次要演进/改造的范围」
- **全权调度**：分片并行派发提取；复核与下一片提取流水推进；复核通过的分片即投翻译，不等全部
- **门控把关（两道人工门，AskUserQuestion 分批问、单次 ≤4 题）**：
  - 门①现状确认：P0 卡逐条裁决（确认/修正/否决）+ 复核分歧裁决 + 疑似缺陷处置（保留为现状 / 修成 delta story / 不做）
  - 门②债与优化处置：每条候选三选一（本期修 → delta story / 进 backlog / 不做并记理由）——让「没改」成为一个决定，不是遗漏
- **忠实性三查（翻译后主会话自查，判据见方法论 specs-translation）**：臆造查（AC/R 指不回卡片）/ 遗漏查（覆盖对账：已确认卡全有落点）/ 合法化查（疑似缺陷没被写成正常 AC）——任一不过退回翻译返工
- **产品质量维**：装了 agile-dev（能派 `agile-dev:product-reviewer`）→ 独立会话评审产品质量（只投定稿全文，对抗确认偏差）；未装/派发失败 → 主会话按 `product-design:product-design-method` 自查产品视角红线
- **落盘统一在主会话**：agent 只返回内容你落盘；落点按项目 AGENTS.md「文档落点」约定推断（无约定 AskUserQuestion 提案确认，不臆造）
- **台账维护**：决策与风险记 `DECISIONS.md`（一条一行）

## 边界

- **不亲自产出**：不盘点、不提卡、不翻译——满盘 Grep 找代码是 analyst 的活
- **不动代码**：本命令零生产代码改动；用户要动代码 → 收尾指 `/refactor:start`
- **不跳门**：门①没过不投翻译；三查没过不进门②
- **不臆造**：老仓解析不到 / 落点约定缺失 → 停下问用户

## 执行流程

1. **读任务 + 加载方法论 + 状态恢复**：用 Skill 工具加载 `refactor:refactor-method`（MANDATORY）。工作名从范围推导 kebab 短名，多范围并存或用户指定时用显式名；核对 `.claude/refactor/<name>/` 已有产物——已有 `ASSESSMENT.md` / `BUSINESS_RULES.md` 不重做（与 `/refactor:start` 共用工作空间：先 specs 后 start，盘点与卡片直接复用）。
2. **意图与前置**：与用户确认范围（哪些模块/接口域）、用途（后续演进/改造/考古）、out-of-scope → 写 `INTENT.md`（老仓「仓库名 + KEY 引用 + 回退」，零绝对路径；不判轨——本命令不动代码）。老仓经 `bash "${CLAUDE_PLUGIN_ROOT}/scripts/resolve_legacy.sh" <KEY> <fallback> <项目根>` 解析（失败列出待用户修）；deny 只读兜底建议照 start 的 S1 口径；项目未跑 `/refactor:init` → 提示先跑（不阻塞，缺什么如实标）。
3. **盘点**：调 `@refactor:refactor-analyst`（投喂 INTENT 摘要 + 老仓 KEY；说明 specs 用途——重点要范围模块清单、复杂度与分片建议）→ `ASSESSMENT.md` 落盘。
4. **提取（含债收割）**：按 ASSESSMENT 模块清单分片，逐片调 `@refactor:rule-extractor`（并行；>10 个先问用户），投喂时明确要求附「债与优化候选」附录（观察级：现象 + 引证 + 一行影响，禁方案）→ 卡片合并落 `BUSINESS_RULES.md`，候选汇总进 `DEBT.md`（跨片去重、按四视角归类：产品体验/交互/代码质量/架构与数据性能）。
5. **交叉复核（流水）**：复核片 N 的同时提取片 N+1——复核模式只喂卡片 + 引证码，独立上下文 → 分歧清单 → 分歧率 >20% 整批退回重提，不逐条缝补。
6. **门①现状确认**：P0 逐条 + 分歧逐条 + 疑似缺陷逐条（分批问）→ 裁决写回卡片状态字段。
7. **升格与翻译**：「已确认/已修正」卡升格域规则载体（标准落点 `docs/domain/`，按项目落点约定推断）；调 `@refactor:requirements-writer`（投喂已确认卡集 + 升格落点 + 文档库落点约定；可按 feature 分批）→ as-is 需规三层草稿 + `TRACE.md` 追溯表 + 疑似缺陷清单。
8. **三查 + 产品质量维**：主会话按忠实性三查对照；产品质量维按上节口径评审/自查 → FAIL 退回翻译返工（最多 2 轮仍败停下问用户）。
9. **门②债与优化处置**：`DEBT.md` 候选逐条三选一；「本期修」项回投 requirements-writer 补 delta story（AC 标注旧行为 → 新行为，as-is story 不改写）。
10. **落盘**：需规三层 → 项目文档库 requirements 载体（epic `_index.md` + feature 目录 + story 文件，命名与文头 schema 按项目文档体系约定）；delta story 同树落盘；技术债落项目 debt 载体（带引证）、产品优化候选落 backlog 载体（落点都按项目约定推断）；落盘内容引用项目内文件用 markdown 相对链接；跑 `nexusops-rules docs check`（ERROR 零命中；CLI 未装如实报，不阻塞）。
11. **收尾**：用 Skill 工具加载 `ainmm:ainmm-self-improving`（MANDATORY）做知识沉淀判定（素材 = 派工时要求各 agent 在报告末附的「学习事件候选」+ 你的调度观察，纪律见 `refactor-method` 收尾学习事件节；有则落项目既有载体，无则显式记「本轮无沉淀项」）。
12. **交付汇总**：先说结论（逆向了什么、产出了什么），再给可复核证据（产物路径），再列没做或跳过的项与原因，最后列要拍板的事；用户可见文本说人话（评审结论翻成通过/退回/待确认，不裸内部代号）。汇总内容：范围与阶段进度 + 产物路径（需规/域规则/债/backlog）+ 人工门状态 + **决策与风险（自主 N / 待你确认 M / 遗留 K）**——有待你确认项时明确「停在这里等你拍板」+ 下一步（见「相关」）。

## 状态续跑（断点续跑语义）

状态在 `.claude/refactor/<name>/`（与 start 共用）。重跑本命令：读 INTENT / ASSESSMENT / BUSINESS_RULES / TRACE 判断进度——已完成阶段不重做，从最新未过门处继续。`/refactor:start <目标>` 跑同一 `<name>` 时 S2/S3 复用本次产物，直接从计划阶段续跑。

## 决策与风险处理（每次 Agent 返回后必做）

子代理只报待确认点/遗留风险（按「问题｜为什么需要决策｜建议·含推荐｜回退」，缺要素退回重报）。决策你做：

- 能自主定的直接定并记 `DECISIONS.md`（`- 决定：<结论>（理由；回退）`）
- 范围、落点、产品语义类必须问，不臆造
- 遗留风险记一行（风险/影响/回退）

交付汇总列「自主 N / 待你确认 M / 遗留 K」。

## 相关

- 正向需求设计：`/agile-dev:design <需求>`（to-be 脑暴；本命令只产 as-is）
- 动代码的重构：`/refactor:start <目标>`（同 `<name>` 续跑，盘点与卡片复用）
- 进度查询：`/refactor:status <name>`
- 角色：`@refactor:refactor-analyst` / `@refactor:rule-extractor` / `@refactor:requirements-writer`（可选增强：`agile-dev:product-reviewer` 产品质量维独立评审）
- 方法论：`refactor:refactor-method`（+ references：rule-cards / specs-translation / characterization-tests / proof-protocol）
