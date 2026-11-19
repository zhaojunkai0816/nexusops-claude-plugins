# AGENTS.md

本文件是本仓库**唯一项目指令真相源**（AGENTS.md 开放标准：Codex CLI / Cursor 等跨工具直读；Claude Code ≥v2.1.277 无 CLAUDE.md 时自动直读——不再维护 CLAUDE.md，裁定 2026-10-21 见 `docs/decisions/adr-20261117-project-instructions-and-modules.md`）。**注意：本仓库产物是 Claude Code 插件**——目录结构、清单路径、生效机制均以 Claude Code 为准，本文所有路径为真实路径。

## 这是什么仓库

NexusOps 团队的 **Claude Code 插件 marketplace**（参考阿里端到端交付 2.0 体系）。**不是应用代码库**——没有应用 build/部署流水线，产物是 Claude Code 插件（hook / skill / agent / command）；本仓自身的 lint / 格式化走 L2 工具链（eslint + prettier + ruff，见「本仓库开发任务」）。

- **改插件 → push → 重启 Claude Code 才生效**（marketplace 缓存不自动刷新）。
- 默认分支 `master`；开发在 `dev` 分支，开发完合 `master`，**两个分支都要 push**（消费方默认跟 `dev`，`master` 是稳定版）。
- 仓库托管在阿里云 codeup 私库（`git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git`）。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单：所有插件注册在这
├── .claude/rules/*.md                 # 本仓库硬约束（会话自动加载，见下；单文件目标 ≤150 行）
├── .claude/pitfalls/*.md              # 完整反例/判例（按需读，不自动加载；rules 只留红线 + 索引）
├── plugins/<plugin-name>/             # 每插件一个子目录
│   ├── .claude-plugin/plugin.json     # 插件清单
│   └── hooks/ 或 skills/              # 插件组件
├── docs/                              # 项目知识库（详见 docs/README.md 知识地图）：domain 概念 · decisions 设计裁定 ADR · references 参考资料（含 vendor claude/ 官方文档、claude-plugins-official/ 官方插件参考）· topics 主题 · troubleshooting 排错
├── MEMORY.md                          # 记忆索引（正文 .claude/memory/，过时即删——见 rules 保鲜规范）
└── .githooks/                         # 本仓提交硬门：pre-commit（commit / signature / security-credential 规则组 + repo-lint）+ commit-msg（signature-ai-trailer 等 AI 署名规则）
```

- `docs/` 根其余子目录（superpowers / ui-ux-pro-max / ui-ux-pro-max-skill / vercel-*）是**第三方源码参考，gitignore 排除**，本地查阅、不进 git；`docs/references/claude-plugins-official/`、`docs/references/cursor-plugins-official/` 同为 gitignore 本地参考。
- `.claude/plans/`、`.claude/todo/` 记录插件开发计划/待办（gitignore 过程产物，禁入库——`commit-artifact-process` / `repo-process-artifact`；todo 文件名 `YYYYMMDD-<kebab-slug>.md`）。
- git hooks 装机（clone 后一次）：`git config core.hooksPath .githooks` + 仓库根 `npm install`（devDeps：eslint / prettier 等）——工具缺失硬拦提交并给装机指引（见 `PREREQUISITES.md`）。

## 架构：三层设计（对应端到端交付 2.0）

- **基础设施（hook 型）**：事件驱动、无需语义理解。
  - `code-review-graph`：
    - git post-commit hook 提交即增量更新图谱。
    - **mod 图谱新鲜度守护**：周期/git 操作后检测落后自动追平 + 常驻状态行健康常亮 + `/crg` 侧栏面板实时看多仓图谱状态。
    - `:setup` / `:doctor` 入口 command（手动触发）。
    - **使用手册 skill** `code-review-graph:code-review-graph`——30 个 MCP 工具 / CLI 查询/六大工作流/接入自理/FAQ，agent 查图谱的方法论真相源。
  - `guardian`（过程守卫：失败循环哨兵 PostToolUseFailure 同签名连败提醒 + 文件预算守卫 PreToolUse 超范围 deny/提醒 + hook 观测日志 `.claude/logs/hook`——各适配器决策流水与异常留痕，6 个存量适配器已接入 + `/guardian:status` 看板；压缩后 SessionStart 重注入守卫状态；裁定见 ADR-20261117）。
- **原子能力插件（skill 型）**：每种能力一个插件（agent + 方法论 skill + reference），独立可调。
  - java / react / vue / web：web 是跨框架前端公共层，含组件/单测方法论 + 前端性能量化验证。
  - autotest：pytest 接口 + playwright UI + 补测闭环 + 覆盖率 CLI 三合一整合。
  - performance：跨栈通用，k6 负载 + 判定与基线；前端指标归 web，栈专项取证分布在各栈插件。
  - code-review / tdd / product-design。
  - jacoco：覆盖率采集专项。
  - architecture：证据驱动架构理解/建模/评审/演进 + C4 语义。
  - diagramming：通用图格式选型/布局/落盘交付，architecture 依赖它出图。
  - ainmm。
  - agent 只引用项目本地 rules、不自带规则内容；通用方法论进 skill 的 references/。
- **敏捷交付入口（`agile-dev`）**：入口 command 编排（design/ui/director/quick，均手动触发；技术链由 director 编排；quick 为主会话直做小改动）调度角色 agent 或主会话直做，阶段门控、产物落盘；观测反哺交 `ainmm:ainmm-observation`（不重复造 loop 飞轮）。

## 插件形态与选型

| 形态 | 用途 | 结构 |
| --- | --- | --- |
| hook 型 | 事件驱动自动跑（发通知、跑 CRG 更新、lint 级模式匹配） | `hooks/hooks.json` + `hooks/scripts/*.sh` |
| mod 型 | 进程内事件 hook：界面呈现/交互确认/skill 展开遥测等现有形态做不到的（Claude Code v2.1.287+，重、按需选） | `hooks/hooks.json` 的 `modules` + `hooks/register.ts` + `tests/*.test.ts` |
| command 型 | 手动入口：用户 `/插件:名` 触发、Claude 不自动调（调用简单，手动入口首选） | `commands/<name>.md` |
| skill 型 | 主动调用、模型语义加载/可被流程程序化调用 | `skills/<name>/SKILL.md` + `references/` |
| CLI 型 | 工具/服务读写能力：skill 指令直接调标准 CLI（`mysql`/`docker`/`curl`/`antd`/`chrome-devtools`），不写包装脚本、不注册常驻 MCP；skill 开头 `command -v <tool>` 前置检查，缺失按 `PREREQUISITES.md` 引导安装 | `skills/<name>/SKILL.md`（+ 可选 `references/`） |
| agent | 入口编排内聚合执行者 | `agents/*.md` |

> 手动入口一律 command 形态（`commands/<name>.md`，仅 `/插件:名` 手动触发）：agile-dev design/ui/director/quick · ainmm initialize/update/clean/reorg/autotest/eval · CRG setup/doctor · security pentest/audit。

> command 不能被模型自动或经 Skill 工具程序化调用——需要被 agent/流程加载的方法论与模块仍用 skill（ainmm-knowledge / ainmm-versioning / stack-loading-map / pentest-method / red-pentest）。

- **SKILL.md frontmatter**：`name` / `description`（三人称 + 强触发短语「当用户要…/或提到…」）/ `argument-hint` / `allowed-tools`。
- **command frontmatter**：`description` / `argument-hint` / `allowed-tools`（文件名即命令名，无 `name`；command 本身仅 `/` 手动触发，无需 `disable-model-invocation`）。
- 方法论/规范类 skill 设 `user-invocable: false`（藏 `/` 菜单、Claude 相关时自动加载）；实操动作类留默认可 `/` 调。**禁自动加载的 skill**（非全员模块如 ainmm-knowledge / ainmm-versioning）只设 `disable-model-invocation: true`、**不设** `user-invocable: false`——用户 `/` 可显式调、Claude 不自动加载。
- **交付链用入口 command 编排，不用 workflow 脚本**（本仓库已放弃 workflow 形态）：线性链路主会话调 Agent 工具调度 agent，比确定性 workflow 灵活——按复杂度动态调度、门控失败当场返工/问用户。

## agile-dev 交付入口

design/ui/director/quick 四个入口，是本仓库最复杂的一块，读多文件才懂。

### design

`/agile-dev:design <需求> [--pms N]` 入口在 `commands/design.md`（主会话当 PO）：调度 product-manager 分头脑暴写需求方案、汇总去重/择优定稿，过 product-reviewer **独立产品评审门**（质量五维含业务规则四查 + 规范质检），产定稿需规（epic-feature-story 三层）落项目文档库。

### ui

`/agile-dev:ui <页面/组件/流程>` 入口在 `commands/ui.md`（主会话当设计负责人）：

- 默认先 bootstrap 设计上下文——加载 `impeccable:impeccable`，缺 `PRODUCT.md` 跑 `init`（产品访谈）、缺 `DESIGN.md` 且已有 UI 跑 `document`（从现有代码提取视觉系统）。
- 再调度 uiux-designer 产出可落地设计规格（视觉母题/交互面清单/线框布局/令牌与组件规格/浮层确认/响应式/状态/文案/a11y），重设计时用 `critique`/`audit` 取证。
- 有设计稿/截图时走 uiux-reviewer 独立评审并返工一轮。
- 不写代码、不定义业务需求。

### director

`/agile-dev:director <任务>` 入口在 `commands/director.md`（主会话当总监，**唯一技术链入口**——`skills/dev/` 已于 2026-11-05 退役并入，[ADR](docs/decisions/adr-20261117-entry-form.md)）：

- 判任务性质路由（产品链/技术链/单点/兜底）。
- 技术链 = 任务注册 → 前置校验（需规未过评审先调 product-reviewer 补审）→ architect 技术 spec → **测试设计门** → 前后端分批编码（每批跑 Gate）→ 两段式评审门 → **过门即最小提交** → devops-engineer 部署/健康 → qa-designer 验收。
- architect 技术 spec：story 交付设计每 story 必产；同 feature ≥2 story 共享非平凡设计时产 feature 基线 `_baseline.md`，目录 `docs/spec/epic-<kebab>/feature-<kebab>/` 镜像 requirements；全局架构篇缺失先按 ainmm:ainmm-knowledge 规约补产。
- **测试设计门**：触达 UI/E2E/BDD 验收面或含交互/状态流转/表单字段的 story，qa-designer 产 `.claude/specs/<specId>/test-design.md`，不落码；主会话跑 `nexusops-rules autotest ac` + 核三表无静默遗漏；不可验 AC / 未定义交互态上抛需求侧。命中业务规则/字段约束/状态机时同批产 `ac-examples.json` + runner 命令。纯后端 API/UNIT 类 story 不前置，记「不触发：覆盖率反推」。
- 两段式评审门：product-spec-reviewer 合规 → code-reviewer 质量；敏感路径八类单元过门后追加二次确认自审。
- **过门即最小提交**：临时实现须有 `debt-` 代码标记 + `docs/debt/` 台账行，无账按隐藏债返工。
- qa-designer 验收：有 test-design.md 则对照设计逐条核验 + Gate4；触发时跑 Gate6 样例变异；无则整体覆盖核对；验收定稿且 feature 触达 UI/E2E 时聚合业务链路覆盖矩阵落 feature 基线。
- **大批量任务（≥3 可独立交付单元或预估 ≥20 文件）必须拆细粒度单元、按优先级逐单元过门、每单元最小提交**——纪律见 `references/batch-splitting.md`（命中才读）。

### quick

`/agile-dev:quick <任务>` 入口在 `commands/quick.md`（主会话当执行者）：

- 小改动（约 ≤10 文件、单栈、无新接口契约/表结构）不派角色 agent，主会话按「架构 → 实现 → 测试」三节点直线执行。
- 架构只出 3–5 行轻量方案不产 spec；实现节点按 `skills/stack-loading-map/SKILL.md` 逐批加载栈 skill 并跑 Gate1-3。
- 收尾先做文档同步 / 决策与风险 / 知识沉淀 / 现场清理固定步骤，再派一次 `agile-dev:code-reviewer` 独立审查后最小提交（不 push）。
- 超判据/新契约/多模块 → 转 director；不跑产品链、product-spec-reviewer 合规门、qa-designer、devops。

### 编排模型与落盘

- **编排模型**：入口 command 是「包工头」——主会话调 Agent 工具调度 agile-dev 角色 agent，阶段门控、产物落盘。**不用 workflow 脚本**（线性链路用入口编排更灵活：按复杂度动态调度、门控失败当场返工/问用户）。quick 例外：它是主会话亲自执行的轻量链，不调度角色 agent（只派 code-reviewer 做独立审查）。
- **关键设计（防权限坑）**：审查/质检 agent（product-reviewer / architect / code-reviewer / qa-designer）**不调 Write**——只读约束落 `disallowedTools` 工具层（硬约束不靠提示词）；后台 agent 的 Write 权限提示无法交互确认会被拒，改为 agent **返回内容**、**主会话统一落盘**。dev 角色与 auto-tester（补测落码）直接改代码/测试码（其工具含 Edit/Write，与独立调用一致；遇权限被拒则改主会话落盘）。
- **product-reviewer / product-spec-reviewer / code-reviewer 是独立会话**——不共享上游上下文，只读传入内容 + skill 规则，做「局外人」判定（对抗确认偏差）。
- **落盘分两路**：
  - 需规（story）+ 技术 spec（架构师必产：分层落位/契约与模型引用/技术决策/分工；呈现详设按需附录）+ 架构知识产物（领域模型/契约设计期全文/数据模型知识文档 → 项目地图声明的归属载体，与 spec 同批落不排期）→ **项目文档库** `docs/requirements/...`、`docs/spec/epic-<kebab>/feature-<kebab>/story-*.md`（目录镜像 requirements、禁平铺）+ feature 基线 `_baseline.md`（只装指针与跨 story 稳定结构，禁字段级镜像）等。
    - 上述是需求资产，跟 repo 走；spec 文件名与 story 同语义标识、不跟 `<域>-<NNN>` ID；spec 是合规门对照基准；知识文档文件名内容语义禁里程碑标签。
  - 过程产物（tasks/review/test-design/test）→ **工作空间** `.claude/specs/<specId>/`（技术 spec 不在工作空间——升文档库）
  - 文档库落点由 agent 读根 **`AGENTS.md`「目录结构」段「文档落点」约定**推断——这是 ainmm 插件与 agile-dev 编排入口的协作交接点（`/ainmm:initialize` 敏捷需求流形态产物，真相源唯一不产 rules 薄索引；存量 `.claude/rules/docs-convention.md` 兼容读取；未勾需求流组的项目不跑需求流）。

## 本仓库开发任务（无应用 build；lint 走 L2 工具链）

- **本仓 lint / 格式化（L2 工具链）**：
  - 仓库根 `npm install` 后跑 `bash scripts/self-lint.sh`（或 `npm run lint`）——eslint（`plugins/**/*.mjs`，recommended + jsdoc 导出函数注释门）→ prettier --check → `uvx ruff@0.17.5 check` + `ruff format --check`（E/F + pydocstyle D，口径同 `python:python-quality-gates` 的消费项目基线）。
  - 格式差异跑 `npm run format` 与 `uvx ruff@0.17.5 format .`。
  - 第三方收录插件整目录不检（内容禁改）。
  - pre-commit 已挂该硬门。
- **校验清单 JSON**：`python3 -m json.tool plugins/<name>/.claude-plugin/plugin.json`（同 `marketplace.json`、`hooks/hooks.json`）。
- **质量工具与日志**：crapper / dryer / mutator 默认装 `~/.nexusops/tools`（`nexusops-rules metrics install` 自动装，已装跳过）；安装/运行日志在 `~/.nexusops/logs`（`nexusops-rules logs clean` 清理，默认保留 30 天）。
- **插件校验（官方 CLI）**：`claude plugin validate plugins/<name>`——manifest schema、组件路径存在/逃逸、严格对象未知键、保留名、hooks 变量引号全查，与自研 `manifest-check.py`（逐字一致/僵尸注册）互补；mod 型另跑 `claude plugin test plugins/<name>`；CI/严格场景加 `--strict`。
- **本机插件刷新**：`bash scripts/update-plugins.sh`（或 `npm run update-plugins`）——按 `claude plugin list --json` 枚举本机全部已安装 scope 逐条 `claude plugin update`，跨项目的 project/local 安装一并刷新并给汇总；`--current` 只刷当前项目 + user scope，`--dry-run` 看计划；更新后仍需重启 Claude Code 生效。
- **hook / 脚本测试（stdin 模拟）**：`npm test`（即 `node --test "plugins/*/hooks/tests/*.test.mjs" "plugins/*/tests/*.test.mjs"`）。
  - 覆盖 7 个插件（guardian/java/react/vue/autotest/security/agile-dev）的 hook 适配器与守卫引擎用例 + 插件纯函数脚本用例。
  - CLI 依赖经 `NEXUSOPS_RULES_BIN` 指向 `hooks/tests/fixtures/stub-rules.mjs` 替身，不依赖真实 CLI。
  - 套件收尾元检查 `errors.jsonl` 增量（fail-open 吞掉的引擎异常留痕，有新增即整轮失败）。
### 发版与提交
- **发版**：
  - 改插件 `plugin.json` 的 `version` **必须同步** `marketplace.json` 对应项（name/version/description 逐字一致，防漂移；改 marketplace 版本号禁盲替换字符串，按 name 定位条目改）。
  - `marketplace.json` 每个插件带 `version`，**只有 version 变了**消费方 `/plugin marketplace update` 才收得到更新。
  - **全量/里程碑升版只覆盖自研插件**——收录插件（README 收录表全体，含 CodeBuddy 复制件）版本跟上游走（上游 update 才 bump），禁随我方里程碑连动（2026-10-19 全量 1.0.0 曾误连带 8 个收录插件已回退）。
- **提交前清单一致性复验**：动过 `plugin.json`/`marketplace.json` 就跑 `python3 scripts/manifest-check.py`（全仓逐字一致 + 僵尸/漏注册检测，漂移即 exit 1）。
- **提交前索引一致性复验**：动过 `docs/` 知识文档就跑 `nexusops-rules docs index --check`（frontmatter → docs/README 目录索引自动段，漂移即 exit 1；机制已收编独立 CLI ≥ 0.14.0，`scripts/precommit-check.py` 自动解析）。
- **提交前 docs 规范复验**：动过 `docs/` 知识文档另跑 `nexusops-rules docs check`。
  - `docs-*` 规则组：目录/文件名、requirements 三层、ADR/story ID、三键文头与固定英文状态、flow 校准、SOP/模块字段、站内链接与文件引用、story 生命周期与 epic 汇总、字段约束表提醒、spec 文头 layer/sources/domain、spec 决策 ID 追溯、spec 目录镜像 requirements、version、originSessionId、墓碑句与演进史注记删句。
  - ERROR 命中 exit 1；具体规则与版本门槛见 [`docs/references/lint-rules.md`](docs/references/lint-rules.md)，`scripts/precommit-check.py` 自动解析。正文可读性规则 `docs-prose-structure` / `docs-prose-layout` 需 CLI ≥ 7.1.0。
- **提交前一致性总检**：`python3 scripts/precommit-check.py`（清单 + docs 索引 + docs 规范 + 仓库自检一次跑，任一失败 exit 1）。
- **仓库自检（repo-lint）**：`python3 scripts/repo-lint.py`——`repo-*` 规则组机器判定本仓红线。
  - 结构类：README 插件列表同步 / SKILL.md ≤ 500 行 / `.claude/rules/` ≤ 150 行 / skills 边界指路不指 agent / hooks.json 装配（shell+onFailure+`${CLAUDE_PLUGIN_ROOT}`）/ upstream.json 必备字段 / 禁「提炼自」。
  - 引用与产物类：「反模式 N」引用编号一致（`repo-antipattern-reference`）/ 过程产物文件名与入库（`repo-process-artifact`）/ git hooks 死挂（`repo-git-hooks-active`）/ hook-log 七份复制件 ↔ guardian canonical 逐字一致（`repo-hook-log-sync`）/ 本地 `插件:组件名` 引用目标存在（`repo-component-reference-target`，含连字符组件名）。
  - 文档正文类：块 ≤300 字、标题不跳级不超 50 字、禁嵌套全角括号（`repo-prose-structure`，ERROR）/ command 正文禁跨入口矩阵（`repo-command-boundary-matrix`，ERROR）/ 小节体量、段落内联枚举、伪标题、列表深度（`repo-prose-layout`，WARN）。
  - WARN 档（`repo-uncertain-wording`、`repo-skill-bare-reference`、`repo-skill-reverse-reference`、`repo-skill-wiring-orphan`、hooksPath 未挂载）仅提示。
  - 收录插件内容禁改，文案类检查跳过。
- **提交前扫凭据残留**：`nexusops-rules commit`（`security-credential-*` 凭据规则组兜底，暂存区 + 提交信息双面）——已由 `.githooks/pre-commit` 自动执行（工具缺失硬拦并给装机指引）。
- **commit message**：中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`），**禁 AI 署名 trailer**（`signature-ai-trailer` / `signature-identity` / `signature-generated` 由 `.githooks/commit-msg` 自动拦截）。
- **改动 push 后**：提醒用户重启 Claude Code 才生效。
- **本地即时调试**：`~/.claude/settings.json` 的 `extraKnownMarketplaces` 临时改 `file` 源（`path` 指向本仓库 `marketplace.json`），不用 push 即生效；生产用 git 源跟随 dev。

## 必须遵守的规则（详细版在 `.claude/rules/`，会话自动加载）

- `.claude/rules/plugin-development.md`：仓库布局、插件形态、第三方开源 skill 收录（单独插件 + upstream.json + scripts/upstream.py 同步）、配置与凭据分离、hook 失败静默 exit 0、提交规范、红线。
- `.claude/rules/plugin-config.md`：配置全部项目级、工具中立——我们自己的配置统一进仓库根 `project.yaml`（共享，入库）/ `project.local.yaml`（机器私有，gitignore）/ `project.example.yaml`（模板），顶层键 `nexusops` 分节，统一由 `nexusops-rules` CLI 解析（bash hook 不解析 YAML）。
  - MCP `.mcp.json(.example)`（标准命令 `uvx`，不写绝对路径）与 CRG 等工具原生载体不纳入统一。
  - 不建用户级自造配置、不依赖 `.claude/settings.local.json` / `.zcode` 注入；禁 frontmatter、禁凭据进 git。
- `.claude/rules/artifact-locations.md`：产出物落点——报告统一 `.claude/reports/<插件>/`（整根 gitignore，不入库），项目日志统一 `.claude/logs/<来源>/`（复用 `hook-log.mjs`）；工作空间（`.claude/specs/`、`.claude/refactor/`、`.autotest-loop/`）与工具原生目录不搬。
- `.claude/rules/known-bad-patterns.md`：写 skill/agent 的反模式**红线层**（一~十九，P0/P1 分级，常驻自动加载）。
  - 要点：通用方法论 skill 自包含不读项目本地 rules、不硬编码具体项目业务名、description 带触发词且短/第三人称/正向触发在前、SKILL.md <500 行、hook 静默、同名 agent 靠命名空间区分不删、交付链用入口编排不用 workflow 脚本、目录组织跟随生态/框架约定（Vue views/ · React pages/）不硬推 features/。
  - 完整反例 → 为什么错 → 正例判例在 `.claude/pitfalls/plugin-authoring-pitfalls.md`（按需读，编号一一对应）。
- `.claude/rules/memory-and-decisions-hygiene.md`：记忆与决策保鲜——过时/无用直接删除不留 deprecated 挂置、删后同步根 MEMORY.md、docs/README.md 生成段跑 `docs index`、新裁定落 ADR（docs/decisions/）不只写记忆。

## 代码访问

理解/查找本仓库或其他已注册仓库的代码，优先用 CRG MCP 工具（`mcp__code-review-graph__*`），显式传 `repo_root`；MCP 未接入时用 `code-review-graph` CLI（`query` / `impact` / `search` / `flows` 等）读同一个图谱。`repo_root` 取值见项目 `.claude/code-review-graph.yaml` 与 `project.local.yaml`。详见全局 `~/.claude/CLAUDE.md`。
