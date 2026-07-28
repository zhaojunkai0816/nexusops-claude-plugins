---
description: 功能开发端到端引擎。把需求从产品对齐送到代码+自检+测试，workflow 编排聚合的 5 个 agent（product-owner→architect→code-developer→code-reviewer→tester，敏捷构成），阶段门控、产物落盘。architect 兼 spec 质检+技术方案。--to design|code|test 控终点，--tier standard|simple|trivial 控深度。当要开发一个新功能、需要从需求到交付的完整流水线时使用。
argument-hint: "<需求标识或简述> [--to design|code|test] [--tier standard|simple|trivial]"
allowed-tools: Workflow, Read, Write, Bash, Grep, Glob, Agent
---

# /feature-e2e-dev:start —— 功能开发端到端引擎

把 `$ARGUMENTS` 指定的需求，按端到端交付 2.0 流水线编排聚合的 5 个 agent（敏捷构成），分阶段执行、门控、产物落盘。

## 编排模型

本命令是"包工头"：自身不做具体活，通过 workflow 调度聚合在本插件内的 5 个 agent。每个 agent 在独立会话工作、经 schema 返回内容、不碰文件（避权限坑），主会话统一落盘。对应端到端交付 2.0 的"正向链路"：产品→方案+质检→编码→自检→测试。

**敏捷角色对照**：product-owner=PO / architect=架构师（兼需求质检，原 business-analyst 并入） / code-developer=Developer（前后端全栈，原 backend-developer 合并前端） / code-reviewer=交叉 review / tester=测试。

## 参数

解析 `$ARGUMENTS`：
- **specId**：需求标识（第一个非 `--` 参数）。用于落盘路径 `.claude/specs/<specId>/`。无则问用户。
- **--to**：终点。`design`=跑到技术方案；`code`=跑到编码；`test`=全链路（默认）。
- **--tier**：深度。`standard`=完整质检+自检+测试（默认）；`simple`=简化（跳编码后自检多角色、测试简化）；`trivial`=仅需求对齐+编码（跳质检、自检、测试）。

## 阶段与调度（5 阶段）

1. **需求对齐**（product-owner）→ spec.md
2. **方案+质检**（architect，独立会话门控）→ 先质检 spec（check_reports/check.summary.md），FAIL 则止；通过则出 plan.md
3. **编码**（code-developer）→ tasks.md + 前后端代码改动
4. **编码后自检**（code-reviewer，独立会话门控）→ check_reports/code-review.md；block 则返工
5. **测试覆盖**（tester）→ test-coverage.md

tier/trivial 跳 2 的质检+4+5；tier/simple 跳 4 的多角色展开、5 简化；--to design 在 2 后停；--to code 在 3 后停。

## 执行

**有 Workflow 工具时**（首选，本插件为此设计）：

```
Workflow({
  scriptPath: "${CLAUDE_PLUGIN_ROOT}/workflows/feature-e2e-dev.mjs",
  args: { specId: "<解析出的需求标识>", to: "<to>", tier: "<tier>" }
})
```

**无 Workflow 工具时**：按 workflow 内阶段顺序，用 Agent 工具依次调 `feature-e2e-dev:product-owner` → `feature-e2e-dev:architect` → `feature-e2e-dev:code-developer` → `feature-e2e-dev:code-reviewer` → `feature-e2e-dev:tester`，每阶段传上阶段产出（spec→plan→tasks），执行 tier/to 的跳过逻辑，门控检查同 workflow。

## 落盘产出

workflow return 各阶段内容 + landing 路径。主会话在 `.claude/specs/<specId>/` 下落盘：
- `spec.md` —— 产品视角需求规格（阶段 1 产）
- `check_reports/check.summary.md` —— spec 质检报告（阶段 2 产，architect 质检产出）
- `plan.md` —— 技术方案（阶段 2 产，architect 质检通过后出）
- `tasks.md` —— 任务分解 + 代码改动清单（阶段 3 产）
- `check_reports/code-review.md` —— 编码后自检报告，多角色（阶段 4 产）
- `test-coverage.md` —— 测试覆盖 + AC 覆盖（阶段 5 产）

## 执行规则

1. **顺序执行 + 门控**：阶段 2 spec 质检 FAIL 不进编码；阶段 4 block 需返工。
2. **agent 不碰文件**：每个 agent 经 schema 返回内容，不调 Write；主会话落盘。
3. **规则来自我们自己的 skill**：所有 agent 调 Skill 工具加载对应插件的 skill（如 `product-design:product-design-method`、`java:java-coding-style`、`react:react-coding-method`、`ainmm:project-rules`），不凭记忆、不读项目本地 rules（公共插件不绑项目本地文件）。
4. **置信度路由**：每阶段 agent 返回 confidence；低置信度处暂停问用户。
5. **失败兜底**：任一 agent 未返回，workflow 记录已完成的阶段产出并结束，不强行继续。

## 开始

1. 解析 `$ARGUMENTS` 得 specId + to + tier；specId 无则问用户。
2. 触发 workflow（或 fallback 顺序调 agent）。
3. 收 workflow return，主会话落盘到 `.claude/specs/<specId>/`。
4. 输出汇总：各阶段 verdict + 落盘路径清单。
