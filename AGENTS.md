# AGENTS.md

> 本文件只放地图与入口：项目是什么、东西在哪、怎么跑、去哪查细则。操作步骤、机制口径、红线反例在各自单一出处维护，本文件不复述。

本文件是本仓库**唯一项目指令真相源**（AGENTS.md 开放标准：Codex CLI / Cursor 等跨工具直读；Claude Code ≥v2.1.277 无 CLAUDE.md 时自动直读）。本仓库产物是 Claude Code 插件——目录结构、清单路径、生效机制均以 Claude Code 为准。

## 这是什么仓库

NexusOps 团队的 **Claude Code 插件 marketplace**（参考阿里端到端交付 2.0 体系）。**不是应用代码库**——没有应用 build/部署流水线，产物是 Claude Code 插件（hook / skill / agent / command）；本仓自身的 lint / 格式化走 L2 工具链（见「本仓库开发任务」）。

- **改插件 → push → 重启 Claude Code 才生效**（marketplace 缓存不自动刷新）。
- 默认分支 `master`；开发在 `dev`，开发完合 `master`，**两个分支都要 push**（消费方默认跟 `dev`，`master` 是稳定版）。
- 仓库托管在阿里云 codeup 私库（`git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git`）。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单：所有插件注册在这
├── .claude/rules/*.md                 # 本仓库硬约束（会话自动加载；单文件目标 ≤150 行）
├── .claude/pitfalls/*.md              # 完整反例/判例（按需读，不自动加载）
├── plugins/<plugin-name>/             # 每插件一个子目录
│   ├── .claude-plugin/plugin.json     # 插件清单
│   └── hooks/ 或 skills/              # 插件组件
├── docs/                              # 项目知识库（见 docs/README.md 知识地图）
├── MEMORY.md                          # 记忆索引（正文 .claude/memory/，本地不入库）
├── scripts/                           # 本仓开发入口：setup / test / verify / release / update-plugins
└── .githooks/                         # 提交硬门：pre-commit / commit-msg / post-commit
```

- `docs/` 根其余子目录（superpowers / ui-ux-pro-max / vercel-*）是第三方源码参考，gitignore 排除；`docs/references/claude-plugins-official/`、`docs/references/cursor-plugins-official/` 同为本地参考。
- `.claude/plans/`、`.claude/todo/` 是 gitignore 过程产物，禁入库；todo 文件名 `YYYYMMDD-<kebab-slug>.md`。
- git hooks 装机（clone 后一次）：`bash scripts/setup.sh`（`npm install` + `core.hooksPath .githooks` + 环境体检）。

## 本地记忆

- 索引 `MEMORY.md` + 正文 `.claude/memory/`，均 gitignore——本地个人工作记忆，不入库、不团队共享；一条一事实，过时即删。
- 团队级知识不进记忆：落 `docs/` 或 `.claude/rules/` / `.claude/pitfalls/`。

## 架构：三层设计

- **基础设施（hook 型）**：事件驱动、无需语义理解。`code-review-graph`（提交即增量更新图谱 + mod 新鲜度守护 + `/crg` 面板）；`guardian`（失败循环哨兵 + 文件预算守卫 + 会话自交接 + hook 观测日志）。
- **原子能力插件（skill 型）**：每种能力一个插件（agent + 方法论 skill + reference），独立可调。栈专项 java / react / vue / web / autotest / performance / jacoco；通用 code-review / tdd / product-design / architecture / diagramming / ainmm / knowledge。
- **敏捷交付入口（`agile-dev`）**：入口 command 编排调度角色 agent 或主会话直做，阶段门控、产物落盘；观测反哺交 `ainmm:ainmm-observation`。

插件全表与一句话说明见根 README；形态判据见 `docs/domain/plugin-forms-and-visibility.md`。

## 插件形态与选型

| 形态 | 用途 | 结构 |
| --- | --- | --- |
| hook 型 | 事件驱动自动跑 | `hooks/hooks.json` + `hooks/scripts/*.sh` |
| mod 型 | 进程内事件 hook + 界面（Claude Code v2.1.287+） | `modules` + `hooks/register.ts` + `tests/*.test.ts` |
| command 型 | 手动入口，用户 `/插件:名` 触发 | `commands/<name>.md` |
| skill 型 | 主动调用、模型语义加载 / 可被流程程序化调用 | `skills/<name>/SKILL.md` + `references/` |
| CLI 型 | 工具/服务读写：skill 直调标准 CLI，不写包装脚本、不注册常驻 MCP | `skills/<name>/SKILL.md`（+ 可选 `references/`） |
| agent | 入口编排内聚合执行者 | `agents/*.md` |

- 手动入口一律 command 形态（仅 `/插件:名` 手动触发）：agile-dev design/ui/director/quick · project new · ainmm update/eval · autotest gaps · knowledge organize/audit/curate · CRG setup/doctor · security pentest/audit。
- command 不能被模型自动或经 Skill 工具程序化调用；需要被 agent/流程加载的方法论与模块仍用 skill。
- 结构细节、Windows / ZCode 兼容、收录与失败静默见 [`plugin-authoring.md`](.claude/rules/plugin-authoring.md)。

## Skill 设计三原则（全局，写/改任何 SKILL.md 与 references 时遵守）

上下文窗口是公共资源，skill 被触发后全文读入模型上下文。判据细则与机检见 `plugin-dev:skill-design`、`plugin-dev:skill-judge`、`plugin-dev:skill-refine`（审查手术）与 [`docs/sop/skill-review-sop.md`](docs/sop/skill-review-sop.md)（本仓接线）。

- **简洁至上（Token 成本意识）**：只写 AI 不知道的程序性知识（特定业务流程、内部接口规范、团队裁定、真踩坑），默认假设底层大模型已经足够聪明——公共库 API 用法与收益、教科书因果、标准操作教程、可推导的解释一律不写。
- **自由度匹配**：按任务的脆弱性与可变性定约束级别。高风险、易错操作（DB 迁移、发版、凭据、并发防护）给精确脚本与极少参数（低自由度）；启发式任务（代码评审、设计、文案）给大方向、信任模型推理（高自由度）。
- **单职责**：一个 skill 只解决一类问题。职责越聚焦，触发条件越精准，上下文占用越紧凑，输出质量越可控；一 skill 扛多类不相关职责时拆分或聚焦。

内容手术纪律：语义性修改（删节、改写、结构重组）必须逐文件 Read 后逐处 Edit 人工判断，禁脚本批量替换；阈值、裁定、命令、落点、引用不可变。

## agile-dev 交付入口

| 入口 | 做什么 | 详情 |
| --- | --- | --- |
| `/agile-dev:design` | 主会话当 PO：分头脑暴需规 → 汇总定稿 → 独立产品评审门 → 需规落库 | `commands/design.md` |
| `/agile-dev:ui` | 主会话当设计负责人：bootstrap 设计上下文 → 设计规格 → 独立评审 | `commands/ui.md` |
| `/agile-dev:director` | 主会话当总监，唯一技术链入口：路由 → 注册 → 技术 spec → 测试设计门 → 分批编码 → 评审门 → 最小提交 → 部署 → 验收 | `commands/director.md` |
| `/agile-dev:quick` | 小改动主会话直做：架构 → 实现 → 测试 → 文档同步 → 独立审查 → 最小提交 | `commands/quick.md` |

编排模型与关键设计：

- 入口 command 是「包工头」——主会话调 Agent 工具调度角色 agent，阶段门控、产物落盘；**不用 workflow 脚本**（按复杂度动态调度、门控失败当场返工）。
- 审查/质检 agent（product-reviewer / architect / code-reviewer / qa-designer）**不调 Write**（`disallowedTools` 工具层硬约束），返回内容、主会话统一落盘。
- 需规与技术 spec 落项目文档库（`docs/requirements/...`、`docs/spec/epic-<kebab>/feature-<kebab>/`）；过程产物落 `.claude/specs/<specId>/`；交付工作空间 `.claude/delivery/<交付 id>/`。
- 文档落点由各 agent 读本文件「仓库布局」段与项目 `AGENTS.md` 推断；`/project:new` 敏捷需求流形态产物是交接点。

## 本仓库开发任务

| 任务 | 入口 |
| --- | --- |
| 首次装机 | `bash scripts/setup.sh` |
| lint / 格式化 | `bash scripts/self-lint.sh`（eslint → prettier --check → ruff check+format → md-format --check） |
| 全量总检 | `bash scripts/verify.sh`（一致性 + 测试 + 脚本语法/跨平台扫描 + 官方插件校验） |
| 测试 | `bash scripts/test.sh`（Node hook/mod + Python 脚本；`--node` / `--python` 分开跑） |
| 本机插件刷新 | `bash scripts/update-plugins.sh`（逐 scope `claude plugin update`；`--current` / `--dry-run`） |
| 清单校验 | `python3 scripts/manifest-check.py`、`claude plugin validate plugins/<name>` |
| SKILL.md 质量机检（四律/跨文件重复/措辞） | `plugins/plugin-dev/scripts/` 三脚本：prose-style-check（排版四律）/ skill-dup-check（SKILL.md ↔ references 重复）/ skill-vocab-check（description 硬门 + 讨论语汇）；默认全量扫自研插件，可传 SKILL.md 或目录；判据见 known-bad-patterns 二十/二十五/八·十八 |
| 发版 | `bash scripts/release.sh --patch\|--minor\|--major <插件...> --message "<提交信息>"` |

- 质量工具（crapper / dryer / mutator）装 `~/.nexusops/tools`，日志在 `~/.nexusops/logs`。
- 第三方收录插件整目录不检（内容禁改）；收录插件的脚本原样保留。
- 提交前总检与规则版本门槛见 `.claude/rules/plugin-development.md` 的 Checklist。

### 工作树隔离（未提交改动与本任务文件重叠时）

- **开工前查重叠**：`git diff --cached --name-only` + `git diff --name-only` 取未提交文件，与本任务计划改动的文件求交集；未跟踪文件不算。无交集照常在主工作区做。
- **有交集 → 隔离作业**：从当前分支最新本地提交派生 worktree，分支名 `wt/<slug>`。
  - Claude Code 用 EnterWorktree（项目 `.claude/settings.json` 设 `"worktree": { "baseRef": "head" }`）；其他工具用 `git worktree add <路径> -b wt/<slug>`。
  - 改动、验证、提交都在工作树分支完成；主工作区的未提交改动不 `git add`、不提交、不覆盖。
  - 已在隔离工作树内开工则不套娃；工作树基线与当前分支不符时停下重取。
- **收尾**：工作树分支提交后确认干净（有残留停下清点，不 `--force`）→ 本会话用 EnterWorktree 建的，调 `ExitWorktree`（未合并先 `keep`，已合并且干净才 `remove`——`remove` 会连分支一起删）；手工 worktree 用 `git worktree remove <路径>` 保留分支。
  - 能立即合回就 `git merge --no-ff wt/<slug>`；被挡或稍后合 → 在 `.claude/todo/<日期>-merge-pending.md` 记一行（分支 / 目标分支 / 合并命令 / 日期），合并后删行并 `git branch -d wt/<slug>`。
  - 开工先扫 `.claude/todo/*-merge-pending.md` 与 `git branch --list 'wt/*'`；冲突停下报告，不擅自 stash、不覆盖未提交改动。
- **提交点兜底**：忘隔离也不至于污染入库——pre-commit 的跨会话污染拦截会把「其他会话改过、当前会话提交」的暂存文件拦下（细则与放行条件见 [`.claude/rules/plugin-development.md`](.claude/rules/plugin-development.md) 提交规范）。

## 发版与提交

- 发版同步、提交前检查、凭据扫描、署名与重启纪律见 `.claude/rules/plugin-development.md` 的「提交规范」与 Checklist；本段只记本仓特有事实。
- `marketplace.json` 每个插件带 `version`，只有 version 变了消费方 `/plugin marketplace update` 才收得到更新。
- 单提交发版：`git add` 内容后跑 `scripts/release.sh`（自动 bump / 同步 marketplace / 生成 CHANGELOG 并 amend）；`CHANGELOG.md` 不手写。
- 全量/里程碑升版只覆盖自研插件；收录插件版本跟上游走。
- 本地即时调试：`~/.claude/settings.json` 的 `extraKnownMarketplaces` 临时改 `file` 源指向本仓 `marketplace.json`，不用 push 即生效。

## 上下文分层

- 本文件是**地图**：只写布局、入口、不可推导的事实；机制约束在 `.claude/rules/`，判例在 `.claude/pitfalls/`，why 与长尾在 `docs/`。
- 同一事实在同一加载域只留一份；AGENTS 与 rules 之间只写指针，不复述条文。
- 执行 skill 的项目规范只写 canonical 条件句，不抄条目、不描述加载过程。
- 完整判据（加载域、投影声明、条件加载、验收四测）见 `ainmm:ainmm-norms` 的 `references/context-layering.md`；本仓应用说明见 [`docs/domain/content-carriers.md`](docs/domain/content-carriers.md)。

## 必须遵守的规则（索引）

> 硬约束在 `.claude/rules/`——Claude Code 会话自动加载；标注 `paths` 的文件在命中对应文件时加载。其他工具按本索引按需读。

| 规则文件 | 管什么 |
| --- | --- |
| `.claude/rules/plugin-development.md` | 清单同步、安装与生效、提交与发版、提交红线 |
| `.claude/rules/plugin-authoring.md` | 插件形态、跨工具兼容、第三方收录、失败静默（按 `plugins/**` 加载） |
| `.claude/rules/plugin-config.md` | 配置载体与解析责任（`project.yaml` / `project.local.yaml` / 示例模板） |
| `.claude/rules/script-conventions.md` | 脚本语言选型与跨平台（按脚本路径加载） |
| `.claude/rules/artifact-locations.md` | 报告、日志、交接、工作空间与工具原生目录落点 |
| `.claude/rules/known-bad-patterns.md` | 插件编写反模式红线层；完整判例在 `.claude/pitfalls/` |
| `.claude/rules/decision-hygiene.md` | 决策档案（ADR）的保鲜、准入与删除纪律 |

Hook 专属反模式（H01–H29）在 `.claude/pitfalls/hooks-pitfalls.md`（按需读）。

## 代码访问

理解/查找本仓库或其他已注册仓库的代码，优先用 CRG MCP 工具（`mcp__code-review-graph__*`），显式传 `repo_root`；MCP 未接入时用 `code-review-graph` CLI（`query` / `impact` / `search` / `flows` 等）读同一个图谱。`repo_root` 取值见项目 `.claude/code-review-graph.yaml` 与 `project.local.yaml`。详见全局 `~/.claude/CLAUDE.md`。
