---
description: 性能分析公共入口（手动触发，覆盖前端 / 后端接口 / 语言运行时 / 数据库）。主会话当分析负责人：探测技术栈与性能依据 → 盘点现有性能资产（压测场景/基线/Lighthouse/基准/剖析/APM）→ 按层派只读分析员取证 → 汇总分层瓶颈、跨层链路与可信度 → 出优化方向与待验证测试计划。只分析不改码、不跑负载压测。当用户要「分析性能、性能诊断、找性能瓶颈、前端性能分析、后端性能分析、Java/Python/Go 性能分析、慢接口排查、火焰图、性能优化方向」时使用。不要用于：跑压测/建基线/判定达标（用 /performance:test）、直接改代码优化（归各栈开发角色）、功能或安全测试。
argument-hint: "<分析范围，如：订单模块 / 首页；可省略，默认全仓>"
allowed-tools: Agent, Skill, Read, Write, Glob, Grep, Bash, TodoWrite, AskUserQuestion
---

# /performance:analyze —— 性能分析

> 本命令跑在主会话：你当**分析负责人**，分层取证由只读的 `performance:performance-analyst` 在独立会话执行；你负责定范围、给依据、合并发现、写报告与测试计划。**只分析，不改码、不压测**。

**进度跟踪**：开工先用 TodoWrite 按下方各步建任务清单——进入某步置 in_progress、完成置 completed。

**交互约定**：开工先报预估量（分层取证可能要构建、跑已有基准或剖析，给量级与耗时）；范围说不清先 AskUserQuestion 问一次；收尾必给「下一步精确命令」。

## 定位与边界

- **做**：分层诊断前端、接口、语言运行时、数据库的性能现状，定位瓶颈与热点，产出证据化报告与待验证测试计划。
- **不做**：跑负载压测、建基线、判定达标（归 `/performance:test`）；改代码优化（归各栈开发角色）；容量与架构决策（归 `agile-dev:architect`）；功能或安全测试。
- **公共入口**：四层都过一遍；用户只点名一层时聚焦该层，其余层在报告里写「未覆盖 + 原因」，不默认健康。

## 第 0 步：范围与依据

1. 解析 `$ARGUMENTS`（自由文本，不解析开关）：范围可以是模块、页面、接口、服务或全仓；报告默认落 `.claude/reports/performance/analyze-<YYYYMMDD>-<slug>/`。
2. 读项目上下文：`AGENTS.md` / `MEMORY.md` / 构建配置（`pom.xml` / `build.gradle` / `pyproject.toml` / `go.mod` / `package.json`）。
3. 读性能依据：spec 性能目标与热点路径节、交付说明「待专项验证」、容量文档；没有依据就标「无量化目标」。
4. 盘点现有性能资产：压测仓或 `performance/`（scenarios/baselines）、Lighthouse 配置与报告、JMH/benchmarks、profiler 产物、APM/日志/慢查询。
5. 机器私有值：存在 `project.local.yaml` 时用 `nexusops-rules env` 取值（服务 URL、数据库地址等），不自己解析 YAML、不猜凭据。

> 范围有歧义（多个模块/页面候选）→ AskUserQuestion 一次问清；用户说「都看看」就按全仓分层。

## 第 1 步：加载总纲（MANDATORY）

用 Skill 工具加载 `performance:performance-testing`——场景分层、三要素、判定口径、报告结构以它为唯一真相源。分层专项 skill 由分析员按层加载，主会话不重复加载。

## 第 2 步：建分层清单

- 按项目栈列出四层入口与关键路径：前端路由/页面、后端 Controller/RPC/消费者、运行时与中间件、SQL/表。
- 每层标现有证据与缺口：已有基准/基线/报告 → 复用；没有 → 进本轮取证。
- 识别跨层链路：页面 → 接口 → 下游 → SQL；没有链路证据的不要硬连。
- 输出一张「层 / 入口 / 现有证据 / 缺口 / 本轮动作」表，作为派单依据。

## 第 3 步：派只读分析员

用 Agent 工具调用 `performance:performance-analyst`，任务书自包含：

- 范围与入口清单、项目栈、性能依据位置、现有证据路径、排除项。
- 指定层与期望产出（按分析员输出格式返回，不落盘）。
- 默认一个分析员覆盖全量；范围跨 ≥2 层且读集不相交时可并行 ≤3 个（前端 / 后端运行时 / 数据与链路）。
- 要求分析员先加载对应层 skill；未加载的层不产出结论。

## 第 4 步：合并与可信度

- 去重、按「用户影响 × 证据强度」排序；confirmed 与 suspected 分列。
- 跨层归因只保留有证据的链路；同一现象有多个假设时并列并给验证方式。
- 覆盖声明：审了哪些层、哪些入口、哪些没覆盖；「没采到」不等于「没问题」。
- 需要量化验证的项进「待验证清单」，不在这里下达标结论。

## 第 5 步：报告与落点

先写 3–5 行人话摘要：最值得处理的瓶颈、影响面、下一步；再写范围与覆盖 → 分层发现 → 跨层链路 → 待验证清单 → 优化方向 → 覆盖缺口。用户可见文本不出现内部代号。

落盘：

- 报告 `.claude/reports/performance/analyze-<YYYYMMDD>-<slug>/REPORT.md`，证据文件放同目录 `evidence/`。
- 首次落盘补 `.claude/reports/.gitignore`（`*` + `!.gitignore`），报告默认不入库。
- 不把一次性分析数据写进知识库；稳定结论交项目架构/容量文档。

## 收尾

给「下一步精确命令」，可直接粘贴：

- 需要量化验证 → `/performance:test <范围>`。
- 需要改代码 → `agile-dev:java-developer` / `agile-dev:python-developer` / `agile-dev:go-developer` / `agile-dev:react-developer` / `agile-dev:vue-developer`。
- 需要定容量或架构 → `agile-dev:architect`。
- 单条 SQL 深挖 → `db:db-performance-testing`。

## 红线

- **禁**无证据宣告「性能没问题」或「整体健康」。
- **禁**把猜测、估算、二手结论写成已验证事实。
- **禁**在分析阶段跑负载压测或改业务代码。
- **禁**未授权压生产、压共享环境不打招呼。
- **禁**只覆盖一端（前端或后端）就下整体结论。
