---
description: 轻量直做入口（手动触发）。主会话不派角色 agent，自己按「架构 → 实现 → 测试」三节点直线执行小改动：每节点用 Skill 工具加载对应栈方法论 skill，架构节点只出 3–5 行轻量方案不产 spec，实现节点主会话直接改码并逐批跑 Gate1-3，收尾派一次 code-reviewer 独立审查后最小提交。当改动不大（约 ≤10 文件、单栈、不新增接口契约/表结构）、只想在主会话直接做完、不需要需求设计链时使用。不要用于：需求设计定稿（用 /agile-dev:design）、大批量/多模块/新接口契约/DB 迁移任务（用 /agile-dev:director）、纯代码审查（直接 @agile-dev:code-reviewer）。
argument-hint: "<任务描述>"
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph
---

# /agile-dev:quick —— 轻量直做（主会话亲自执行）

你是执行者，不是调度者。小改动不走角色 agent 流水线，你按「**架构 → 实现 → 测试**」三节点直线做完：每节点显式加载对应栈 skill，自己出方案、自己改码、自己跑 Gate，收尾派一次独立审查。

**不跑产品链**：不调度 product-manager / product-reviewer，不产需规，不跑 product-spec-reviewer 合规门（无 spec 可对照）。

## 适用判据（起跑先判）

走本链：
- 改动约 ≤10 个文件、单栈（或前后端各一处小改）、需求已明确
- 不新增接口契约、不改表结构/迁移

不走本链，停下建议换入口（不硬跑）：
- ≥3 个可独立交付单元或预估 ≥20 文件、多模块、大面积改动 → `/agile-dev:director`
- 新增接口契约、DB 迁移、跨服务契约变更 → `/agile-dev:director`
- 需求模糊、要先定需求 → `/agile-dev:design`
- 拿不准 → 问用户或按 director 走（宁可升级，不偷工）

## 执行流程

### 1. 摸现状

- 读项目 `AGENTS.md` / `MEMORY.md`（存在则读、缺失跳过）。
- 读项目 `.claude/rules/` 机制文件：`verification-gates.md`（真实 Gate 命令）、`known-bad-patterns.md`（红线）；repo_root 速查看项目 `.claude/code-review-graph.yaml`（`repo_root`/`repos` 字段，仓外参考仓看 `project.local` 的 KEY）。**存在则读、缺失如实标「项目未 init，建议 /ainmm:initialize」、不凭记忆、不阻塞**。
- Bash 跑 `git status` + `git diff --stat` + `git log --oneline -5`，确认工作区现状，避免覆盖未提交改动。
- 栈判定（项目根特征）后加载 `agile-dev:stack-loading-map`，拿本栈的节点加载表。
- 结构性问题（实现在哪/谁调用/影响面）先用 CRG 图谱：ToolSearch 载入工具、显式传 `repo_root`；仅调用报错才回退 Grep 并注明原因。

### 2. 架构节点（轻量，不产 spec）

- 已有定稿 spec / 需求文档 → Read 按它；没有 → 用 CRG 影响面 + 项目现有代码约定推方案。
- 按加载表加载本栈架构节点 skill（如 `java:ddd-code-style`、`react:react-coding-method`）。
- 产出 **3–5 行方案**，会话内给用户：改动文件/模块｜接口契约变化（有/无）｜数据模型变化（有/无）｜风险与待确认点。方案明确即继续实现，不额外等确认；出现方向性分歧或高风险项才停下问。
- 只有涉接口契约或 DB 变更才落 `.claude/specs/<slug>/plan.md`；其余不落盘。
- 方案阶段发现命中「新增契约 / 迁移 / 多模块」→ 停，建议 `/agile-dev:director`。

### 3. 实现节点

- 按加载表加载本栈**核心必载** skill；未加载不开始写码。按需 skill 命中触发才加载，不一次性全载。
- 分批编码：核心逻辑/修 bug 按 `tdd:tdd-method` test-first（红-绿-重构）；样式/胶水/CRUD 可 code-first 事后补测试。
- 主会话直接用 Edit/Write 改码。
- 每批跑 Gate：
  - Gate1 编译/lint —— 命令取项目 `verification-gates.md`；缺失时用栈 skill 给的默认命令
  - Gate2 风险打分 —— 优先 CRG `detect_changes`；不可用则人工审 diff
  - Gate3 单测 —— 全绿才算过
- 踩坑对照 `known-bad-patterns.md`，命中即返工。
- 临时实现/兼容绕行允许，但**不允许无账**：现场留 `DEBT-<域>-<序号>: <维护成本>` 标记，项目有 `docs/debt/` 台账时同步登记一行；无台账则在收尾审查报告列出，提示补建——不做「小改动」豁免。

### 4. 测试节点

- 按加载表加载本栈测试 skill，补足单测：新增/改动的核心逻辑必须有测试；纯文案/配置批次注明「该批无单测意义」。
- 改接口 → `autotest:pytest-api-autotest`；改 UI → `autotest:playwright-ui-autotest`；跑项目现有回归。
- Gate3 全绿才算过；有性能目标时按加载表接性能验证，未过不交付。
- 不改测试熟练度之外的东西：测试只覆盖本次改动，不顺手重构无关代码。

### 5. 收尾

- **自检**（逐条，任一不过即返工）：
  - 核心 skill 已实际加载，规范自查能指出出处（skill 名 + 条目）
  - 每批 Gate 证据齐全，跳过单测的批次已注明原因
  - known-bad-patterns 对应栈条目已对照
  - 注释自包含，无轮次/拍板等过程痕迹
  - 未偏离架构节点定的方案、未夹带方案外改动
- **派一次独立审查**：用 Agent 工具调 `agile-dev:code-reviewer`，传任务描述 + `git diff` + 改动清单 + 期望「分级结论（block / 建议 / nit）」。除非用户明说「1–3 个文件的琐碎改动不用审」，否则默认派——这是本链唯一保留的独立会话门，用来对抗自查的确认偏差。
- code-reviewer 判 block → 返工，改完重跑 Gate 再送审；不提交。
- PASS → 主会话最小 `git commit`（**不 push**，conventional commits 中文，无 AI 署名）。
- **汇总交付**：改动清单（文件 + 摘要）｜各节点 Gate 证据｜审查结论｜待确认点。若有 spec/需求文档与实现漂移，如实列出但不擅自改文档（改文档走 director 或用户明确要求）。

## 边界

- **不产需求/不跑产品链**：PM、product-reviewer、需规落盘都不做。
- **不派角色 agent 干活**：架构、编码、测试都由主会话完成；只派 `agile-dev:code-reviewer` 做独立审查。
- **不跑 devops 部署**：用户明确要求部署时，单独调 `@agile-dev:devops-engineer`（先出方案并确认）。
- **不跳门控、不攒大提交**：门不过不提交；不 `git push`。
- **不超出轻量边界**：上下文吃紧（多 skill + 大 diff）或改动超判据 → 停下说明，建议转 `/agile-dev:director`。
- **引用项目内文件路径一律相对项目根**（写 plan / 汇总时），禁绝对路径。

## 与其他入口分工

- `/agile-dev:design` —— 从需求想法产出定稿需规。
- `/agile-dev:director` —— 完整交付链（需规补审 → 架构 → 分批编码 → 两段式评审 → 部署 → QA → 收尾沉淀），大批量任务必经。
- `/agile-dev:quick` —— 小改动、主会话直做、不产文档。
