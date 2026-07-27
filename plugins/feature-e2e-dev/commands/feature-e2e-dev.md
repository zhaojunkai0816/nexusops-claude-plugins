---
name: feature-e2e-dev
description: 功能开发端到端引擎。把一个需求从产品对齐一路送到代码+测试+审查。编排 product-design → java-coding/react-coding → pytest → code-review 各原子插件的 agents，分阶段执行、质检门控、产出落盘。当要开发一个新功能、需要从需求到交付的完整流水线时使用。
argument-hint: "<需求标识或简述>"
allowed-tools: Agent, Read, Write, Bash, Grep, Glob
---

# /feature-e2e-dev —— 功能开发端到端引擎

把 `$ARGUMENTS` 指定的需求，按端到端流水线编排各原子插件的 agent，分阶段执行、质检门控、产出主会话落盘。

## 编排模型

本命令是"包工头"：自身不做具体活，只调度原子插件的 agent。每个 agent 在独立会话工作、经 schema 返回、不碰文件（避权限坑），主会话统一落盘。

## 阶段与调度

### 阶段 1：需求对齐（product-design 插件）
- 调 `product-design` 插件的 **product-owner** agent：对需求做产品视角对齐，产 spec.md（用户故事 + Given-When-Then AC + 业务规则 + 非目标）
- agent 读项目本地 `.claude/rules/requirements-lifecycle.md` + `cases-e2e.md`（若有）

### 阶段 2：需求质检（product-design 插件，门控）
- 调 **business-analyst** agent：独立会话质检 spec（不共享 product-owner 上下文），查业务规则漏洞 + 产品视角污染
- **门控**：质检 FAIL（技术污染或 AC 是接口契约）→ 不进设计，落盘 spec + 质检报告后结束
- CONDITIONAL_PASS / PASS → 进阶段 3

### 阶段 3：技术方案（java-coding 插件）
- 调 **tech-lead** agent：把 spec 转工程化 plan.md（系统结构/主流程/模块拆分/数据模型/迁移/向后兼容）
- agent 读项目本地 `.claude/rules/known-bad-patterns.md` + 架构文档（若有）+ 既有代码现状（Grep，不空想）
- 复用既有架构，不另起炉灶

### 阶段 4：编码（java-coding / react-coding 插件，按方案分流）
- 后端改动 → 调 **backend-developer** agent（java-coding）：按 plan 分批改 Java，每批跑 Gate1 编译 / Gate2 风险 / Gate3 单测
- 前端改动 → 调 **frontend-developer** agent（react-coding）：按 plan + 设计稿分批改 React，每批跑 Gate1 类型检查+lint / Gate2 风险
- **方案说无改动就不造**：plan 判定某端无改动，该端只核对不强行造
- agent 读项目本地对应语言 rules + known-bad-patterns

### 阶段 5：测试（pytest 插件，若涉及接口测试）
- 调 **qa-engineer** agent：基于 AC 设计 pytest 用例（复用 AO 四层）、跑 Gate4、核对 AC 覆盖
- agent 读项目本地 `.claude/rules/pytest-*.md`（若有）
- 若功能不涉及接口测试（纯前端 UI / 纯文档），跳过此阶段

### 阶段 6：代码审查（code-review 插件）
- 调 **code-reviewer** agent：独立会话对抗性审查全部代码改动（不共享编码者上下文），多维度（安全/性能/正确性/架构/可维护性/规范）
- agent 读项目本地 `.claude/rules/known-bad-patterns.md` + `verification-gates.md`，若有 code-review-graph MCP 用 detect_changes 风险打分
- 输出 verdict：approve / request_changes / block

## 执行规则

1. **顺序执行 + 门控**：阶段 2 FAIL 不进阶段 3；阶段 6 block 需返工。
2. **agent 不碰文件**：每个 agent 经 schema 返回内容，不调 Write；主会话落盘到 `.claude/specs/<需求标识>/`（spec.md / check.summary.md / plan.md / tasks.md）。
3. **读本地 rules**：所有 agent 读项目本地 `.claude/rules/`，不凭记忆。通用规范查各原子插件的 skill/reference（去耦版，跨项目适用），项目专属规则读项目本地 `.claude/rules/`（若有，缺失跳过不凭记忆）。
4. **置信度路由**：每阶段 agent 返回 confidence；低置信度处暂停问用户。
5. **失败兜底**：任一 agent 未返回，记录已完成的阶段产出并结束，不强行继续。

## 落盘产出

主会话在 `.claude/specs/<需求标识>/` 下落盘：
- `spec.md` —— 产品视角需求规格（阶段 1 产）
- `check_reports/check.summary.md` —— 需求质检报告（阶段 2 产）
- `plan.md` —— 技术方案（阶段 3 产）
- `tasks.md` —— 任务分解 + 代码改动清单 + Gate 证据（阶段 4 产）
- `test-design.md` —— 测试设计 + AC 覆盖（阶段 5 产，若涉及）
- `review.md` —— 代码审查报告（阶段 6 产）

## 调用各 agent 的方式

用 Agent 工具，`subagent_type` 填对应 agent 名（这些 agent 由各原子插件提供，已 enabled 的插件自动可用）：
- `product-owner` / `business-analyst` ← product-design 插件
- `tech-lead` / `backend-developer` ← java-coding 插件
- `frontend-developer` ← react-coding 插件
- `qa-engineer` ← pytest 插件
- `code-reviewer` ← code-review 插件

每个 agent 调用时，把前一阶段产出作为输入传给它（如 spec 传给 tech-lead、plan 传给 backend-developer）。

## 开始

1. 解析 `$ARGUMENTS` 得需求标识；无则问用户。
2. 按阶段 1→6 顺序执行，每阶段调对应 agent、传上阶段产出、收 schema 结果。
3. 阶段 2 / 6 门控检查。
4. 汇总各阶段产出，主会话落盘到 `.claude/specs/<需求标识>/`。
5. 输出汇总：各阶段 verdict + 落盘路径清单。
