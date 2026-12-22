# better-project —— 团队工程标准落地

## 安装

```bash
/plugin install better-project@nexusops-plugins --scope project
```

本插件把团队已经确定的工程标准应用到具体项目：项目初始化、存量迁移、技术栈脚手架、项目上下文与 Harness 统一治理、验证门禁、知识库治理、观测报告与经验沉淀。插件产品架构、Manifest、依赖与发布归 `better-plugin`；插件级 Harness 架构与组件专业规范归 `better-harness`，成熟度模型在 `ainmm`，观测采集在 `observability`。

## 组件清单

### 入口 command

| 入口 | 作用 |
| --- | --- |
| `/better-project:project-new` | 项目初始化：新项目落工程骨架并建上下文，已有项目只建上下文。 |
| `/better-project:project-init` | 已有项目标准初始化：扫现状、按装配决策生成 AGENTS.md / docs / MEMORY / 机制 rules / project-workspace，装验证门禁。 |
| `/better-project:project-sync` | 团队标准增量同步：memory、rules、docs、AGENTS.md、项目 skills/commands/agents、运维脚本、观测台账的漂移对账。 |
| `/better-project:project-migrate` | 存量项目工程标准对账与迁移：按 project-scaffold 标准扫现状、补缺、做版本漂移迁移、冒烟复验。 |
| `/better-project:knowledge` | 知识库治理：audit 诊断、organize 整理、curate 生命周期，按模式执行。 |
| `/better-project:self-improve` | 经验沉淀与 skill 优化：基于观测台账与交付过程文件，找可复用经验、失败模式与 skill 缺口。 |

### skill

| skill | 作用 |
| --- | --- |
| `better-project:project-context` | 项目上下文与 Harness 统一治理：上下文架构、Rules、项目组件治理、载体分工、项目级审计、重构与运行时验证。 |
| `better-project:project-scaffold` | 项目骨架标准方法论：部件、栈与版本基线、落骨架、冒烟、质量度量、git 门禁、对账；各栈标准在 references/<stack>.md。 |
| `better-project:version-management` | 版本管理方法论（选装，禁自动加载）：SemVer、提交规范、功能点变更记录、发版与版本门禁；开关在 `project.yaml` 的 `nexusops.version.enabled`。 |
| `better-project:project-knowledge` | 知识库建设与整理：结构与落点、内容写法、保鲜审计、todo 与 memory 载体；references 分结构、内容、审计三份。 |
| `better-project:observation` | 自进化观测：对全局观测台账出维护视角报告（消费总览、死 skill、漏触发、过度触发、纠正密度），驱动 description 调优。 |
| `better-project:self-improving` | 学习闭环：五类学习事件提取、落既有载体、稳定模式两类沉淀与效果回写。 |
| `better-project:worktree-integration` | worktree 集成协议：派生、同步、合回、冲突解决与清理；按分支状态选快进或 merge，有台账不随意 rebase。 |

### agent

| agent | 作用 |
| --- | --- |
| `better-project:scanner` | 项目 harness 资产盘点：扫常驻上下文、skills、commands、agents、docs 与集成面，产资产清单、成本榜与确定性检查 JSON。 |
| `better-project:context-auditor` | 常驻上下文与配置面审查：查 AGENTS.md、rules、memory、hooks 与 settings 的重复、陈旧、路径噪音、墓碑句与断链。 |
| `better-project:knowledge-auditor` | 知识库与文档面审查：查 docs 结构、入链可达、孤儿文档、死链、文头三键、墓碑句与保鲜。 |
| `better-project:knowledge-author` | 知识文档只读起草与重写：按深度契约与域方法论取证，产出草稿、diff 或只列发现，交主会话落盘。 |
| `better-project:gate-reviewer` | 高风险知识载体独立盲审：`omitClaudeMd: true` 且只读，按五道门核查知识该留项目还是进插件库。 |
| `better-project:trigger-reviewer` | 触发链路审查员：只读判断 description 是否抢位、调用链是否断开、观测台账是否显示漏触发或过度触发。 |

### hook

| 组件 | 作用 |
| --- | --- |
| 过期 `.gitkeep` 清理 | SessionStart 清理已有文档目录的残留占位。 |
| 环境体检 | SessionStart 体检二进制、机器私有载体与 `.gitignore`，全绿静默。 |
| 记忆保鲜 | SessionStart 检查 MEMORY 断链、孤儿与 frontmatter，有漂移提示 project-sync。 |

### scripts

- `scripts/git-gate.sh`：项目 git 门禁装配器（pre-push 同步检查 + 项目级 git config 三件套）。
- `scripts/pre-push`：push 前同步检查 canonical，`.githooks/pre-push` 为其逐字拷贝。
- `scripts/`：`scan.py` / `validate.py` / `templates.py` / `install-git-hooks.py` / `architecture-scan.py`。
- `assets/scripts/`：Gate1 转发与署名、溯源脚本模板（`check-ai-signature.sh` / `commit-gate.sh` / `provenance.mjs`）。
- `assets/templates/`：初始化复制到项目的骨架模板（AGENTS.md / project-workspace / project.example.yaml / known-bad-patterns / githooks），由 `templates.py` 读取。

## 入口与能力边界

| 入口 / 能力 | 负责的结果 | 边界 |
| --- | --- | --- |
| `/better-project:project-new` | 新项目一步落工程骨架并建 AI 上下文；已有项目只建上下文 | 冷启动总入口，内部调用 project-init 流程；不写业务代码 |
| `/better-project:project-init` | 已有项目的标准初始化：扫现状、装配决策、生成 AGENTS.md / docs / MEMORY / 机制 rules / project-workspace，装验证门禁 | 只建上下文与门禁，不搭工程骨架；可单独 `/` 调用 |
| `/better-project:project-sync` | 已初始化项目演进后的机械漂移对账与增量回写 | 免费高频、直接回写；不做内容深度重写与一次性大迁移 |
| `/better-project:project-migrate` | 存量项目按 project-scaffold 标准做一次性对账与迁移：补配置、迁工具链、冒烟复验 | 不做日常增量漂移对账 |
| `/better-project:knowledge` | 项目知识库的落点、写法、保鲜与生命周期治理：audit / organize / curate | 管 docs 长期知识；不负责从交付过程提炼学习事件 |
| `better-project:observation`（观测报告） | 消费全局观测台账出维护视角报告：消费总览、死 skill、漏触发、过度触发、纠正密度 | 只读分析台账并出报告，不改知识、不改 skill |
| `/better-project:self-improve` + `better-project:self-improving` | 按时间窗消费观测台账与交付过程文件，提取学习事件、路由落点、沉淀并优化 skill | 不止出报告，还要沉淀与改 skill；项目知识库的结构治理仍归 knowledge |

- `better-project:project-sync` 管已初始化项目演进后的机械漂移，免费高频，直接回写。
- 补测入口 `/autotest:gaps` 在 autotest 插件。
- 组件质量评审、Harness 架构审查与优化归 `better-harness`：`/better-harness:harness-audit` 与 `/better-harness:harness-optimize`。
- 插件产品架构、Manifest、依赖、Bundle、Marketplace 与发布规范归 `better-plugin`；本插件只在需要时引用其规范，不复制插件产品知识，也不因此声明强制依赖。
- 成熟度评估与提升走 `ainmm:ainmm-guide`，本插件不重复承载模型。

## 配置

- 观测采集开关在 `observability` 插件的 `userConfig`（`AINMM_OBS_*`）；本插件只消费全局台账与出报告。
- 项目配置统一读 `project.yaml` 的 `nexusops.*` 分节（规则豁免、knowledge、refactor、autotest_loop、version 等），机器私有值放 `project.local.yaml`；schema 以项目根 `project.example.yaml` 为准。
- 报告统一归档在 `.claude/reports/` 下，本插件落 `.claude/reports/better-project/`（按能力再分子目录，如 `observation/`、`knowledge/`）；`better-harness` 审计报告落 `.claude/reports/` 根；同名报告不覆盖，历史报告保留不迁移。项目日志落 `.claude/logs/<来源>/`；观测台账在全局 `~/.nexusops/observation/`，不进 git。

## 依赖

- `nexusops-plugins`（规则引擎与配置解析，Node ≥24）
- `nexusops-knowledge`（docs new / check / drift / freshness / audit）
- `nexusops-observability`（report；采集端在 `observability` 插件）
- `nexusops-insight`（harness 载体卫生扫描、环境体检）

## 规范来源

- 项目上下文与项目级 Harness 的目标形态、载体分工与协作契约：`better-project:project-context`。
- 组件质量评审口径与评分：`better-harness:better-harness` 的组件评审方法。
- 组件设计规范：`better-harness:better-skill`、`better-harness:better-agent`、`better-harness:better-hook`。

## 版本基线

- skill 来源字段需 v2.1.299+，旧版记 `-`；`onFailure` 兜底字段需 v2.1.295+。
- 其余组件（command、skill、settings hook）无版本基线要求；报告依赖团队 CLI（Node），事件 hook 在 Windows 上需 Git Bash。
