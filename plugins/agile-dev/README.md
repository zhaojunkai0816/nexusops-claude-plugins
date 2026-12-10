# agile-dev

敏捷团队角色 agent 集。18 个交付角色 agent，每个 `@agile-dev:<role>` 独立可调；编排类角色（总监/PO/设计负责人）由入口 command 的主会话扮演，调度与落盘集中在主会话、过程对用户可见。不想自己挑角色用 `/agile-dev:director`、要做需求设计用 `/agile-dev:design`、要出 UI 设计规格用 `/agile-dev:ui`、小改动想在主会话直接做完用 `/agile-dev:quick`；查进度与对账用只读的 `/agile-dev:status`。

## 这是什么

一组敏捷开发角色 agent。当只需要单个角色做事。临时让 PM 脑暴个需求、让 product-reviewer 评审下需求文档、让 uiux-designer 出个线框、让 java-developer / python-developer / go-developer 写个接口、让 code-reviewer 看段 diff、让 devops-engineer 验服务健康。直接 `@agile-dev:<role>` 调，不必拉起一整条流水线。

每个 agent 跑在独立会话里，产出自然 markdown。不知道该调哪个角色、或想把任务一站式从需求做到交付时，`/agile-dev:director` 让主会话当总监判任务性质选派角色、编排完整链路（调度与落盘一律在主会话层，角色只做自己那一棒）。

## 适用范围

- 走交付链：多角色协作、跨会话续接、要留盘上状态与门控证据的交付。入口按体量选，判据见各入口 command 的适用判据。
- 不走交付链：纯问答、单文件级微调、只查某段代码怎么写，直接做或单调对应栈 skill。
- 只要一个角色做事：`@agile-dev:<role>` 直接调，不必拉起整条流水线。

## 安装与前置

- 安装：`claude plugin install agile-dev@nexusops-plugins --scope project`，项目级启用（本插件带 hook，不在用户级全局开）。核心依赖随安装带入；语言栈插件按项目按需安装。
- 项目初始化：由项目初始化入口实例化项目 rules（Gate 命令、踩坑对照、协作契约），agent 运行时读项目版。
- 团队 CLI（随团队 CLI 分发）：`nexusops-plugins`（提交门与栈规则）、`nexusops-knowledge`（docs check）、`nexusops-autotest`（AC 覆盖核对与变异门）、`nexusops-insight`（质量硬门）。质量三库 crapper / dryer / mutator 缺失时，评审与补测停止给结论。

## 排障

- 入口或角色不出现：确认项目 `.claude/settings.json` 的 `enabledPlugins` 启用了 `agile-dev`，装完重开会话。
- 角色的规范自查标「未加载」：必载方法论所在插件没装齐，按 skill 名的插件前缀补装（`claude plugin install <插件>@nexusops-plugins --scope project`）；补装前该角色按通用方法执行，并把缺的 skill 列为待确认点。
- 评审或补测因质量三库缺失停止给结论：按 `code-quality:quality-metrics` 装 crapper / dryer / mutator 后重审；这一轮记 `SKIP(未验)`，不算 PASS。
- 会话启动提示「提交纪律门空转」：`nexusops-plugins` CLI 或 Node 没就绪，装好 CLI 后重开会话。
- 写交付卡后收到结构提示：按提示改目录名、补 `INTENT.md` 文头或 `.gitignore` 行。提示不拦写盘，但不过门不提交。
- 角色报「项目未 init」：跑项目初始化入口实例化项目 rules；缺失期间角色标待确认、不凭记忆。

## 交付入口（command 编排不用 workflow）

当要交付时用入口 command。四个交付入口均仅 `/` 手动触发，Claude 不自动调；status 只读查进度，不是交付入口。director/design/ui 由主会话调度角色 agent，quick 由主会话亲自执行；阶段门控、产物落盘，不依赖 workflow 脚本（线性链路用入口编排比确定性 workflow 更灵活：按复杂度动态调度、门控失败当场返工/问用户）。单角色仍可 `@agile-dev:<role>` 独立调：

| 入口 | 负责 | 干什么 |
| --- | --- | --- |
| [/agile-dev:director](commands/director.md) | 主会话（总监） | 智能调度总入口：判任务性质选派角色、全权编排完整交付链（含技术链；门控同 design；任务拆细粒度单元、按依赖波次推进（契约先行，写集不相交即多 worktree 并行）、逐个过门、过门即最小提交，纪律见 [agile-delivery-flow · batch-splitting](skills/agile-delivery-flow/references/batch-splitting.md)），汇总交付 |
| [/agile-dev:design](commands/design.md) | 主会话（PO） | 主会话当 PO：调度 product-manager 分头脑暴写需求方案 + 汇总定稿（对照产品视角红线），过 product-reviewer 独立产品评审门（质量五维含业务规则四查 + 规范质检），产定稿需规 story 落项目文档库 |
| [/agile-dev:ui](commands/ui.md) | 主会话（设计负责人） | 默认先 bootstrap PRODUCT.md / DESIGN.md（impeccable init/document），再读项目设计系统与页面现状，调度 `uiux-designer` 产出可落地设计规格（视觉母题/交互面清单/线框布局/令牌与组件规格/浮层确认/响应式/状态/文案/a11y）；重设计时用 impeccable critique/audit 取证，有设计稿/截图时走 `uiux-reviewer` 独立评审并返工一轮；不写代码 |
| [/agile-dev:quick](commands/quick.md) | 主会话（执行者） | 轻量直做：小改动不派角色 agent 干活，主会话自己按「架构 → 实现 → 测试」三节点直线执行，每节点按 [agile-delivery-flow · skill-loading-rules](skills/agile-delivery-flow/references/skill-loading-rules.md) 加载栈 skill，架构只出 3–5 行方案不产 spec，逐批 Gate2-4；收尾做文档同步 / 决策与风险 / 知识沉淀 / 现场清理固定步骤，派一次 code-reviewer 独立审查后最小提交 |
| [/agile-dev:status](commands/status.md) | 主会话（只读） | 查一张交付卡的进度与对账结论：跑 `scripts/delivery_audit.py` 核对结构、提交可达性、TASKS 进度、SUMMARY 证据指针与测试计数，最后给一条可粘贴的下一步命令；不改任何文件 |

```
/agile-dev:director 这个需求从设计做到上线，你来安排
/agile-dev:director 批量实现 epic-x 下全部 story，拆细粒度按优先级来
/agile-dev:design 这个需求帮我出规范需规，想要两套方案对比
/agile-dev:ui 重设计订单列表页，先出交互面清单和设计规格
/agile-dev:ui 把结算页推大胆，先跑 impeccable 再评审设计稿
/agile-dev:quick 把订单导出接口的分页参数加上，顺手补单测
/agile-dev:status 20261210120000-order-export
```

- 测试与运维不单开入口：qa-designer 测试设计（链上前置）、链尾验收与覆盖核对、devops 部署/健康都是 director 技术链内的调度环节；单角色仍可 `@agile-dev:qa-designer` / `@agile-dev:devops-engineer` 独立调。
  - 测试设计门：触达 UI/E2E/BDD 验收面或含交互/状态流转/表单字段的 story，编码前由 qa-designer 产 `TEST-DESIGN.md`（按 `autotest:test-design` 的六节结构：AC 层矩阵 / 结果锚点证据映射 / 交互面 / 字段三方 / 状态矩阵 / 文案），不可验 AC / 未定义交互态上抛需求侧；纯后端 API/UNIT 类 story 不前置，沿用覆盖率反推。
    - UI story 同批要求 feature 的 `docs/spec/.../feature-<x>/ui-states.json` 已产并通过 `validate`（13 项 coverage 逐项 covered 或 n-a + 理由）；标准见 `ui:ui-states`；UI 交付链依赖 ui 插件，缺 ui 时门禁前停下要求补装。
  - 验收定稿后 qa-designer 聚合业务链路覆盖矩阵（业务链 × 需求 ID × 层 × 机检结论，含 `非用户可见` 记账；锚点映射由 `nexusops-autotest ac` 机检承载，不抄测试路径入档）随 feature 基线落 `docs/spec/`；文案类断言以 story 契约 / feature 基线的文案逐字表为期望源。
  - 测试补全（auto-tester 一体补测：设计+落码+自验）在用户明说要补测试时作为链尾补测棒接入；行/分支覆盖率债走 `autotest:autotest-loop`。

## 交付流纪律 skill

`agile-dev:agile-delivery-flow` 把交付链执行纪律串成一条流，按阶段加载。角色 agent 正文只写角色增量，公共约定以 `agile-dev:agile-agent-protocol` 为准。

- 工作空间与状态文件、测试作用域、上下文预算、敏感单元自审、收尾学习事件：见 [agile-delivery-flow](skills/agile-delivery-flow/SKILL.md)。
- story 契约、feature 基线、D 决策与交付设计边界：见 `product-design:spec-design`。
- 大批量拆分、依赖波次、worktree 并行与最小提交：见 [batch-splitting](skills/agile-delivery-flow/references/batch-splitting.md)。
- 各栈受影响集命令与全量触发条件：见 [affected-test-scope](skills/agile-delivery-flow/references/affected-test-scope.md)。
- 决策与风险协议：见 [director](commands/director.md) 的「决策与风险」节。

## 测试与评审门纪律

- 测试按受影响集跑，全量触发条件见 [affected-test-scope](skills/agile-delivery-flow/references/affected-test-scope.md)，并在证据里写原因。
- 变异门是条件门：业务规则、字段约束、状态机、金额权限或结果锚点触发时跑，分报变异覆盖率与变异检出率；触发判据、schema 与 runner 契约以 `autotest:test-design` 为唯一真相源。
- 敏感单元过门后由同一审查者二次确认，结论变化即作废返工。清单见 [agile-delivery-flow · 敏感单元二次确认自审](skills/agile-delivery-flow/SKILL.md)。

## 大批量与落盘纪律

- 大批量必须拆分：单元上限、依赖波次、并行三条件与最小提交见 [batch-splitting](skills/agile-delivery-flow/references/batch-splitting.md)，不在 README 复述。
- 交付卡必备：`INTENT.md` 必有；代码交付加 `PLAN.md` + `SUMMARY.md`；大批量加 `TASKS.md`；设计、决策、待办按需。主会话写卡，角色 agent 只产出内容。
- 需规落 `docs/requirements/`；story 契约与 feature 基线落 `docs/spec/epic-<kebab>/feature-<kebab>/`；交付设计 `DESIGN.md` 落交付卡，实现后以代码、DDL、OpenAPI 为准。
- 架构知识产物落项目地图声明的归属载体；字段级契约与列结构直接读代码、OpenAPI、模型代码或迁移脚本。
- 执行进度 `TASKS.md` 是唯一进度状态源；交付过程产物落 `.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`，过程文件永久保留。
- 代码提交带 `Task: <deliveryId>` trailer，`git log --all --grep` 可从代码反查交付目录。
- 长任务上下文预算与 quick 收尾固定步骤见 flow skill 与 [quick](commands/quick.md)。

## 自交接与并行隔离

- 交接：中断、失败循环不过或 guardian 上下文水位到阈值时写交接文件，统一落 `.claude/handoff/`；模板与配置见 guardian README。
- 并行隔离：并行单元用 Agent 原生 `isolation: "worktree"`，从基线提交起、只在自家分支提交并带 `Unit: <单元号>` trailer；构建 Gate 串行跑，rebase 后 `git merge --ff-only` 合入，链路内零 push。
- 完工自审与冲突喂回见 [batch-splitting](skills/agile-delivery-flow/references/batch-splitting.md)；并行单元报告缺「完工自审」节不得合入。
- 并行完工自审与冲突归属纪律参考开源项目 [swarm-forge](https://github.com/unclebob/swarm-forge) 的 handoff 协议设计。

## 收尾沉淀与工具访问

- 收尾知识沉淀判断（入口统一，收尾固定步骤，未做不算交付）：先汇总各角色附的「学习事件候选」+ 主会话一手观察；没有候选记「本轮无沉淀项」，有候选才加载 `harness:harness-self-improving` 判定与落点路由。
  - 派工要求：角色报告末附事件类型 + 一句事实 + 出处，只报不落盘；agent 不内置固定末节，由调用方按需在派工 prompt 要求（纪律见 `agile-delivery-flow` 收尾学习事件节）。
  - 判定口径：按五类学习事件（correction/refuted 全量、verified 过判据宁缺毋滥）+ 重复操作识别判定。
  - 落点：有则主会话落项目既有载体（memory / known-bad-patterns / 带日期前缀的 `.claude/todo/<YYYYMMDD>-<slug>.md`，零新载体），无则显式记「本轮无沉淀项」。
  - 项目 collaboration-contract 对收尾回写有特化约定则从之，未 init 标待确认、不阻塞。
- 工具访问与代码探索 CRG 优先：涉代码探索的 agent（general-agent / architect / java-developer / python-developer / go-developer / react-developer / vue-developer / spec-compliance-reviewer / code-reviewer / docs-reviewer / qa-designer / auto-tester）放开 MCP 访问。
  - 执行型（general-agent / java-developer / python-developer / go-developer / react-developer / vue-developer）默认继承主会话全部工具（含所有 MCP，新增 MCP 自动有权限）；auto-tester 用 `tools` 精确放开写测试所需工具与 code-review-graph MCP。
  - 不写文件型（architect / spec-compliance-reviewer / code-reviewer / docs-reviewer / qa-designer / uiux-reviewer）`disallowedTools` 禁 Edit、Write、NotebookEdit、Agent，其余含全部 MCP 继承。Bash 仍在，不改文件靠正文纪律约束，越权写由评审与提交门兜底；architect 的方案与 qa-designer 的测试设计、验收产出全文交主会话落盘，不落码。
  - 允许列表型（devops-engineer / product-manager / product-reviewer / security-developer / uiux-designer）只给 `tools` 列出的工具，不含 MCP。devops-engineer 与 security-developer 带写文件与 Bash（要落部署脚本、自验编译与测试）；product-manager 带 Write/Edit，限主会话指定的需求路径或 `proposals/` 子目录；product-reviewer 仍只读。
  - `omitClaudeMd` 与 `memory`：独立对抗评审型（code-reviewer / docs-reviewer / product-reviewer / uiux-reviewer）设 `omitClaudeMd: true` 避开项目上下文锚定，需要的规则由委派提示与项目 rules 文件补齐。角色 agent 均不设 `memory`，每个角色跑独立会话。
  - 结构性问题（找定义/调用关系/影响面/测试覆盖）先查 code-review-graph 图谱（显式传 `repo_root`，取值看项目 `AGENTS.md` 代码探索段，缺省项目根），未装/图谱未建回退 Grep/Read 不硬等。

## 提交纪律门禁（hook）

PreToolUse: Bash 上运行（Claude Code / ZCode 共用，`hooks/scripts/nexusops-host.sh` → `nexusops-plugins` 引擎 `commit --only commit-,signature-`）：`git commit` 前核对确定性交付纪律。

1. `debt-<域>-<3位序号>` 标记须在 `docs/debt/` 有对应详情文件。
2. `.claude/plans|todo/` 等过程产物不入库；交付卡 tracked，`attachments/` 由 .gitignore 排除。
3. `project.local.yaml` / `*.local` / `.env*` / `.mcp.json`（`.example` 豁免）机器私有配置不入库。
4. 署名身份核对（`signature-*`；AI 署名与会话 id 自动注入，不剥除）。
5. `target|dist|build|node_modules|__pycache/` 段仅提醒。

命中 → `permissionDecision: deny` + 逐项规则 ID（`commit-*` / `signature-*`）。CLI 或 Node 缺失时静默放行；引擎运行期错误按 `AGILE_DEV_DEBT_GATE_FAILURE_MODE`（open 静默 / strict deny）。规则细节见 CLI 仓 `docs/rules/commit/README.md`。
- SessionStart 健康探测：会话启动探测 nexusops-plugins CLI / Node 是否就绪。缺失时提示「提交纪律门空转」（additionalContext，非阻塞；会话启动与续接时各出现一次）。

## 交付卡守卫（hook）

PostToolUse 跑 `hooks/scripts/delivery-guard.sh`（检测逻辑在 `delivery-guard.mjs`，Claude Code / ZCode 共用），写盘后与提交后各核对一次：

- 交付卡目录名必须是 14 位时间戳（可带 `-<slug>`）；卡内文件先有 `INTENT.md`。
- `INTENT.md` 文头必须有 `title` 与 `status`（active/blocked/done），其余键缺失只提示。
- 卡根目录只放 INTENT/PLAN/SUMMARY/TASKS/DESIGN/DECISIONS/TODO/PRODUCT/TEST-DESIGN 与 `attachments/`、`design/`、`proposals/`；设计草稿放 `design/`，需求多方案放 `proposals/`，证据放 `attachments/`。状态文件由主会话独占写；agent 只能写 `design/`、`attachments/` 里自己的独占文件，不写共享文件。
- 写 `SUMMARY.md` 前必须有 `PLAN.md`；写 `attachments/` 前项目 `.gitignore` 必须已排除它。
- `docs/` 不得引用具体交付卡（只允许交付卡单向引用 docs）。
- 提交改了交付卡却缺 `Task: <id>` trailer，或 trailer 指向不存在的卡，会提示补正。

命中以反馈回会话（不拦写盘）：Claude Code 走 stderr，ZCode 走 additionalContext。卡结构以入口命令正文与这两个机检为准，不另设 reference。

确定性对账另跑 `scripts/delivery_audit.py`：核对目录与文头、提交可达性、TASKS 完成行、附件入库、Task trailer、SUMMARY 证据指针与测试计数（对照 JUnit 结果文件）、PLAN 文件范围。ERROR 只给结构事实，WARN 给可能漂移项；`/agile-dev:status` 消费它的 `--json` 输出。

## 派工守卫（hook）

PreToolUse 的 Agent / Task 跑 `hooks/scripts/dispatch-guard.sh`（检测逻辑在 `scripts/delivery_dispatch.py --hook`）：派 `agile-dev:*` 角色时核对 prompt 的六项必填与并行两节，缺项以 additionalContext 提示，不阻塞。手动校验：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/delivery_dispatch.py" --check [--parallel] < prompt.md
```

退出码 0 完整，1 缺项，2 用法错误。校验只查字段在不在，内容质量仍归主会话。

## 18 个角色

| agent | 角色 | 调用 | 干什么 |
| --- | --- | --- | --- |
| [general-agent](agents/general-agent.md) | 通用代理（兜底执行者） | `@agile-dev:general-agent` | 兜底：大代码库搜索（代码/配置/模式，CRG 图谱优先）/ 多文件分析（理解系统架构）/ 跨文件取证的复杂问题调研 / 多步任务执行 / 无专职开发代理的编码兜底（各栈 developer 与 auto-tester 落码之外的语言、脚本、配置改动）。任务不落在任一专职角色边界内、或需要跨库广搜与多文件归纳时用它；只调研执行不做判定，落到专职角色则指路 |
| [product-manager](agents/product-manager.md) | 产品经理（PM） | `@agile-dev:product-manager` | 脑暴设计需求、直接写需求文档（用户故事+Given-When-Then AC+业务规则与字段约束表+非目标；带 Write/Edit，限主会话指定路径或 proposals），多个 PM 分头出方案供对比 |
| [product-reviewer](agents/product-reviewer.md) | 产品评审员 | `@agile-dev:product-reviewer` | 独立会话对抗评审需求方案：质量五维加权评分（目标与价值/完整性含业务规则四查与字段约束表/一致性/可测性/范围边界）+ 规范质检（技术污染/AC 用户行为/用户故事主语/命名/文档体系） |
| [uiux-designer](agents/uiux-designer.md) | UI / 交互设计师 | `@agile-dev:uiux-designer` | 交互流程 / 线框布局 / 设计令牌与组件规格 / 状态机与浮层 / 响应式 / UX 文案 / a11y 设计；产设计规格与 `ui-states.json` 内容，不写代码 |
| [uiux-reviewer](agents/uiux-reviewer.md) | UI / UX 评审员 | `@agile-dev:uiux-reviewer` | 独立双模式评审：视觉（识图 + 五维 + 还原度 + 交互面覆盖）与 a11y 深审（WCAG 2.2 A/AA + 键盘/读屏）；只审给结论，不改设计不改码 |
| [architect](agents/architect.md) | 架构师 | `@agile-dev:architect` | 纯做架构：技术方案、API 契约、数据模型、技术决策、架构一致性 + 性能目标与热点路径 + 技术债与临时实现登记 + 前后端分工建议（前置：需规已过 product-reviewer 评审） |
| [java-developer](agents/java-developer.md) | 后端开发工程师 | `@agile-dev:java-developer` | Java DDD 四层（web/biz/domain/infra）+ API 落地 + 领域逻辑 + DB 落地，每批跑后端 Gate + 性能影响评估 |
| [python-developer](agents/python-developer.md) | 后端开发工程师（Python/FastAPI） | `@agile-dev:python-developer` | FastAPI 分层（api/service/repository/models/clients）+ pydantic 边界模型 + API 契约 + SQLAlchemy/Alembic + 异步正确性 + 可观测，每批跑 Python Gate + 性能影响评估 |
| [go-developer](agents/go-developer.md) | 后端开发工程师（Go） | `@agile-dev:go-developer` | HTTP/gRPC 服务 + CLI + worker/daemon：包边界、context、错误、并发、sqlc/pgx、可观测、优雅停机，每批跑 Go Gate + 性能影响评估 |
| [react-developer](agents/react-developer.md) | 前端开发工程师 | `@agile-dev:react-developer` | React 组件/页面/交互/状态/样式 + 可访问性 + 响应式，每批跑前端 Gate + 性能影响评估 |
| [vue-developer](agents/vue-developer.md) | 前端开发工程师（Vue） | `@agile-dev:vue-developer` | Vue 3 组合式 API 组件/页面/交互 + 状态管理（Pinia）+ 可访问性 + 响应式，每批跑前端 Gate + 性能影响评估 |
| [security-developer](agents/security-developer.md) | 安全开发工程师 | `@agile-dev:security-developer` | 敏感能力安全实现/加固、漏洞修复。按 security:secure-coding 攻击面防御清单逐面落地；安全测试/渗透发现的问题由它修 |
| [spec-compliance-reviewer](agents/spec-compliance-reviewer.md) | 需求合规审查员 | `@agile-dev:spec-compliance-reviewer` | 对照需规 + story 契约 + 交付设计独立审实现「恰好等于基准」。漏做/多做（未被要求的功能一律删）/走样，FAIL 返工重审。两段式评审第一段 |
| [code-reviewer](agents/code-reviewer.md) | 代码审查员 | `@agile-dev:code-reviewer` | 独立会话对抗性 review、PR 审查，多角色（研发/SRE）+ 测试质量 + 编码层性能纪律核对（性能敏感 diff 必须留下结论；量化验证归性能专项）。两段式评审第二段（工程质量） |
| [docs-reviewer](agents/docs-reviewer.md) | 文档与知识库审查员 | `@agile-dev:docs-reviewer` | 独立会话只读审查 `docs/` 知识文档：准入与归位、断言可核（`file:line`）、保鲜元数据、索引与格式、深度契约、交付沉淀对账。交付收尾 `docs/` 有改动时派，block 项必改。`disallowedTools` 禁 Edit/Write。 |
| [qa-designer](agents/qa-designer.md) | 测试设计师（守门只读） | `@agile-dev:qa-designer` | 测试设计 + 链尾验收：前置产 TEST-DESIGN.md 与 AC 样例，后置对照设计核验 + Gate5/6 与覆盖矩阵。`disallowedTools` 禁 Edit/Write。 |
| [auto-tester](agents/auto-tester.md) | 自动化测试工程师（补测落码一体） | `@agile-dev:auto-tester` | 按覆盖率/AC 缺口分层补测：判层（单元/接口/UI/BDD e2e 三链口径）→ ROI 排队 → 补测设计 → 直接落测试码 + 自验（py_compile/collect-only/Gate5 受影响集），复用既有 AO/Service/Factory/Model，全程遵循 autotest-loop 机制（判层/ROI/防退化门 + `code-quality:quality-metrics` 度量硬门）；用户明说补测试时作为链尾补测棒接入 |
| [devops-engineer](agents/devops-engineer.md) | DevOps 工程师 | `@agile-dev:devops-engineer` | 部署/发布、环境健康验证、配置/密钥、CI/CD、监控、回滚 |

UI 设计与评审角色在本插件：`@agile-dev:uiux-designer` / `@agile-dev:uiux-reviewer`；`/agile-dev:ui` 调度它们。`ui` 插件只提供 `ui-design` / `design-system` / `ui-states` / `a11y` 方法论与资产。

## 用法

```
/agile-dev:director 这个需求从设计做到上线，你来安排
@agile-dev:general-agent 查下项目里权限校验都在哪做的、怎么串起来的
@agile-dev:product-manager 这个需求脑暴下，给我出个方案
@agile-dev:product-reviewer 这段需求文档评审下，质量/规范/业务规则都给个结论
@agile-dev:uiux-designer 这个页面帮我出线框 + 设计令牌
@agile-dev:uiux-reviewer 评下登录页的视觉规范，设计稿和实现截图都给你
@agile-dev:architect 这段定稿需规/契约帮我出技术方案
@agile-dev:java-developer 按 plan 实现 user-login 接口（DDD 四层）
@agile-dev:python-developer 按 plan 实现 user-login 接口（FastAPI 分层）
@agile-dev:go-developer 按 plan 实现 user-login 接口（Go 服务端）
@agile-dev:security-developer 给登录接口补安全防御（防注入/CSRF/安全头）
@security:verifier 本次上线内容做安全验收 + 越权抽查
@agile-dev:react-developer 实现登录页组件，对照 uiux-designer 的线框
@agile-dev:code-reviewer 看下当前分支的 diff 有没有问题
@agile-dev:docs-reviewer 审下这次改动涉及的 docs/ 文档和知识库对账
@agile-dev:uiux-reviewer 审下登录页的可访问性，键盘和读屏能不能用
@agile-dev:qa-designer 核下 epic-x 这些 AC 的测试覆盖
@agile-dev:auto-tester 把 order 模块的覆盖率缺口按层补齐
@agile-dev:devops-engineer 验下 user-service 起没起、健康检查过没过
```

agent 按各自引用的方法论 skill（`product-design:` / `ui-ux-pro-max:` / `frontend-design:` / `impeccable:` / `java:` / `react:` / `autotest:` / `code-review:` / `tdd:` / `ui:` 等）+ 项目 rules 机制规则（项目初始化已实例化填实，agent 运行时只读项目版、不加载 project-harness skill 骨架）工作，产出 markdown。

## 角色分工边界

- general-agent 是兜底不是抢活：只在任务不落任一专职角色边界内、或需要跨库广搜/多文件归纳时派它（路由优先判专职角色，都匹配不上才落兜底）。它只做调研与执行、不做判定。调研过程中发现任务其实归某专职角色（要出方案/要判定/要写 Java/Python/Go/React/Vue 业务代码/要落测试码），如实指路，不硬扛；专职开发代理（java/python/go/react/vue-developer、auto-tester 补测落码）之外没有匹配的编码/改文件任务由它兜底执行。已知确切路径的单文件读取直接 Read，不必派它。
- 总监是总入口、design 是需求设计直跳：/agile-dev:director 判任务性质选派角色、编排完整链路（技术链：门控语义与 design 一致，编排全在主会话层，PO 调 PM 也由主会话承担）；/agile-dev:design 是用户跳过总监路由、直入需求设计链的快捷方式。
- 主会话当 PO 管、PM 写、reviewer 审：/agile-dev:design 里主会话扮演 PO。管理调度 + 汇总定稿 + 拍板（不亲自写需求文档，归 PM）；product-manager 直接写需求文档（限指定路径或 proposals）；product-reviewer 独立对抗评审需求方案（质量五维加权评分 + 产品视角红线 + 文档体系）。
- architect 纯做架构：需求侧评审（质量/规范/业务规则四查）全归 product-reviewer（design 链内闭环）；architect 只做技术转化。技术方案/API 契约/数据模型/技术决策/架构一致性，技术链由 director 主会话编排（按 architect 的方案与分工调度 developers）。
- 设计工艺归 uiux-designer：交互/浮层与确认规格/线框/令牌/组件规格/状态机文案。需求文档只写到产品行为层（"用户要能做 X"），视觉/交互细节移出给 uiux-designer。浮层与瞬态态（弹窗/确认/Toast/离开拦截）是设计交付面，不是实现细节；载体一律组件库 AlertDialog/Dialog，禁原生浏览器弹窗。
- uiux-designer 产、uiux-reviewer 审：设计工艺（交互/线框/令牌/组件规格）归 uiux-designer 产出；uiux-reviewer 独立会话双模式审。视觉评审（五维加权评分 + 还原度双图对比 + 可执行改法）+ a11y 深审（WCAG POUR 逐条 / 键盘 / 读屏走查，按 `ui:a11y` 清单执行）。
- 安全分工（写码在敏捷，核验/渗透在 security）：
  - 写安全代码/修漏洞归 agile-dev:security-developer（必载 `security:secure-coding` 防御清单）。
  - 例行安全核验（安全验收/越权抽查/修后回归/漏扫甄别，自家项目、高频）归 security:verifier。
  - 攻击性渗透/红队/完整复验归 security:pentester（授权三要素门槛）。发现的问题都交 security-developer 修，轻量回归归 security:verifier、完整复验归 security:pentester。
  - code-reviewer 审查取 security 防御清单作对照、不落码。
- a11y 三层分工：uiux-designer 设计期考虑（对比度目标/焦点顺序）、react-developer 编码自查（语义化/键盘）、uiux-reviewer 独立深审实现（a11y 模式：WCAG 合规 + 组件级改法）。code-reviewer 不审 UI 还原/a11y（归 uiux-reviewer）。
- 前后端拆开：java-developer 管 Java DDD/API/DB，python-developer 管 FastAPI 分层/边界模型/异步，go-developer 管 Go HTTP/gRPC/CLI/worker，react-developer 管 React/交互/a11y。后端按项目技术栈选 java、python 或 go-developer，与前端按 architect 的 API 契约对接。

## 角色分工边界（性能与交付链）

- 性能三层分工：
  - architect 在交付设计定性能目标与热点路径（需规 AC 有量化指标时照抄；不自行拍目标；固定表格写目标 + 三要素 + 出处，作为性能专项输入依据）。
  - developer 每批必做性能影响评估、判定为「有」加载各栈性能 coding skill 处理。
  - code-reviewer 核编码层性能纪律留痕与热点标注。
  - 编码层「怎么写才快」归各栈性能 coding skill，架构扩容归 architect。
- 性能测试（专项）：压测 / 负载 / 基线验证由性能专项按发布 / 里程碑 / 热路径变更节奏执行（定位用 `/performance:analyze`，量化验证用 `/performance:test`）；交付侧在交付设计留依据、在交付说明列「待专项验证」项。
- 技术债允许欠、不允许无账：architect 在 story 契约出技术债索引、交付设计出临时实现细节，developer 现场留 `debt-<域>-<3位序号>` 标记并在报告列出条目，主会话跑 `nexusops-knowledge docs new debt` 登记详情，code-reviewer 核对标记 ↔ 详情文件一对一（固定小节经 `docs check` 校验），director 过门前核账；无账临时实现按隐藏债返工，补登后才过门。
- 两段式评审：spec-compliance-reviewer 审合规（漏做/多做/走样，实现是否恰好等于需规/契约/交付设计）先行，code-reviewer 审工程质量（安全/性能/架构/测试质量）随后。合规没过质量评审白做；评审发现问题喂回同一个 developer 修后原审查者重审。
- 交付链闭环：/agile-dev:director 先过需求基线门（技术链只认定稿需规 story，todo / TASKS.md / interface-contract / 设计稿不顶替；无基线先走产品链补产），再定性路由。
  - 主会话当 PO 调度 PM（脑暴/写需求）→ PO 汇总定稿 → product-reviewer（产品评审+业务规则）→ architect（技术方案：story 契约 + 交付设计；核心链路产结果锚点：产物与消费方 | 证据类型 | 可破坏点）。
  - 测试设计（qa-designer 按 `autotest:test-design` 产 TEST-DESIGN.md 并映射结果锚点；命中 Gate6 触发条件时同批产 ac-examples.json，有锚点时含结果变异样例）→ java/react（实现）→ spec-compliance-reviewer（合规门）→ code-reviewer（质量门）。
  - devops-engineer（部署/健康）→ qa-designer（验收：对照设计 + Gate5；触发时跑 Gate6 样例值变异与结果变异，分报变异覆盖率与变异检出率；定稿聚合业务链路覆盖矩阵落 feature 基线；用户明说补全测试接 auto-tester 补测棒）→ 收尾知识沉淀判断（Self-Improving 学习事件）。
  - 敏感路径八类单元在各门 PASS 后追加二次确认自审。

## 可选外部 skill 依赖（增强非必需）

uiux-designer / uiux-reviewer / react-developer / vue-developer 引用的 `ui-ux-pro-max`（设计参考库）、`frontend-design`（视觉审美主张）、`impeccable`（设计迭代/检测：bolder/critique/audit/polish 等，按需加载）、`vercel-composition-patterns` / `vercel-react-best-practices`（React 深度）是可选增强插件（本 marketplace 均已收录）。

装了设计决策更丰富，没装则按通用方法做、不报错（agent 已条件式加载）。

uiux-reviewer（a11y 深审模式）引用的 `ui:a11y`（WCAG 审查执行清单）与其浏览器实操依赖 `chrome-devtools-mcp`（Chrome DevTools CLI + 调试 skill；插件默认不启用，需要 MCP 形态时项目级 `.mcp.json` 自配）也都是本 marketplace 内已收录插件（`/plugin install ui@nexusops-plugins`、`/plugin install chrome-devtools-mcp@nexusops-plugins`），装了按清单执行、未装如实标注按通用方法。

- 交付链核心依赖（autotest、code-quality、code-review、tdd、product-design、ui、devops、security、harness、architecture、diagramming、db）在 `plugin.json` 的 `dependencies` 声明，随安装带入。
- 语言栈插件（java / python / go / react / vue）不在依赖内，按项目实际栈执行 `claude plugin install <栈>@nexusops-plugins --scope project` 后 `/reload-plugins`；栈核心 skill 缺失时角色停下给同款安装命令。
- 其余被引用的 skill（ui-ux-pro-max、frontend-design、impeccable、vercel-*、antd、lucide-icons、chrome-devtools-mcp、incident、performance、web、code-review-graph）本 marketplace 均已收录，按条件加载、未装如实标注。

## agent 读项目 rules

本插件 agent 是 project-context 角色 agent（非通用方法论 skill）：跑在具体项目里时加载项目 rules（verification-gates 拿真实 Gate 命令、known-bad-patterns 拿项目红线精选。其索引指向 `.claude/pitfalls/<stack>-pitfalls.md` 完整清单、collaboration-contract 拿协作契约）。

这些机制 rules 是 agent 运行时的唯一机制真相源。项目初始化已把 `harness:project-harness` skill 的方法论骨架实例化填实到项目（Gate 命令填真实值、踩坑填项目实情）。

机制类规则存在则读、缺失如实标待确认、不凭记忆、不阻塞；栈通用方法论仍在各自引用的 skill 里不丢。详见仓库 `.claude/rules/known-bad-patterns.md` 反模式一例外条款。
