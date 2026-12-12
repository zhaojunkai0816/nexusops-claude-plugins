# harness —— 项目 AI harness 工程化

## 安装

```bash
/plugin install harness@nexusops-plugins --scope project
```

本插件把 AINMM 五层模型落到工程：项目上下文骨架、工程骨架与版本基线、验证门禁、知识库治理、协作规范、观测报告与学习闭环。成熟度模型本身（评分、定级、提升路径）在 `ainmm` 插件，观测采集在 `observability` 插件，本插件只承载工程实现与观测消费。

## 组件清单

### 入口 command

| 入口 | 作用 |
| --- | --- |
| `/harness:project-new` | 项目初始化：新项目落工程骨架并建上下文，已有项目只建上下文。 |
| `/harness:harness-init` | 已有项目 harness 初始化：扫现状、按装配决策生成 AGENTS.md / docs / MEMORY / 机制 rules / project-workspace，装 Gate1 与 CRG。 |
| `/harness:harness-update` | harness 增量同步：memory、rules、docs、AGENTS.md、项目 skills/commands/agents、运维脚本、观测台账的漂移对账。 |
| `/harness:component-optimize` | 组件与知识资产深度优化：审 skill、command、agent、rules、hooks、docs 的设计、内容、冗余、文风、过时、自动化缺口与触发链路，确认后落地并复评。 |
| `/harness:harness-optimize` | harness 优化：读 component-optimize 报告或快速审计，确认后改结构、上下文、rules、docs 与组件，逐批复验。 |
| `/harness:project-migrate` | 存量项目工程标准对账与迁移：按 project-scaffold 标准扫现状、补缺、做版本漂移迁移、冒烟复验。 |
| `/harness:knowledge` | 知识库治理：audit 诊断、organize 整理、curate 生命周期，按模式执行。 |
| `/harness:self-improve` | 经验沉淀与 skill 优化：基于观测台账与交付过程文件，找可复用经验、失败模式与 skill 缺口。 |

### skill

| skill | 作用 |
| --- | --- |
| `harness:project-harness` | 项目 harness 目标形态、设计判定与协作契约：载体分工、验证门禁、机制 rules、置信度路由、memory；执行步骤归 init/update 等 command。 |
| `harness:project-harness-architecture` | 资产架构诊断与重构方法论：五层模型、八维判据、重复与缺口、重构动作；由 component-optimize 的结构面加载。 |
| `harness:project-harness-component` | 组件标准与评审口径：证据、结构盘点、五视角、阻断项、硬门、评分锚点与 scorecard；由 component-optimize 与 component-reviewer 加载。 |
| `harness:project-scaffold` | 项目骨架标准方法论：部件、栈与版本基线、落骨架、冒烟、质量度量、git 门禁、对账；各栈标准在 references/<stack>.md。 |
| `harness:version-management` | 版本管理方法论（选装，禁自动加载）：SemVer、提交规范、功能点变更记录、发版与 Gate1 版本门禁；开关在 `project.yaml` 的 `nexusops.version.enabled`。 |
| `harness:project-knowledge` | 知识库建设与整理：结构与落点、内容写法、保鲜审计、todo 与 memory 载体；references 分结构、内容、审计三份。 |
| `harness:observation` | 自进化观测：对全局观测台账出维护视角报告（消费总览、死 skill、漏触发、过度触发、纠正密度），驱动 description 调优。 |
| `harness:self-improving` | 学习闭环：五类学习事件提取、落既有载体、稳定模式两类沉淀与效果回写。 |
| `harness:worktree-integration` | worktree 集成协议：派生、同步、合回、冲突解决与清理；按分支状态选快进或 merge，有台账不随意 rebase。 |

### 入口分工

| 入口 | 管什么 |
| --- | --- |
| `/harness:harness-init`、`/harness:project-new` | 冷启动建骨架与上下文 |
| `/harness:harness-update` | 机械漂移对账 |
| `/harness:component-optimize` | 组件与知识资产深度优化，含冗余、文风、自动化与触发 |
| `/harness:harness-optimize` | 读 component-optimize 报告或快速审计，确认后落地优化 |
| `/harness:knowledge` | 知识库诊断、整理与生命周期治理 |
| `/harness:self-improve` | 观测与交付过程 → 沉淀与 skill 优化 |

### agent

| agent | 作用 |
| --- | --- |
| `harness:scanner` | harness 资产盘点：扫常驻上下文、skills、commands、agents、docs 与集成面，产资产清单、成本榜与确定性检查 JSON。 |
| `harness:context-auditor` | 常驻上下文与配置面审查：查 AGENTS.md、rules、memory、hooks 与 settings 的重复、陈旧、路径噪音、墓碑句与断链。 |
| `harness:knowledge-auditor` | 知识库与文档面审查：查 docs 结构、入链可达、孤儿文档、死链、文头三键、墓碑句与保鲜。 |
| `harness:knowledge-author` | 知识文档只读起草与重写：按深度契约与域方法论取证，产出草稿、diff 或只列发现，交主会话落盘。 |
| `harness:gate-reviewer` | 高风险知识载体独立盲审：`omitClaudeMd: true` 且只读，按五道门核查知识该留项目还是进插件库。 |
| `harness:component-reviewer` | 项目组件评审员：只读评审 skill、command、agent、hook、rules，出 scorecard 与返工清单。 |
| `harness:trigger-reviewer` | 触发链路审查员：只读判断 description 是否抢位、调用链是否断开、观测台账是否显示漏触发或过度触发。 |

### hook

| 组件 | 作用 |
| --- | --- |
| 过期 `.gitkeep` 清理 | SessionStart 清理已有文档目录的残留占位。 |
| 环境体检 | SessionStart 体检二进制、机器私有载体与 `.gitignore`，全绿静默。 |
| 记忆保鲜 | SessionStart 检查 MEMORY 断链、孤儿与 frontmatter，有漂移提示 update。 |

### scripts

- `scripts/git-gate.sh`：项目 git 门禁装配器（pre-push 同步检查 + 项目级 git config 三件套）。
- `scripts/pre-push`：push 前同步检查 canonical，`.githooks/pre-push` 为其逐字拷贝。
- `scripts/`：`scan.py` / `validate.py` / `templates.py` / `install-git-hooks.py` / `architecture-scan.py`。
- `assets/scripts/`：Gate1 转发与署名、溯源脚本模板（`check-ai-signature.sh` / `commit-gate.sh` / `provenance.mjs`）。
- `assets/templates/`：初始化复制到项目的骨架模板（AGENTS.md / project-workspace / project.example.yaml / known-bad-patterns / githooks），由 `templates.py` 读取。

## 入口分工

- `harness:harness-update` 管已初始化项目演进后的机械漂移，免费高频，直接回写。
- `harness:harness-optimize` 读 component-optimize 报告或快速审计，确认后落地；建议先跑 component-optimize。
- 冷启动初始化归 `harness:project-new`；知识库治理统一走 `harness:knowledge`；补测入口 `/autotest:gaps` 在 autotest 插件。
- 成熟度评估与提升走 `ainmm:ainmm-guide`，本插件不重复承载模型。

## 配置

- 观测采集开关在 `observability` 插件的 `userConfig`（`AINMM_OBS_*`）；本插件只消费全局台账与出报告。
- 项目配置统一读 `project.yaml` 的 `nexusops.*` 分节（规则豁免、knowledge、refactor、autotest_loop、version、code_review_graph 等），机器私有值放 `project.local.yaml`；schema 以项目根 `project.example.yaml` 为准。
- 报告落 `.claude/reports/harness/`；项目日志落 `.claude/logs/<来源>/`；观测台账在全局 `~/.nexusops/observation/`，不进 git。

## 依赖

- `nexusops-plugins`（规则引擎与配置解析，Node ≥24）
- `nexusops-knowledge`（docs new / check / drift / freshness / audit）
- `nexusops-observability`（report；采集端在 `observability` 插件）
- `nexusops-insight`（harness 载体卫生扫描、环境体检）

## 版本基线

- skill 来源字段需 v2.1.299+，旧版记 `-`；`onFailure` 兜底字段需 v2.1.295+。
- 其余组件（command、skill、settings hook）无版本基线要求；报告依赖团队 CLI（Node），事件 hook 在 Windows 上需 Git Bash。
