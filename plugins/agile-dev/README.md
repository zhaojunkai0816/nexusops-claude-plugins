# agile-dev

敏捷交付编排：17 个交付角色 agent，加 director / design / ui / quick / design-system / ui-audit 六个手动入口与只读的 status。角色可 `@agile-dev:<role>` 独立调；入口由主会话编排，调度与落盘都在主会话层。

## 入口

| 入口 | 用来做什么 |
| --- | --- |
| `/agile-dev:director` | 一站式交付：判任务性质、选派角色、编排需求到验收全链，大批量拆批并行 |
| `/agile-dev:design` | 需求设计：调度 product-manager 产需规，过 product-reviewer 评审后定稿 |
| `/agile-dev:ui` | UI 设计：经 ui 能力准备设计资产，调度 uiux-designer 产设计规格，按需评审 |
| `/agile-dev:quick` | 小改动直做：主会话按架构 / 实现 / 测试三节点执行，不派角色 |
| `/agile-dev:design-system` | 一次性专项：设计系统初始化、重构、优化与治理（调 `ui:design-system`） |
| `/agile-dev:ui-audit` | 一次性专项：项目级 UI 视觉、无障碍与实测审计（调 `ui:ui-review` / `ui:a11y`） |
| `/agile-dev:status` | 只读查交付卡进度与对账结论，给下一步命令 |

```
/agile-dev:director 这个需求从设计做到上线，你来安排
/agile-dev:design 这个需求帮我出规范需规，想要两套方案对比
/agile-dev:ui 重设计订单列表页，先出交互面清单和设计规格
/agile-dev:quick 把订单导出接口的分页参数加上，顺手补单测
/agile-dev:design-system 给这个项目从零建立设计 Token 和组件规范
/agile-dev:ui-audit 审一遍全部后台页面的视觉和无障碍
/agile-dev:status 20261210120000-order-export
```

## 17 个角色

| agent | 角色 | 干什么 |
| --- | --- | --- |
| [product-manager](agents/product-manager.md) | 产品经理 | 脑暴需求方案、写需求文档（epic / feature / story 三层） |
| [product-reviewer](agents/product-reviewer.md) | 产品评审员 | 独立评审需求质量与规范 |
| [uiux-designer](agents/uiux-designer.md) | UI / 交互设计师 | 调 `ui` 能力出交互、线框、令牌、组件规格、状态契约，不写码 |
| [uiux-reviewer](agents/uiux-reviewer.md) | UI / UX 评审员 | 调 `ui` 能力做视觉与还原度评审、WCAG a11y 深审 |
| [architect](agents/architect.md) | 架构师 | 技术方案、接口契约、数据模型、技术决策 |
| [java-developer](agents/java-developer.md) | Java 后端开发 | DDD 四层实现、API 与 DB 落地 |
| [python-developer](agents/python-developer.md) | Python 后端开发 | FastAPI 分层、pydantic、SQLAlchemy / Alembic |
| [go-developer](agents/go-developer.md) | Go 开发 | HTTP / gRPC、CLI、worker、sqlc 数据层 |
| [react-developer](agents/react-developer.md) | React 前端开发 | 组件、页面、交互、a11y |
| [vue-developer](agents/vue-developer.md) | Vue 前端开发 | Vue 3 组件、页面、Pinia、a11y |
| [security-developer](agents/security-developer.md) | 安全开发 | 敏感能力安全实现与漏洞修复 |
| [spec-compliance-reviewer](agents/spec-compliance-reviewer.md) | 需求合规审查 | 实现是否恰好等于需规、契约与交付设计 |
| [code-reviewer](agents/code-reviewer.md) | 代码审查员 | 独立对抗性代码审查 |
| [docs-reviewer](agents/docs-reviewer.md) | 文档与知识库审查 | docs/ 准入、断言、保鲜、结构与沉淀对账 |
| [qa-designer](agents/qa-designer.md) | 测试设计师 | 编码前测试设计、链尾验收与覆盖核对（只读） |
| [auto-tester](agents/auto-tester.md) | 自动化测试 | 按覆盖率 / AC 缺口补测并落测试码 |
| [devops-engineer](agents/devops-engineer.md) | DevOps | 部署、健康验证、配置、回滚 |

## 交付链

- 需求到交付：需求基线 → 产品与设计 → 测试设计 → 开发 → 合规 / 质量评审 → 部署 → 验收 → 收尾。阶段门控与产物落点见入口命令正文。
- 交付卡落 `.claude/delivery/<时间戳>-<slug>/`；需规与契约落 `features/features.json` 与 `features/<epic>/<feature>/contract.json`。`INTENT / PLAN / DESIGN / DECISIONS / SUMMARY` 是交付核心文档；`delivery.json` 只跟踪执行状态，`TASKS.md` 由脚本生成。由 hook 与 `scripts/delivery_audit.py` 机检。
- 大批量拆分、依赖波次、worktree 并行与最小提交见 `agile-dev:agile-delivery-flow` 的 `references/batch-splitting.md`。
- 测试按受影响集跑，全量触发条件见 `agile-dev:agile-delivery-flow` 的 `references/affected-test-scope.md`。
- 决策与风险、敏感改动二次确认、收尾固定动作见 `agile-dev:agile-delivery-flow`。
- Feature 级 UI 状态契约（`ui-states.json`）的落点、生命周期与产消分工见 `agile-dev:agile-delivery-flow` 的 `references/ui-artifact-integration.md`。

## 跨插件边界

- 安全：写安全代码与修漏洞归 `security-developer`；例行核验归 `security:verifier`，渗透归 `security:pentester`。发现的问题都交 `security-developer` 修。
- 评审：合规门 `spec-compliance-reviewer` 先行，质量门 `code-reviewer` 随后。合规没过，质量评审白做。
- UI 与 a11y：设计方法与判据归 `ui` 插件（`ui:ui-design` / `ui:ui-review` / `ui:a11y`）；流程角色 `uiux-designer` 派发设计、`uiux-reviewer` 派发评审并映射阶段门；Feature 级 UI 状态契约与校验归本插件 `agile-dev:ui-states`；`code-reviewer` 不审 UI 与 a11y。
- 性能：`architect` 定目标与热点，developer 每批做影响评估，`code-reviewer` 核编码层纪律；压测量化归 `performance` 插件。
- 技术债：`architect` 出索引，developer 现场留 `debt-<域>-<序号>` 标记，主会话登记 `docs/debt/`，`code-reviewer` 对账。
- 文档：交付内变更审查归 `docs-reviewer`；项目级知识库治理归 `/better-project:knowledge`。

## 安装与依赖

- 安装：`claude plugin install agile-dev@nexusops-plugins --scope project`。本插件带 hook，项目级启用，不在用户级全局开。
- 核心依赖在 `plugin.json` 的 `dependencies` 声明，随安装带入：autotest、code-quality、devops、security、ui、code-review、tdd、product-design、better-project、architecture、diagramming、db。
- 语言栈插件（java / python / go / react / vue）按项目实际栈单独安装，装完 `/reload-plugins`。
- 可选增强：`ui-ux-pro-max`、`frontend-design`、`impeccable`、`ui-style-presets`、`lucide-icons`、`playwright-cli`、`chrome-devtools-mcp`、`webapp-testing`、`vercel-composition-patterns`、`vercel-react-best-practices`。由角色按任务动态加载，未装按通用方法做，不报错。
- 质量三库 crapper / dryer / mutator 缺失时，评审与补测停止给结论。

## 机制

- 提交纪律门（PreToolUse: Bash）、交付卡守卫（PostToolUse）、派工守卫（PreToolUse: Agent）随插件启用。行为与规则见 `hooks/`、`scripts/` 与团队 CLI 文档，本 README 不复述。
- 对话启动做 CLI / Node 健康探测，缺失时提示「提交纪律门空转」，不阻塞。

## 排障

- 入口或角色不出现：确认项目 `.claude/settings.json` 的 `enabledPlugins` 启用了 `agile-dev`，装完重开会话。
- 规范自查标「未加载」：必载方法论所在插件没装齐，按 skill 名的插件前缀补装；补装前按通用方法执行，并把缺的 skill 列为待确认点。
- 评审或补测因质量三库缺失停止：按 `code-quality:quality-metrics` 装 crapper / dryer / mutator 后重审；这一轮记 `SKIP(未验)`，不算 PASS。
- 交付卡结构提示：按提示改目录名、补 `INTENT.md` 文头或 `.gitignore` 行。提示不拦写盘，但不过门不提交。
- 角色报「项目未 init」：先跑项目初始化入口实例化项目 rules；缺失期间角色标待确认、不凭记忆。

## 项目 rules

角色 agent 是 project-context agent：运行时读项目 `.claude/rules/` 的机制规则（门控命令、踩坑对照、协作契约）。存在则读，缺失如实标待确认、不阻塞。方法论 skill 自带通用规则，不丢。
