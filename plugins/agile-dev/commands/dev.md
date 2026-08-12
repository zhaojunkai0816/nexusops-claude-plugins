---
description: 技术开发命令。架构师（architect）负责统筹完整技术交付链：architect 业务规则审查（FAIL 则止）+ 技术方案 plan → java/react-developer 按 plan 编码（每批跑 Gate）→ code-reviewer 自检门（block 返工）→ devops-engineer 部署/健康验证 → tester AC 覆盖核对（质量门）。需规落项目文档库、工程产物落 .claude/specs/<specId>/。当需规已定稿、要进入技术方案/编码/自检/交付时使用；需规未定稿先跑 /agile-dev:design。
argument-hint: "<specId> [--stack java|react|all] [--skip-deploy]"
allowed-tools: Agent, Read, Write, Grep, Glob, Bash
---

# /agile-dev:dev —— 技术开发（architect 负责）

从定稿需规出发，跑完整技术交付链：业务规则审查 → 技术方案 → 编码 → 自检 → 部署/健康 → 测试覆盖。architect 统筹，主会话调度各角色 agent，阶段门控、产物落盘。**测试（tester 覆盖核对）与运维（devops 部署/健康）都作为本命令内的调度环节，不单独开命令**——单角色仍可 `@agile-dev:<role>` 独立调。

## 参数

解析 `$ARGUMENTS`：
- **specId**：需求标识（需规 story 名，如 story-user-login）。用于定位需规源 + 工程产物路径 `.claude/specs/<specId>/`。无则问用户。
- **--stack**：编码范围。`java`=只后端、`react`=只前端、`all`=前后端都跑（默认，按需自动判断）。
- **--skip-deploy**：跳过部署/健康验证（devops-engineer 阶段）。

## 执行流程

### 0. 定位需规源

按 specId Grep/Read 找定稿需规：`docs/requirements/` 下 `story-<specId>.md`（或 fallback `.claude/specs/<specId>/spec.md`）。找不到 → 提示先跑 `/agile-dev:design`，不臆造需求。

### 1. architect：业务规则审查 + 技术方案（Agent 调 agile-dev:architect）

调 `agile-dev:architect`（同步），传入需规 + 要求：
- **业务规则审查**（独立会话，对抗确认偏差）：遗漏分支 / 矛盾规则 / 未覆盖边界 / 不合理假设 → PASS / CONDITIONAL_PASS / FAIL。**FAIL 则止**——停下问用户（回 design 修需规，还是按 architect 意见补充）。
- 通过后出**技术方案 plan**：API 契约 / 数据模型 / 技术决策 / 前后端分工，按需产呈现详设（呈现视角，落文档库）。

返回：verdict + plan content +（按需）呈现详设 content + 建议落点。

### 2. 主会话落盘

- plan → `.claude/specs/<specId>/plan.md`
- 呈现详设（按需）→ 项目文档库 `docs/spec/story-<specId>.md`（读 docs/ainmm-docs-contents.md 决定落点，缺失 fallback `.claude/specs/<specId>/spec-design.md`）

### 3. 编码：java/react-developer（Agent 调，按 --stack）

按 plan 调度 `agile-dev:java-developer` / `agile-dev:react-developer`（可并行）写码：
- 直接改项目代码（其工具含 Edit/Write/Bash，与独立调用一致）
- **每批按 `tdd:tdd-method` 分层走**：核心逻辑必 test-first（先写失败测试【红】→ 最小实现【绿】→ 重构，留红-绿证据）；胶水/CRUD/接口/UI 可 code-first（事后补测试过变异检查，留测试证据）。改动清单含每批测试证据
- 每批跑各自 Gate（`java:java-coding-style` 的 java-gates / `react:react-coding-method` 的 react-gates），踩坑即返工
- 返回：改动清单（文件:行 + 改了什么 + 每批红-绿证据）

主会话记 `.claude/specs/<specId>/tasks.md`（任务分解 + 改动清单）。

### 4. code-reviewer 自检门（独立会话）

调 `agile-dev:code-reviewer` 审 diff → PASS / block（问题清单带 文件:行 + 为什么 + 改法）。审查含**测试质量检查**（对照 `tdd:tdd-method` 的 writing-good-tests：测试命名破坏、断言真行为、无镜像断言/变化探测器、非事后补测凑数）。**block** → 把问题清单喂回对应 developer 返工 → 重审。主会话落 `.claude/specs/<specId>/check_reports/code-review.md`。

### 5. devops-engineer：部署/健康（--skip-deploy 跳过）

调 `agile-dev:devops-engineer` 部署 + 环境健康验证（服务起没起 / 端口通不通 / 依赖连没连上 / 健康检查端点过没过），返回健康证据。不落盘（或记运维摘要到 check_reports/）。

### 6. tester：AC 覆盖核对（质量门）

调 `agile-dev:tester` 逐条 AC 核对覆盖 / 设计用例 / 跑 pytest（Gate4）。Gate4 全绿才允许交付。主会话落 `.claude/specs/<specId>/test-coverage.md`。

### 7. 输出交付汇总

各阶段 verdict（architect / code-reviewer / tester）+ 落盘路径清单（区分文档库 / 工作空间）+ 遗留事项。

## 执行规则

1. **门控顺序**：architect FAIL 不进编码；code-reviewer block 返工；tester Gate4 不绿不交付。
2. **审查独立**：architect / code-reviewer 独立会话，不共享编码者上下文。
3. **落盘分两路**：需规/呈现详设 → 项目文档库（docs/requirements、docs/spec）；工程产物（plan/tasks/review/test）→ `.claude/specs/<specId>/`。
4. **权限兜底**：dev 角色直接写码；若遇 subagent 的 Write/Edit 权限被拒，改为主会话落盘（agent 返回代码内容，主会话应用）。
5. **不臆造**：需规找不到 / 落点约定缺失 → 问用户。臆造的需规源头会让 plan→编码→测试建在错误地基上，越往下游返工越贵（阶段越深，返工要重跑的门越多）。

## 相关

- 角色：`agile-dev:architect`（业务规则审查 + 方案）、`java-developer` / `react-developer`（编码）、`code-reviewer`（自检门）、`devops-engineer`（部署/健康）、`tester`（覆盖核对）
- 方法论：`java:java-coding-style`、`react:react-coding-method`、`code-review:code-review-method`、`pytest:api-test-method`、`tdd:tdd-method`——dev 角色自行加载
- 上游：`/agile-dev:design`（产定稿需规）
- 观测/成熟度：`ainmm:ainmm-guide`、`ainmm:ainmm-observation`（自进化观测报告，不依赖本命令）
