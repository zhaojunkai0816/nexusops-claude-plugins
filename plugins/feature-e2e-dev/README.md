# feature-e2e-dev —— 功能开发端到端引擎

功能开发端到端引擎，仿官方 code-modernization 形态：**workflow 驱动 + agent 聚合**。把一个需求从产品对齐一路送到代码 + 自检 + 测试，对应端到端交付 2.0 的"正向链路"。**5 个 agent 按敏捷构成**。

## 设计来源

参考阿里端到端交付 2.0 体系（工业流水线式的多 Agent 作业），落地为 Claude Code 插件。核心思想：

- **Harness 约束**：agent 加载我们自己的 skill 通用方法论（`ainmm:project-rules` 等，不凭记忆），状态恢复读项目上下文层（AGENTS.md/MEMORY，存在则读缺失跳过）+ **读项目 `.claude/rules/` 拿项目特化实例化**（verification-gates 真实 Gate 命令、known-bad-patterns 项目陷阱、collaboration-contract 协作契约，存在则读缺失跳过不凭记忆）。通用方法论在 skill 不丢，项目 rules 是 ainmm init 填实的实例化补充（见 known-bad-patterns 例外条款）——端到端引擎跑在具体项目里，读项目 rules 合理
- **Spec 流水线**：需求对齐→方案+质检→编码→自检→测试，每阶段有产出物 + 门控
- **独立会话质检**：architect（spec 质检）/ code-reviewer（代码自检）不共享上游上下文，做"局外人"第二双眼，对抗确认偏差
- **产物落盘**：subagent 不碰文件（避权限坑），内容经 schema 返回，主会话统一落盘到 `.claude/specs/<id>/`

## 敏捷构成（5 agent）

| agent | 敏捷角色 | 职责 |
|---|---|---|
| `product-owner` | PO | 产产品视角需规 story（落项目 docs/requirements/）+ 推断落点 |
| `architect` | 架构师 | 独立会话质检 spec（FAIL 则止）+ 质检通过出 plan.md + API 契约 + 数据模型 + 按需产呈现详设（落 docs/spec/） |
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
│   ├── product-owner.md          # 需求对齐 → 需规 story（落项目 docs/requirements/）
│   ├── architect.md              # 方案+质检（独立会话质检 spec，门控；通过出 plan.md + 按需产呈现详设落 docs/spec/）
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
| 1 需求对齐 | product-owner | 需规 story（落 docs/requirements/） | - |
| 2 方案+质检 | architect | check.summary.md + plan.md + 呈现详设（落 docs/spec/，按需） | spec 质检 FAIL 则止 |
| 3 编码 | code-developer | tasks.md + 代码 | - |
| 4 编码后自检 | code-reviewer | check_reports/code-review.md | block 则返工 |
| 5 测试覆盖 | tester | test-coverage.md | - |

## 执行模式

- **有 Workflow 工具**（首选）：command 触发 `Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/workflows/feature-e2e-dev.mjs", args })`，workflow 脚本编排 5 个 agent，schema 强约束返回，阶段门控，产物内容 return 给主会话落盘。
- **无 Workflow 工具**（fallback）：command 按 workflow 内阶段顺序，用 Agent 工具依次调 `feature-e2e-dev:<agent>`，每阶段传上阶段产出。

## 产出物落盘

需规与呈现详设是**项目文档资产**，进项目文档库（跟 repo 走、团队共享）；工程产物是开发过程记录，落工作空间。文档库结构来源 `docs/ainmm-docs-contents.md`（ainmm init 产，缺失则 product-owner 推断或 fallback）。

**项目文档库**（需求资产）：

```
docs/requirements/epic-*/feature-*/story-<specId>.md   # 需规（产品视角，product-owner 产）
docs/spec/story-<specId>.md                           # 呈现详设（呈现视角，architect 按需产，平铺，文头反向链接 story）
```

**工作空间**（工程过程产物）：

```
.claude/specs/<specId>/
├── spec.md                       # 需规 fallback（项目无文档库时才落此，正常进 docs/requirements/）
├── plan.md                       # 技术方案（architect 质检通过后产）
├── tasks.md                      # 任务分解 + 代码改动清单
├── check_reports/
│   ├── check.summary.md          # spec 质检报告（architect 产）
│   └── code-review.md           # 编码后自检报告（多角色）
└── test-coverage.md              # 测试覆盖 + AC 覆盖
```

> 与 ainmm 协作：`/ainmm:init` 产 `docs/ainmm-docs-contents.md` 描述项目文档库结构与落点约定，本引擎读它决定需规/详设往哪落——需规与详设进项目文档库（组织全局视角），不散落工作空间。
## 统计&Loop 飞轮（e2e-loop）

本插件内置 2.0 的"统计&Loop 工程"——流水线的质量改进部门，让流水线越跑越好。

- **hook 自动扫**：`hooks/scripts/e2e-scan.sh`（PostToolUse 触发）扫 `.claude/specs/` 下每个 spec 文件夹的 3 硬指标完整性（plan.md/tasks.md/check_reports/，需规 story 落项目文档库不在此扫、spec.md 留作 fallback 标记不算 missing），写 `.claude/specs/.e2e-loop-scan.json`。对应 2.0 的"Agent 生成判定"。
- **skill 分析反哺**：`/feature-e2e-dev:e2e-loop` skill 读扫描数据 + 分析 session log 对话轮次异常、规则违反频次、物料缺陷，输出反哺 rules/物料 的改进建议。对应 2.0 的"4+1 检查"。

飞轮闭环：feature-e2e-dev 跑需求 → 落盘 spec 文件夹 → hook 自动扫完整性 → skill 分析找规律 → 反哺物料优化 → 下个需求验证效果。

## 与原子插件的关系

本引擎的 agent 聚合在插件内，自包含。各原子能力插件（java / react / pytest 等）提供**通用方法论 skill**（编码规范、测试方法论、脚手架，自包含、跨项目通用、不读项目本地 rules），可独立 `/skill` 调用，也可被本引擎的 agent 在执行时加载（`plugin:skill-name`，通用方法论不凭记忆）。引擎 agent 额外读项目 `.claude/rules/` 拿项目特化实例化（ainmm init 填实，见上 Harness 约束），通用方法论 skill + 项目 rules 实例化两层各司其职。

## 依赖

- Claude Code（支持 Workflow 工具的版本，用于 workflow 编排；无 Workflow 工具时 fallback 顺序调 agent）
- 项目上下文层（AGENTS.md/MEMORY.md，agent 状态恢复读；缺失跳过不阻塞）
