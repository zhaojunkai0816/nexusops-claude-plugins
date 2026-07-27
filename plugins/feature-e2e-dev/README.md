# feature-e2e-dev —— 功能开发端到端引擎

功能开发端到端引擎，仿官方 code-modernization 形态：**workflow 驱动 + agent 聚合**。把一个需求从产品对齐一路送到代码 + 自检 + 测试，对应端到端交付 2.0 的"正向链路"。

## 设计来源

参考阿里端到端交付 2.0 体系（工业流水线式的多 Agent 作业），落地为 Claude Code 插件。核心思想：

- **Harness 约束**：agent 读项目本地 `.claude/rules/`，不凭记忆（通用规范进插件 skill/reference，项目专属规则留项目本地）
- **Spec 流水线**：需求对齐→质检→技术方案→编码→自检→测试，每阶段有产出物 + 门控
- **独立会话质检**：business-analyst / code-reviewer 不共享上游上下文，做"局外人"第二双眼，对抗确认偏差
- **产物落盘**：subagent 不碰文件（避权限坑），内容经 schema 返回，主会话统一落盘到 `.claude/specs/<id>/`

## 结构

```
feature-e2e-dev/
├── .claude-plugin/plugin.json
├── commands/
│   └── feature-e2e-dev.md        # /feature-e2e-dev <需求> [--to] [--tier]
├── workflows/
│   └── feature-e2e-dev.mjs       # 6 工位全链路 workflow
├── agents/                       # 6 个 agent 聚合在引擎内（自包含，无跨插件依赖）
│   ├── product-owner.md          # 需求对齐 → spec.md
│   ├── business-analyst.md       # 需求质检（独立会话，门控）
│   ├── tech-lead.md              # 技术方案 → plan.md
│   ├── backend-developer.md      # 编码 → tasks.md + 代码
│   ├── code-reviewer.md         # 编码后自检（独立会话，多角色，门控）
│   └── qa-engineer.md            # 测试覆盖核对 → test-coverage.md
├── hooks/                        # e2e-loop 飞轮：自动扫 spec 完整性
│   ├── hooks.json
│   └── scripts/e2e-scan.sh
└── skills/
    └── e2e-loop/SKILL.md         # /feature-e2e-dev:e2e-loop 分析反哺
```

## 用法

```
/feature-e2e-dev <需求标识> [--to design|code|test] [--tier standard|simple|trivial]
```

- **--to**：终点。`design`=跑到技术方案；`code`=跑到编码；`test`=全链路（默认）。
- **--tier**：深度。`standard`=完整质检+自检+测试（默认）；`simple`=简化（跳编码后自检多角色、测试简化）；`trivial`=仅需求对齐+编码（跳质检、自检、测试）。

### 阶段与门控

| 阶段 | agent | 产出 | 门控 |
| --- | --- | --- | --- |
| 1 需求对齐 | product-owner | spec.md | - |
| 2 需求质检 | business-analyst | check_reports/check.summary.md | FAIL 则止 |
| 3 技术方案 | tech-lead | plan.md | - |
| 4 编码 | backend-developer | tasks.md + 代码 | - |
| 5 编码后自检 | code-reviewer | check_reports/code-review.md | block 则返工 |
| 6 测试覆盖 | qa-engineer | test-coverage.md | - |

## 执行模式

- **有 Workflow 工具**（首选）：command 触发 `Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/workflows/feature-e2e-dev.mjs", args })`，workflow 脚本编排 6 个 agent，schema 强约束返回，阶段门控，产物内容 return 给主会话落盘。
- **无 Workflow 工具**（fallback）：command 按 workflow 内阶段顺序，用 Agent 工具依次调 `feature-e2e-dev:<agent>`，每阶段传上阶段产出。

## 产出物落盘

主会话在 `.claude/specs/<specId>/` 下落盘：

```
.claude/specs/<specId>/
├── spec.md                       # 产品视角需求规格
├── plan.md                       # 技术方案
├── tasks.md                      # 任务分解 + 代码改动清单
├── check_reports/
│   ├── check.summary.md          # 需求质检报告
│   └── code-review.md            # 编码后自检报告（多角色）
└── test-coverage.md              # 测试覆盖 + AC 覆盖
```

## 统计&Loop 飞轮（e2e-loop）

本插件内置 2.0 的"统计&Loop 工程"——流水线的质量改进部门，让流水线越跑越好。

- **hook 自动扫**：`hooks/scripts/e2e-scan.sh`（PostToolUse 触发）扫 `.claude/specs/` 下每个 spec 文件夹的 4 硬指标完整性（spec.md/plan.md/tasks.md/check_reports/），写 `.claude/specs/.e2e-loop-scan.json`。对应 2.0 的"Agent 生成判定"。
- **skill 分析反哺**：`/feature-e2e-dev:e2e-loop` skill 读扫描数据 + 分析 session log 对话轮次异常、规则违反频次、物料缺陷，输出反哺 rules/物料 的改进建议。对应 2.0 的"4+1 检查"。

飞轮闭环：feature-e2e-dev 跑需求 → 落盘 spec 文件夹 → hook 自动扫完整性 → skill 分析找规律 → 反哺物料优化 → 下个需求验证效果。

## 与原子插件的关系

本引擎的 agent 聚合在插件内，自包含。各原子能力插件（java-coding / pytest / react-coding 等）提供**规范与方法论 skill**（编码规范、测试方法论、脚手架），可独立 `/skill` 调用，也可被本引擎的 agent 在执行时参照（读项目本地 rules + 插件 skill/reference）。

## 依赖

- Claude Code（支持 Workflow 工具的版本，用于 workflow 编排；无 Workflow 工具时 fallback 顺序调 agent）
- 项目本地 `.claude/rules/`（各 agent 读规则真相源；缺失则跳过不凭记忆）
