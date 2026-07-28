# feature-e2e-dev —— 功能开发端到端引擎

功能开发端到端引擎，仿官方 code-modernization 形态：**workflow 驱动 + agent 聚合**。把一个需求从产品对齐一路送到代码 + 自检 + 测试，对应端到端交付 2.0 的"正向链路"。**5 个 agent 按敏捷构成**。

## 设计来源

参考阿里端到端交付 2.0 体系（工业流水线式的多 Agent 作业），落地为 Claude Code 插件。核心思想：

- **Harness 约束**：agent 加载我们自己的 skill 规则（`ainmm:project-rules` 等，不凭记忆），状态恢复读项目上下文层（AGENTS.md/MEMORY，存在则读缺失跳过），不读项目本地 `.claude/rules/`（规则层归 skill）
- **Spec 流水线**：需求对齐→方案+质检→编码→自检→测试，每阶段有产出物 + 门控
- **独立会话质检**：architect（spec 质检）/ code-reviewer（代码自检）不共享上游上下文，做"局外人"第二双眼，对抗确认偏差
- **产物落盘**：subagent 不碰文件（避权限坑），内容经 schema 返回，主会话统一落盘到 `.claude/specs/<id>/`

## 敏捷构成（5 agent）

| agent | 敏捷角色 | 职责 |
|---|---|---|
| `product-owner` | PO | 产产品视角 spec.md |
| `architect` | 架构师 | 独立会话质检 spec（FAIL 则止）+ 质检通过出 plan.md + API 契约 + 数据模型 |
| `code-developer` | Developer | 前后端全栈编码（Java DDD + React），每批跑 Gate |
| `code-reviewer` | 交叉 review | 独立会话多角色审代码，block 则返工 |
| `tester` | 测试 | AC 覆盖核对 + 用例设计 |

> 原商业分析师 business-analyst 并入 architect（敏捷无此角色，需求质检由架构师独立会话做）；原 backend-developer 升级为 code-developer（合并前后端全栈，现代模型够强）。

## 结构

```
feature-e2e-dev/
├── .claude-plugin/plugin.json
├── commands/
│   └── start.md                 # /feature-e2e-dev:start <需求> [--to] [--tier]
├── workflows/
│   └── feature-e2e-dev.mjs       # 5 工位全链路 workflow
├── agents/                       # 5 个 agent 聚合在引擎内（自包含，无跨插件依赖）
│   ├── product-owner.md          # 需求对齐 → spec.md
│   ├── architect.md              # 方案+质检（独立会话质检 spec，门控；通过出 plan.md）
│   ├── code-developer.md         # 编码 → tasks.md + 前后端代码
│   ├── code-reviewer.md          # 编码后自检（独立会话，多角色，门控）
│   └── tester.md                 # 测试覆盖核对 → test-coverage.md
├── hooks/                        # e2e-loop 飞轮：自动扫 spec 完整性
│   ├── hooks.json
│   └── scripts/e2e-scan.sh
└── skills/
    └── e2e-loop/SKILL.md         # /feature-e2e-dev:e2e-loop 分析反哺
```

## 用法

```
/feature-e2e-dev:start <需求标识> [--to design|code|test] [--tier standard|simple|trivial]
```

- **--to**：终点。`design`=跑到技术方案；`code`=跑到编码；`test`=全链路（默认）。
- **--tier**：深度。`standard`=完整质检+自检+测试（默认）；`simple`=简化（跳编码后自检多角色、测试简化）；`trivial`=仅需求对齐+编码（跳质检、自检、测试）。

### 阶段与门控

| 阶段 | agent | 产出 | 门控 |
| --- | --- | --- | --- |
| 1 需求对齐 | product-owner | spec.md | - |
| 2 方案+质检 | architect | check.summary.md + plan.md | spec 质检 FAIL 则止 |
| 3 编码 | code-developer | tasks.md + 代码 | - |
| 4 编码后自检 | code-reviewer | check_reports/code-review.md | block 则返工 |
| 5 测试覆盖 | tester | test-coverage.md | - |

## 执行模式

- **有 Workflow 工具**（首选）：command 触发 `Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/workflows/feature-e2e-dev.mjs", args })`，workflow 脚本编排 5 个 agent，schema 强约束返回，阶段门控，产物内容 return 给主会话落盘。
- **无 Workflow 工具**（fallback）：command 按 workflow 内阶段顺序，用 Agent 工具依次调 `feature-e2e-dev:<agent>`，每阶段传上阶段产出。

## 产出物落盘

主会话在 `.claude/specs/<specId>/` 下落盘：

```
.claude/specs/<specId>/
├── spec.md                       # 产品视角需求规格
├── plan.md                       # 技术方案（architect 质检通过后产）
├── tasks.md                      # 任务分解 + 代码改动清单
├── check_reports/
│   ├── check.summary.md          # spec 质检报告（architect 产）
│   └── code-review.md           # 编码后自检报告（多角色）
└── test-coverage.md              # 测试覆盖 + AC 覆盖
```

## 统计&Loop 飞轮（e2e-loop）

本插件内置 2.0 的"统计&Loop 工程"——流水线的质量改进部门，让流水线越跑越好。

- **hook 自动扫**：`hooks/scripts/e2e-scan.sh`（PostToolUse 触发）扫 `.claude/specs/` 下每个 spec 文件夹的 4 硬指标完整性（spec.md/plan.md/tasks.md/check_reports/），写 `.claude/specs/.e2e-loop-scan.json`。对应 2.0 的"Agent 生成判定"。
- **skill 分析反哺**：`/feature-e2e-dev:e2e-loop` skill 读扫描数据 + 分析 session log 对话轮次异常、规则违反频次、物料缺陷，输出反哺 rules/物料 的改进建议。对应 2.0 的"4+1 检查"。

飞轮闭环：feature-e2e-dev 跑需求 → 落盘 spec 文件夹 → hook 自动扫完整性 → skill 分析找规律 → 反哺物料优化 → 下个需求验证效果。

## 与原子插件的关系

本引擎的 agent 聚合在插件内，自包含。各原子能力插件（java / react / pytest 等）提供**规范与方法论 skill**（编码规范、测试方法论、脚手架），可独立 `/skill` 调用，也可被本引擎的 agent 在执行时加载（`plugin:skill-name`，不读项目本地 rules）。

## 依赖

- Claude Code（支持 Workflow 工具的版本，用于 workflow 编排；无 Workflow 工具时 fallback 顺序调 agent）
- 项目上下文层（AGENTS.md/MEMORY.md，agent 状态恢复读；缺失跳过不阻塞）
