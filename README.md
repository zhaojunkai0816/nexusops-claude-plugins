# nexusops-plugins

NexusOps 团队的 Claude Code 插件 marketplace（44 个插件）。参考阿里端到端交付 2.0 体系：基础设施 + 原子能力插件（独立可调）+ 第三方 skill 收录（vendor 单一维护源）+ agile-dev 交付编排（director/design/ui/quick 编排交付）。

**怎么读这份文档**：

- 第一次用 / 新人上手 → [使用手册](USER-GUIDE.md)：安装、选装、场景配方、排错
- 找插件 → [插件列表](#插件列表)：每个插件一句话说明，点名字进插件目录看 README（组件清单 / 配置 / 规则明细都在那里）
- 装与更新 → [安装](#安装) / [更新](#更新)；项目级一次配齐见 [启用全部插件](#启用全部插件项目级样板)
- 预装外部依赖 → [预装能力清单](PREREQUISITES.md)：语言栈 / CLI 工具检查与安装 / 浏览器 / 体检命令
- 理解设计 → [架构理念](#架构理念)

## 插件列表

### 基础设施（事件驱动 / 图谱）

| 插件                                            | 说明                                                                                                                                                                                                                                 |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [code-review-graph](plugins/code-review-graph/) | 代码图谱自动化基础设施：git 提交即增量更新图谱 + 新鲜度守护（落后自动追平/常驻状态行/侧栏操作台 /crg）+ setup/doctor 入口 command（手动触发）+ 使用手册 skill（CLI/MCP 查询方法论）。依赖项目已建图谱                                |
| [guardian](plugins/guardian/)                   | 过程守卫 hook：失败循环哨兵（同签名连败提醒）+ 文件预算守卫（超范围 deny/提醒）+ 上下文水位（Stop 读 transcript，阈值注入水位/交接指令）+ hook 观测日志（各插件 hook 运行流水与异常留痕落 .claude/logs/hook）+ /guardian:handoff 手动交接 + /guardian:status 看板 |
| [mysql](plugins/mysql/)                         | MySQL 查询通道（CLI skill，零常驻进程）：表结构/元数据查询与只读 SQL 执行（建议只读账号）。连接信息只放项目 `project.local.yaml`，不进仓库；库表设计与零停机迁移方法论归 db 插件                                                     |

### 原子能力插件（规范 + 技能 + agent，独立可调）

每个插件聚焦一种能力。agent 只引用项目本地 rules、不自带规则内容；通用方法论进 skill/reference，跨项目适用。各 agent 亦被 agile-dev 编排入口调度（命名空间区分不冲突）。

| 插件                                      | 形态                    | 说明                                                                                                                                                                                                                                                                         |
| ----------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [java](plugins/java/)                     | skill + lint hook       | Java 后端编码规范 skill 集：DDD 分层/校验/日志/异常/缓存/并发防护/敏感数据/接口文档/单测/Flyway 迁移整合/Maven 配置项目化与依赖治理/性能取证 + PostToolUse lint hook 两档分流。由 agile-dev 开发 agent 加载                                                                                             |
| [python](plugins/python/)                 | skill                   | Python 服务端（FastAPI）编码规范 skill 集：质量门禁（uv+ruff+mypy strict）/分层架构/接口契约/数据访问/异步/测试/可观测/性能取证。仅覆盖 FastAPI 栈，由 agile-dev:python-developer 加载                                                                                       |
| [go](plugins/go/)                         | skill                   | Go 服务端 / gRPC / CLI / worker 编码规范 skill 集：质量门禁（gofmt/go vet/go test -race）/包边界/接口契约/数据访问/并发/错误/测试/可观测/性能取证。由 agile-dev:go-developer 加载                                                                                          |
| [react](plugins/react/)                   | skill + lint hook       | React 前端编码方法论：目录组织/组件库选型（默认 shadcn/ui 禁手搓）/状态管理/常见陷阱 + PostToolUse lint hook。框架级通用，项目特化靠 agent Grep 现状                                                                                                                         |
| [vue](plugins/vue/)                       | skill + lint hook       | Vue 3 前端 skill 矩阵：主方法论（组合式 API/目录组织/组件库选型默认 element-plus）+ 编码规范/状态管理（Pinia）/性能/测试专项 + PostToolUse lint hook。框架级通用，不绑 UI 库                                                                                                 |
| [web](plugins/web/)                       | skill                   | 跨框架前端公共能力：组件/单元测试方法论（Vitest + Testing Library）+ 前端性能量化验证（Lighthouse CI/bundle/Web Vitals）。框架专属写法归 react/vue，测试闭环归 autotest，性能方法论归 performance |
| [autotest](plugins/autotest/)             | command + skill + lint hook + mod | 自动化测试一体插件：补测编排入口 /autotest:gaps + pytest 接口测试 + Playwright UI 测试（场景设计/工程结构）+ 测试设计与变异门 + autotest-loop 补测闭环（覆盖率 CLI/驾驶舱）。工具链强制 uv + ruff + pytest；质量度量归 code-quality，前端组件/单测归 web |
| [code-quality](plugins/code-quality/)     | skill                   | 代码质量度量硬门：CRAP 风险分 / 变异测试 / 结构重复检测（crapper/mutator/dryer 外置 CLI，三库必需）+ `.metrics/` 快照与 metrics gate 调用；diff 审查方法归 code-review，补测闭环归 autotest |
| [jacoco](plugins/jacoco/)                 | skill                   | JaCoCo 覆盖率采集专项：单元/运行时/jar/Docker 四档采集 + ratchet 门禁 + Maven HTML。补测闭环/CLI 用法/驾驶舱归 autotest 插件                                                                                                                                                 |
| [devops](plugins/devops/)                 | skill                   | 本地 Docker 部署双 skill：镜像选型/多架构构建/compose 编排 + 部署脚本（健康门控/失败自动回滚）。纯 CLI 形态，不注册常驻 MCP；由 agile-dev 开发 agent 加载                                                                                                                    |
| [db](plugins/db/)                         | skill                   | 数据库方法论双 skill：schema 设计（选型/索引/多租户）+ 零停机迁移（Expand-Contract/回滚）+ SQL 性能取证（EXPLAIN 判读/慢查询）。补 agile-dev:architect 数据层深度，方案导向不直接执行                                                                                        |
| [architecture](plugins/architecture/)     | skill                   | 架构理解与建模方法论 skill 集：证据驱动的现状建模/C4/流程/依赖影响/部署拓扑/演进规划/风险评审/遗留系统/干系人视图/架构健康。图格式与交付复用 diagramming 插件；补 agile-dev:architect 架构表达，结构化证据源归 CRG                                                           |
| [diagramming](plugins/diagramming/)       | skill                   | 通用图格式与交付方法论：图类型→Mermaid/DOT/PlantUML/Structurizr/Draw.io 选型、布局可读性、源文件落盘与可选本地渲染。管软件/系统/流程图的表达与交付；数据图表归 dataviz，C4/架构建模归 architecture                                                                           |
| [webapp-testing](plugins/webapp-testing/) | skill                   | Web 应用交互实测引导：「帮我测一下这个网页」六步引导——起服务→浏览器/API 实测→出如实报告。写测试代码与接口自动化归 autotest，浏览器 CLI 归 playwright-cli                                                                                                                     |
| [code-review](plugins/code-review/)       | command + agent + skill | 代码审查方法论（审查者+被审者双视角）：按规模分诊审查深度/独立会话对抗偏差/深挖防误报/分级结论/重审纪律 + 各栈审查信号库；/review 多角度并行审查入口（分诊角度集、派单角度审查员、合并分级报告落盘）；pr-reviewer 合并前把关。由 agile-dev 开发 agent 加载                                           |
| [performance](plugins/performance/)       | command + agent + skill | 性能验证跨栈公共层：分析入口（前端/接口/语言运行时/DB 分层诊断）+ 测试入口（k6 负载/Lighthouse/基准/EXPLAIN 判达标）+ 方法论与执行 agent；编码优化归各栈插件 |
| [tdd](plugins/tdd/)                       | skill                   | TDD 方法论：红-绿-重构循环 + 铁律（无失败测试不写生产代码）+ 重构触发器 + 遗留代码补测。纯方法论与语言无关                                                                                                                                                                   |
| [refactor](plugins/refactor/)             | command + agent + skill | 存量重构专项交付：三轨（uplift 同栈升版 / transform 保真重构与跨栈重写 / reimagine 新架构重建）全新树交付老代码零改动，证明协议脚本判定 + init 项目级规范初始化（project.local.yaml 老仓 KEY 收口）+ specs 存量逆向需规（as-is 三层 + 债收割，接 agile-dev）。存量理解与重构走它，新需求开发走 agile-dev                                    |
| [multica](plugins/multica/)               | skill                   | Multica 平台双 skill：平台命令契约 + 按需采访建模的接入设计（交付/台账项目、issue 层级、workflow、编排器、上下文水位）。平台命令归它，交付流程归 agile-dev                                                                                                                   |
| [debug](plugins/debug/)                   | skill                   | 调试方法论：错误三轴分类 + 系统化排查六步 + Five Whys + 分布式调试（correlation ID 追链路）。纯方法论与语言无关；修复回归测试查 tdd:tdd-method                                                                                                                               |
| [incident](plugins/incident/)             | skill                   | 事故响应与复盘方法论：SEV1-4 分级 + 先止血后根因 + runbook/blameless postmortem/on-call 交接模板。根因排查衔接 debug:debug-method                                                                                                                                            |
| [security](plugins/security/)             | skill + agent + command | 安全插件：安全编码防御清单 + 前端反调试反爬 + 例行安全核验（security:verifier）+ 项目安全审查（/security:audit）+ 授权全链路红队化渗透演练（/security:pentest，仅限书面授权目标；核心工具链必装见 PREREQUISITES）。落码修复归 agile-dev:security-developer                   |
| [ui](plugins/ui/)                         | skill                   | UI 设计方法论与资产：设计工艺/规格 + 设计系统（tokens/红线）+ UI 状态契约（schema/校验器）+ WCAG a11y 审查；交付链角色（`uiux-designer` / `uiux-reviewer`）与编排门控在 agile-dev，本插件只提供能力与方法论 |
| [product-design](plugins/product-design/) | skill                   | 产品设计方法论 skill 集：需求优先级/spec 产出/独立会话质检 + PRD 撰写/story 拆分/脑暴/优先级实操。由 agile-dev 产品角色 agent 加载                                                                                                                                           |
| [project](plugins/project/)               | command + skill         | 项目初始化标准与版本管理：/project:new 一步落工程骨架 + 加载 ainmm:ainmm-init 建 AI 上下文与协作规范；version-management 管 SemVer/提交规范/CHANGELOG/发版门禁。只定 What，编码 How 归各栈插件 |
| [plugin-dev](plugins/plugin-dev/)         | skill                   | Agent Skill 与插件工程一体插件：skill 设计/评审方法论 + 插件结构与组件工程（agent/command/hook）+ create-plugin 入口 + 校验 agent + 机检与 eval 工具链。管 skill 与插件怎么造怎么测；交付链装配归 agile-dev                              |
| [markdown](plugins/markdown/)             | skill                   | Markdown 语法层格式化器与质量门：十条确定性 safe-fix（空白/标题/列表/引用/fence，代码块保护）+ 写作质量 lint；--check 门禁、--fix 修复。管语法层排版；内容层四律与措辞归 plugin-dev 三机检                                                                                              |
| [component-cli](plugins/component-cli/)   | skill                   | 组件库知识 CLI 构建方法论：把自研组件库封装成 agent 可查询的离线 CLI——数据契约/抽取管线/命令面/agent 接入/质量门。管「怎么给自研组件库做 CLI」；查询 antd 现成能力用 antd 插件                                                                                               |
| [ainmm](plugins/ainmm/)                   | skill + hook + mod | AI Native 成熟度框架与上下文演进：/ainmm:update 漂移对账与结构重组 + /ainmm:eval harness 效果评估（两臂 Δ + 代理信号，两入口 command）+ ainmm-init 上下文初始化 skill（/project:new 加载）+ 协作规范/持续学习/观测 skill 集；文档生命周期治理归 knowledge:curate |
| [knowledge](plugins/knowledge/)           | command + skill         | 项目知识库建设与整理：结构装配与迁移、需求流落点、内容写法、保鲜审计、技术债台账、检索协议、文档生命周期治理；入口 /knowledge:organize 整理到规范态、/knowledge:audit 只诊断体检、/knowledge:curate 生命周期治理。上下文冷启动归 /project:new，漂移对账归 /ainmm:update |

### 敏捷交付入口 + 角色 agent 集

**[agile-dev](plugins/agile-dev/)** — 敏捷交付编排：18 角色 agent（`@agile-dev:<role>` 独立可调，含 UI 设计与评审角色）+ 四个入口 command（仅 `/` 手动触发），主会话当 PO/设计负责人/编排者调度角色、阶段门控、产物落盘，跑完整交付链；交接脚本（校验/后台拉起/审计）与原生 worktree 并行单元。agent 读项目机制 rules（`/project:new` 实例化），方法论引用各栈插件 skill。

四条交付入口：

- `/agile-dev:director <任务>` — 智能调度总入口（含技术链）：判任务性质选派角色、编排完整交付链——需规补审 → architect 技术方案 → 分批编码 → 两段式评审门（spec-compliance-reviewer spec 合规：漏做/多做/走样 → code-reviewer 工程质量，重审 3 轮收敛）→ 部署/健康 → 测试覆盖（明说补测试时 auto-tester 一体补测：设计+落码+自验）→ 收尾（现场清理 + 知识沉淀判断）；大批量任务必须拆细粒度单元、按优先级逐单元过门、过门即最小提交；单点任务触敏感面/跨模块/改公共契约升格全链门控（纯基建/配置类仅 code-reviewer 单段自检）。
- `/agile-dev:design <需求>` — 主会话当 PO：product-manager 分头脑暴需求方案 → 汇总定稿 → product-reviewer 独立产品评审门（质量五维含业务规则四查 + 规范质检），产定稿需规（epic-feature-story 三层）落项目文档库。
- `/agile-dev:ui <页面/组件/流程>` — 主会话当设计负责人：先 bootstrap PRODUCT.md / DESIGN.md（impeccable init/document）→ 读项目设计系统与页面现状 → uiux-designer 产出可落地设计规格（视觉母题/交互面清单/线框布局/令牌与组件规格/浮层确认/响应式/状态/文案/a11y）→ 重设计时用 impeccable critique/audit 取证 → 有设计稿/截图时走 uiux-reviewer 独立评审并返工一轮；不写代码。
- `/agile-dev:quick <任务>` — 轻量直做：小改动不派角色 agent，主会话自己按「架构 → 实现 → 测试」三节点直线执行（架构只出轻量方案不产 spec，逐批 Gate1-3，收尾一次 code-reviewer 独立审查后最小提交）；改动约 ≤10 文件/单栈/无新契约时用，超界转 director。

- 通用与产品角色：general-agent（兜底执行者）/ product-manager / product-reviewer / spec-compliance-reviewer / uiux-designer / uiux-reviewer（视觉评审 + a11y 深审双模式）。
- 工程与交付角色：architect / java-developer / python-developer / go-developer / react-developer / vue-developer / security-developer / code-reviewer / docs-reviewer / qa-designer / auto-tester / devops-engineer。

单角色独立可调（临时让 PM 脑暴需求、让 uiux-designer 出线框、让 code-reviewer 看 diff），不必拉起整条流水线。安全侧 verifier/auditor/pentester 在 security 插件（`@security:verifier` / `@security:auditor` / `@security:pentester`）。

产物落盘：需规 `docs/requirements/`、技术 spec `docs/spec/`（落点读 ainmm initialize 产的 `.claude/rules/docs-convention.md`），工程过程产物 `.claude/specs/`。测试（qa-designer 验收 / auto-tester 补测）与部署（devops-engineer）是 director 技术链内调度环节，不单开入口。

### 第三方 skill 收录（vendor 单一维护源）

收集此前散落在 `~/.claude/skills`、`~/.trae-cn/skills`、`~/.agents/skills` 与 nexusops 项目 `.claude/skills` 的第三方/社区 skill——**vendor 原样收录**进插件（不改写内容），git 版本化、marketplace 分发，消灭多份手工副本（单一维护源）。与自研方法论插件分离；升级 upstream = 整目录替换 + bump version。各插件 README 记录了副本来源与新旧取舍。

**2026-10 起新约定：新收第三方 skill 一律单独插件**（不再往既有插件里塞）。每个收录插件目录放一个 `upstream.json`，记录"代码抄自哪个上游仓库哪个子目录、哪次提交"，以及唯一的本地适配（路径改写规则）；上游同步用 `scripts/upstream.py`：

```bash
python3 scripts/upstream.py check                  # 查所有收录插件的上游有没有新版本
python3 scripts/upstream.py diff <plugin-name>     # 核对内容 = 上游 + 已声明改写（查未登记手改）
python3 scripts/upstream.py update <plugin-name>   # 拉上游最新，整目录替换，自动重放路径改写
```

收录边界：上游**内容**（SKILL.md 正文 / references / data / 脚本逻辑）禁改；**配置**适配（装载路径、frontmatter 可见性等）允许，但必须走 `upstream.json` 的 `replacements` 声明（update 自动重放）或放插件层文件——未登记的手改会被 update 冲掉。官方 **plugin-dev / skill-creator 已 fork 整合**进自研 [plugin-dev](plugins/plugin-dev/)（非收录，重写吸收，出处与对账见插件 README）——禁再从官方 marketplace 安装这两件（双份上下文）。

| 收录插件                                                            | 上游                                                                                                                                            | 说明                                                                                                                                                                                                                                                                                  |
| ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [ui-ux-pro-max](plugins/ui-ux-pro-max/)                             | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)（MIT）                                          | UI/UX 设计 skill 家族：本地可搜索设计数据库——风格/配色/字体搭配/UX 准则 ×22 技术栈，可产完整设计系统或按维度深查。管设计知识查询与视觉决策；前端编码规范归 react                                                                                                                      |
| [frontend-design](plugins/frontend-design/)                         | [anthropics/skills](https://github.com/anthropics/skills)（Apache-2.0，官方）                                                                   | 前端设计美学 skill：先定大胆美学方向再动手——有性格的字体/主色+锐利强调色/CSS-only 动效/破格构图，避千篇一律 AI 味审美。管「UI 怎么做得有设计感」；设计知识库归 ui-ux-pro-max，编码规范归 react                                                                                        |
| [ui-style-presets](plugins/ui-style-presets/)                       | [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md)（MIT，数据收录）                                                  | 产品级风格预设卡库 + 选卡灌注 skill：84 品牌 DESIGN.md（Linear/Vercel/Stripe/Notion/Supabase 等）按点名或产品气质选卡，令牌灌进项目 DESIGN.md 作唯一视觉真相源。管风格锚定与令牌灌注；审美方向归 frontend-design，迭代检测归 impeccable，知识库归 ui-ux-pro-max，规格产出归 agile-dev |
| [ui-style-families](plugins/ui-style-families/)                     | [nexu-io/open-design](https://github.com/nexu-io/open-design)（Apache-2.0，数据收录）                                                           | 7 套类别级风格族设计系统包（agentic/application/artistic/bento/bold/brutalism/glassmorphism）+ 选族灌注 skill：按产品气质选族，令牌灌进项目 design-tokens.json。补品牌卡之外的风格方向；品牌卡归 ui-style-presets，审美方向归 frontend-design                                         |
| [impeccable](plugins/impeccable/)                                   | [pbakaus/impeccable](https://github.com/pbakaus/impeccable)（Apache-2.0）                                                                       | 前端设计迭代与检测 skill（24 命令 + 62 条 anti-slop 规则）：bolder/critique/audit/polish 等把界面改大胆、机械抓 UI 问题（引擎预热后自动检测）。管界面改造与检测；设计知识库归 ui-ux-pro-max，审美方向归 frontend-design，规格/评审归 agile-dev                                        |
| [antd](plugins/antd/)                                               | [ant-design/ant-design-cli](https://github.com/ant-design/ant-design-cli)（MIT，官方）                                                          | antd 组件知识 CLI：离线查组件 API/文档/示例/设计变量，跨版本迁移与项目诊断，知识快照覆盖 antd v3-v6。管 antd 知识查询/诊断/迁移；React 编码方法论归 react                                                                                                                             |
| [vercel-composition-patterns](plugins/vercel-composition-patterns/) | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)（MIT，官方）                                                            | React 组合模式 skill：复合组件/children 优先/显式 variants/状态提升与下放/Context 窄接口设计，每条 incorrect vs correct 对照。管「组件怎么组合、API 怎么设计」；性能优化归 vercel-react-best-practices                                                                                |
| [vercel-react-best-practices](plugins/vercel-react-best-practices/) | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)（MIT，官方）                                                            | React/Next.js 性能优化 skill：70 条规则按影响分级——消瀑布/包体/取数/重渲染/JS 微优化，每条 incorrect vs correct 对照。管「怎么跑得快」；组件组合归 vercel-composition-patterns                                                                                                        |
| [playwright-cli](plugins/playwright-cli/)                           | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli)（Apache-2.0，官方）                                                     | Playwright CLI 浏览器自动化 skill：agent 经命令直接驱动浏览器（导航/点击/填表/截图/提取），快照落文件不灌上下文，token 效率优于 MCP 形态。管「agent 操作浏览器干活」；写测试方法论归 autotest                                                                                         |
| [chrome-devtools-mcp](plugins/chrome-devtools-mcp/)                 | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)（Apache-2.0，官方）                                 | Chrome DevTools CLI + 7 个调试 skill：浏览器自动化/网络/性能/快照/lighthouse + a11y 审查/LCP 调优/内存泄漏调试等。默认不启用；需要时项目级按需配 MCP，或直接用 CLI；a11y 方法论归 a11y 插件                                                                                           |
| [lucide-icons](plugins/lucide-icons/)                               | [CodeBuddy cb_teams marketplace](https://cnb.cool/codebuddy/cbteamsmarketplace)（复制适配，无公开 git 上游、不参与 upstream.py 同步；脚本 MIT） | Lucide 图标 CLI skill：搜索/下载/定制 1000+ 图标，产 SVG 或全类型 React 组件。管 UI 图标资源获取（UI 禁 emoji 当图标）；antd 图标知识归 antd 插件                                                                                                                                     |

### 外置质量工具族（unclebob 四库——非收录 vendor，机器级安装）

以下四库是 Uncle Bob（Robert C. Martin）2026 开源的质量度量 CLI 工具族，**不按收录流程 vendor**（非 skill 形态，机器级安装一次装多项目复用），由 skill 方法论接线消费；前三库是**质量硬门必需依赖**：

| 仓库                                                                    | 干什么                                                               | 接线                                                                      |
| ----------------------------------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| [unclebob/crapper](https://github.com/unclebob/crapper)（BSD-0-Clause） | CRAP 风险分 = CC² × (1−覆盖率)³ + CC，六语言，写 `.metrics/crap.edn` | `code-quality:quality-metrics`——硬门 CRAP < 10 + 补测排队风险权重             |
| [unclebob/mutator](https://github.com/unclebob/mutator)（BSD-0-Clause） | 变异测试，幸存变异体 = 断言薄弱（运行时依赖兄弟 crapper）            | `code-quality:quality-metrics`——硬门 `--mutation` 幸存 0 + tdd 变异检查工具化 |
| [unclebob/dryer](https://github.com/unclebob/dryer)（BSD-0-Clause）     | 结构重复检测（Jaccard 指纹），写 `.metrics/dry.edn`                  | `code-quality:quality-metrics`——硬门重复 < 0.8 + 审查对照                     |
| [unclebob/uml-viewer](https://github.com/unclebob/uml-viewer)           | 动态 UML 可视化（CRAP/变异分着色，需 Clojure CLI + Java 21+）        | 暂不接入（与 CRG 职能重叠；仓库暂无 LICENSE 文件，仅致谢）                |

安装布局真相源：`code-quality:quality-metrics` 第一节。

- `nexusops-rules metrics install` → 默认 `~/.nexusops/tools`；**mutator 与 crapper 必须同级**；`NEXUSOPS_HOME` 改根、`QUALITY_TOOLS_DIR` 改工具目录。
- `project:project-scaffold` 的初始化/对账流程含齐备检查步 + 项目 `.metrics/` gitignore 确认。
- 硬门由 `nexusops-rules metrics gate` 执行（CLI ≥ 2.2.0），安装日志在 `~/.nexusops/logs/`（`nexusops-rules logs clean` 清理）。
- 集成裁定见 [docs/decisions/adr-20261117-quality-and-testing.md](docs/decisions/adr-20261117-quality-and-testing.md)，硬门与工程纪律裁定见 [docs/decisions/adr-20261117-quality-and-testing.md](docs/decisions/adr-20261117-quality-and-testing.md)。

**工程纪律参考**：[unclebob/ub-mode](https://github.com/unclebob/ub-mode)（上游无 LICENSE，不收录、不 vendor）——其「前提复盘 / 先减后加 / 从零重设计 / 领域术语表 / worktree 清理」等纪律已按职责并入 `debug:debug-method`、`code-review:code-review-method`、`refactor:refactor-method`、`architecture:evolution-planner` / `system-modeling`、`agile-dev` 收尾步骤。

## 架构理念

三层设计（对应端到端交付 2.0）：

- **基础设施**：通知、图谱自动化等事件驱动 hook，无需语义理解。
- **原子能力插件**：每种能力聚焦一个插件（agent + 方法论 skill + 规范 reference），独立可调（`/<plugin>:<agent>` 或 `/skill`）。agent 亦被 agile-dev 编排入口调度，靠命名空间区分不冲突（仿官方 feature-dev 与 code-review 同名 agent 共存）。
- **敏捷交付入口** `agile-dev`：入口 command 编排（主会话调 Agent 工具，不用 workflow 脚本）——director（智能调度总入口，含技术链）/ design（主会话当 PO 调度 PM + product-reviewer 评审门产需规）/ quick（小改动主会话直做），主会话调度角色 agent、阶段门控、产物落盘。线性链路用入口编排比确定性 workflow 灵活：按复杂度动态调度、门控失败当场返工/问用户。观测反哺交 ainmm（ainmm:ainmm-observation 自进化观测报告），不重复造 loop 飞轮。

Harness 约束（agent 读项目本地 `.claude/rules/`，不凭记忆）+ Spec 流水线（需求对齐→质检→方案→编码→自检→测试）+ 独立会话质检（对抗确认偏差）+ 观测反哺（ainmm 自进化观测）——对应 2.0 的"可追溯/可验证/可优化"。

## 安装

本 marketplace 托管在阿里云 codeup 私库，默认引用 `dev` 分支。在任意项目里跑：

```
/plugin marketplace add git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git#dev
/plugin install <plugin-name>@nexusops-plugins --scope project
```

- **默认项目级启用（`--scope project`）**：带 hook 的插件（java / react / vue / autotest / agile-dev / code-review-graph / security / impeccable / guardian）一旦用户级全局启用，hook 会在**所有项目**的每次编辑 / Bash / Stop 触发——静默 exit 0 不等于零成本。唯一可用户级常开的是 `ainmm`（跨项目观测采集设计如此）。
- URL 末尾 `#dev` 指定 `dev` 分支；不带 `#` 会拉仓库默认分支（master）。
- `<plugin-name>` 见上方插件列表，例如 `java@nexusops-plugins`、`agile-dev@nexusops-plugins`，可多次 `/plugin install`。
- 私库走 SSH，需本机已配 codeup 的 SSH key（能 `git pull` 该仓库即可）。

## 更新

发布方 push 新版本后，消费方刷新本地副本：

```
/plugin marketplace update
```

然后**重启 Claude Code**（marketplace 缓存不自动刷新）。

> 安装/升级的常见坑与症状速查见 [docs/troubleshooting/plugin-install-update.md](docs/troubleshooting/plugin-install-update.md)。

> **版本触发条件**：`marketplace.json` 每个插件带 `version` 字段，只有 `version` 变了才当作新版本下发。所以每次发版要 bump 对应插件的 `version`（`marketplace.json` 与该插件 `plugin.json` 两处同步），否则 push 了 `/plugin marketplace update` 也收不到更新。

### 按项目栈启用（项目级样板，推荐）

所有插件都可直接在项目级安装。下面是**全量清单**，按项目实际栈**删行裁剪**——带 hook 的插件在无关项目里也会触发 lint / 提交门禁 / 观测采集。常用组合：

- Java 后端：`java` `jacoco` `autotest` `db` `code-review` `agile-dev` `ainmm` `knowledge` `code-review-graph`
- React / Vue 前端：`react` 或 `vue` `web` `autotest` `code-review` `agile-dev` `ainmm` `knowledge` `code-review-graph`
- Python / FastAPI：`python` `autotest` `code-review` `agile-dev` `ainmm` `knowledge` `code-review-graph`
- Go 后端：`go` `autotest` `db` `devops` `code-review` `agile-dev` `ainmm` `knowledge` `code-review-graph`
- 纯方法论 / 文档仓：`ainmm` `knowledge`（按需加 `tdd` `debug` `performance`）

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "git",
        "url": "git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git",
        "ref": "dev"
      }
    }
  },
  "enabledPlugins": {
    "code-review-graph@nexusops-plugins": true,
    "mysql@nexusops-plugins": true,
    "java@nexusops-plugins": true,
    "python@nexusops-plugins": true,
    "react@nexusops-plugins": true,
    "vue@nexusops-plugins": true,
    "web@nexusops-plugins": true,
    "autotest@nexusops-plugins": true,
    "jacoco@nexusops-plugins": true,
    "devops@nexusops-plugins": true,
    "db@nexusops-plugins": true,
    "webapp-testing@nexusops-plugins": true,
    "code-review@nexusops-plugins": true,
    "performance@nexusops-plugins": true,
    "tdd@nexusops-plugins": true,
    "refactor@nexusops-plugins": true,
    "debug@nexusops-plugins": true,
    "incident@nexusops-plugins": true,
    "security@nexusops-plugins": true,
    "architecture@nexusops-plugins": true,
    "diagramming@nexusops-plugins": true,
    "a11y@nexusops-plugins": true,
    "product-design@nexusops-plugins": true,
    "project@nexusops-plugins": true,
    "skills@nexusops-plugins": true,
    "component-cli@nexusops-plugins": true,
    "ainmm@nexusops-plugins": true,
    "knowledge@nexusops-plugins": true,
    "agile-dev@nexusops-plugins": true,
    "ui-ux-pro-max@nexusops-plugins": true,
    "frontend-design@nexusops-plugins": true,
    "ui-style-presets@nexusops-plugins": true,
    "ui-style-families@nexusops-plugins": true,
    "impeccable@nexusops-plugins": true,
    "antd@nexusops-plugins": true,
    "vercel-composition-patterns@nexusops-plugins": true,
    "vercel-react-best-practices@nexusops-plugins": true,
    "playwright-cli@nexusops-plugins": true,
    "lucide-icons@nexusops-plugins": true,
    "chrome-devtools-mcp@nexusops-plugins": false
  }
}
```

> 写到**项目根 `.claude/settings.json`**（不是全局 `~/.claude/settings.json`），配置进 git 跟项目走。
> 全量列出、不用的删行或改 `false`；`chrome-devtools-mcp` 默认 `false`（需要时开）。

> **committed 声明 ≠ 机器已安装**：git 源插件在每台机器上仍需有安装记录——项目设置里的 `true` 只声明启用、不触发拉取（Claude Code 安全设计）。`/project:new` 会自动核对并补装（已安装跳过，无需手动 `claude plugin install`）；队友全新机器先手动装一次 `ainmm` + `project` 才能跑初始化。
> `ref: "dev"` 跟 dev 分支；要跟稳定版改 `"master"`。改完重启 Claude Code 生效。

> 私库走 SSH，需本机已配 codeup 的 SSH key。
> 用户级 `~/.claude/settings.json` 里把带 hook 的插件显式置 `false`（删条目回到 `defaultEnabled`，默认仍是启用）；项目级 `true` 覆盖用户级 `false`。

### 上下文成本控制（消费侧瘦身）

每个启用插件的 skill，其 name + description（+ `when_to_use`，合计截断 1536 字符）**每轮常驻上下文**——本 marketplace 36 插件、70+ skill，全启用不是零成本。按项目实际控制：

- **按需启用**（最直接）：`enabledPlugins` 只开项目真用的栈；纯前端项目不必开 java/autotest/db/mysql。
- **`skillOverrides` 降为 `"name-only"`**：偶尔用、不想占描述预算的 skill，在 `.claude/settings.json` 里置 name-only（列表只留名字、不带 description；显式 `/调` 与 agent 语义加载不受影响）：

```json
{
  "skillOverrides": {
    "skill-name@plugin-name": "name-only"
  }
}
```

- **预算调节**（兜底手段）：`skillListingBudgetFraction`（skill 列表占上下文比例，默认偏小）/ `skillListingMaxDescChars`（单条描述上限）。
- **测量先行**：`/context` 看当前会话上下文构成，再决定裁谁（官方机制详见 `docs/references/claude/skills.md` skillOverrides 节）。

## 本机开发调试（可选）

在本仓库 clone 上开发时，可改用 `file` 源，改完即时生效、不用 push：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "file",
        "path": "<本机 clone 路径>/.claude-plugin/marketplace.json"
      }
    }
  }
}
```

> `path` 改成本机 clone 仓库的实际路径。改完重启 Claude Code 生效。
> 同一台机器全局 `extraKnownMarketplaces` 同名只认一个源：开发机用 `file` 源即时调试，别的项目/别的机器用 git 源跟随更新。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单
├── docs/                              # 项目知识库（docs/README.md 知识地图）：domain 概念 / decisions 设计裁定 ADR / references 参考资料 / topics 主题 / troubleshooting 排错
└── plugins/<plugin-name>/             # 每个插件一个子目录
    ├── .claude-plugin/plugin.json
    └── hooks/ 或 skills/...
```

新增插件：在 `plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项（同步根 README 插件列表与本文件样板）。
