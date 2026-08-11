---
description: 功能开发端到端引擎。把需求从产品对齐送到代码+自检+测试，workflow 编排引用 agile-dev 团队的 5 个 agent（product-owner→architect→code-developer→code-reviewer→tester，敏捷构成），阶段门控、产物落盘。architect 兼 spec 质检+技术方案。需同时安装 agile-dev（引擎引用其 agent）。--to design|code|test 控终点，--tier standard|simple|trivial 控深度。当要开发一个新功能、需要从需求到交付的完整流水线时使用。
argument-hint: "<需求标识或简述> [--to design|code|test] [--tier standard|simple|trivial]"
allowed-tools: Workflow, Read, Write, Bash, Grep, Glob, Agent
---

# /feature-e2e-dev:start —— 功能开发端到端引擎

把 `$ARGUMENTS` 指定的需求，按端到端交付 2.0 流水线编排引用自 agile-dev 团队的 5 个 agent（敏捷构成），分阶段执行、门控、产物落盘。

## 编排模型

本命令是"包工头"：自身不做具体活，通过 workflow 调度引用自 agile-dev 团队的 5 个 agent。每个 agent 在独立会话工作、经 schema 返回内容、不碰文件（避权限坑），主会话统一落盘。对应端到端交付 2.0 的"正向链路"：产品→方案+质检→编码→自检→测试。

**敏捷角色对照**：product-owner=PO / architect=架构师（兼需求质检，原 business-analyst 并入） / code-developer=Developer（前后端全栈，原 backend-developer 合并前端） / code-reviewer=交叉 review / tester=测试。

## 参数

解析 `$ARGUMENTS`：
- **specId**：需求标识（第一个非 `--` 参数）。用于推断文档库落点 + 工程产物路径 `.claude/specs/<specId>/`。无则问用户。
- **--to**：终点。`design`=跑到技术方案；`code`=跑到编码；`test`=全链路（默认）。
- **--tier**：深度。`standard`=完整质检+自检+测试（默认）；`simple`=简化（跳编码后自检多角色、测试简化）；`trivial`=仅需求对齐+编码（跳质检、自检、测试）。

## 阶段与调度（5 阶段）

1. **需求对齐**（product-owner）→ 需规 story（产品视角，落项目 `docs/requirements/.../story-*.md`）
2. **方案+质检**（architect，独立会话门控）→ 先质检 spec（check_reports/check.summary.md），FAIL 则止；通过则出 plan.md + 按需产呈现详设（落项目 `docs/spec/story-*.md`）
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

**无 Workflow 工具时**：按 workflow 内阶段顺序，用 Agent 工具依次调 `agile-dev:product-owner` → `agile-dev:architect` → `agile-dev:code-developer` → `agile-dev:code-reviewer` → `agile-dev:tester`，每阶段传上阶段产出（spec→plan→tasks），执行 tier/to 的跳过逻辑，门控检查同 workflow。

## 落盘产出

workflow return 各阶段内容 + landing 路径。主会话分两路落盘（文档库结构来源 `docs/ainmm-docs-contents.md`，ainmm init 产，缺失则 product-owner 推断或 fallback）：

**项目文档库**（需求资产，进 docs/，跟 repo 走、团队共享）：

- `docs/requirements/epic-*/feature-*/story-<specId>.md` —— 需规（产品视角，product-owner 产）。落点由 product-owner 读 `docs/ainmm-docs-contents.md` + requirements-lifecycle 规约推断（归哪个 epic/feature）；项目无文档库则 fallback `.claude/specs/<specId>/spec.md`
- `docs/spec/story-<specId>.md` —— 呈现详设（呈现视角，architect 按需产，平铺，文头反向链接 story）。spec 无呈现细节则不产

**工作空间**（工程过程产物，进 .claude/specs/，不入文档库）：

- `.claude/specs/<specId>/check_reports/check.summary.md` —— spec 质检报告（architect 质检产出）
- `.claude/specs/<specId>/plan.md` —— 技术方案（architect 质检通过后出）
- `.claude/specs/<specId>/tasks.md` —— 任务分解 + 代码改动清单（code-developer 产）
- `.claude/specs/<specId>/check_reports/code-review.md` —— 编码后自检报告，多角色（code-reviewer 产）
- `.claude/specs/<specId>/test-coverage.md` —— 测试覆盖 + AC 覆盖（tester 产）

> 需规与详设是项目文档资产，必须进项目文档库（组织全局视角），不散落工作空间；工程产物是开发过程记录，落工作空间即可。文档库结构由 `/ainmm:init` 产 `docs/ainmm-docs-contents.md` 描述，引擎读它落盘——插件协作。

## 执行规则

1. **顺序执行 + 门控**：阶段 2 spec 质检 FAIL 不进编码；阶段 4 block 需返工。
2. **agent 不碰文件**：每个 agent 经 schema 返回内容，不调 Write；主会话落盘。
3. **规则来自我们自己的 skill + 项目 rules 实例化**：通用方法论由 agent 调 Skill 工具加载对应插件 skill（`product-design:product-design-method`、`java:java-coding-style`、`react:react-coding-method`、`ainmm:project-rules` 等），不凭记忆；feature-e2e-dev 是端到端引擎（非通用 skill），跑在已被 ainmm init 的具体项目里，agent 额外读项目 `.claude/rules/`（verification-gates 拿真实 Gate 命令、known-bad-patterns 拿项目特化陷阱、collaboration-contract 拿协作契约）拿项目特化实例化——存在则读、缺失跳过、不凭记忆（同 AGENTS.md 模式；通用方法论在 skill 不丢，见 known-bad-patterns 例外条款）。
4. **置信度路由**：每阶段 agent 返回 confidence；低置信度处暂停问用户。
5. **失败兜底**：任一 agent 未返回，workflow 记录已完成的阶段产出并结束，不强行继续。

## 开始

1. 解析 `$ARGUMENTS` 得 specId + to + tier；specId 无则问用户。
2. 触发 workflow（或 fallback 顺序调 agent）。
3. 收 workflow return，按 landing 分两路落盘：需规与呈现详设落项目文档库（landing.storyPath / landing.specDesignPath），工程产物落工作空间 `.claude/specs/<specId>/`。
4. 输出汇总：各阶段 verdict + 落盘路径清单（区分文档库 / 工作空间）。
