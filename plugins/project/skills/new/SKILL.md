---
name: new
description: 团队项目初始化标准——后端 Java/Python(FastAPI) 技术栈与版本基线、前端初始化配置清单（React/Vue/纯前端无框架）、UI 组件库选型（未确定默认 shadcn/ui，禁手搓）、pytest 自动化测试必配清单、镜像与运行时基线。当用户要「新建项目、初始化项目、搭骨架、搭脚手架、初始化后端、初始化前端、初始化纯前端、原生前端、无框架前端、搭自动化测试项目、搭 autotest、新项目技术选型、用什么框架什么版本、基础镜像选什么」时使用。 不要用于：已有项目写代码的方法论（后端分层查 java:ddd-code-style / python:python-coding-method、前端查 react:react-coding-method / vue:vue-coding-method、测试查 autotest:pytest-api-autotest）、Dockerfile/compose 完整规范与模板（查 devops:docker / devops:deploy）、AI 上下文初始化（/ainmm:initialize）、需求设计（/agile-dev:design）。
---

# new —— 团队项目初始化标准

> 本 skill 只给**标准清单**（What：用什么栈、钉什么版本、必配什么）；**怎么写代码**（How）归各栈 skill——分层归 `java:ddd-code-style` / `python:python-coding-method`、AO 四层归 `autotest:pytest-api-autotest`、组件写法归 `react:react-coding-method` / `vue:vue-coding-method`。初始化时先按本 skill 定骨架，编码时再按需加载对应栈 skill，本 skill 不复制它们的内容。

> 版本随升级窗口演进——升级时改本插件 reference 发版，不在单个项目里现场漂移。

## 初始化边界（只搭骨架与基础设施，禁业务代码）

初始化只交付「能让项目跑起来并接住后续开发」的地基；业务功能一律留给需求开发（`/agile-dev:director`）。

- **允许落**：构建/依赖/配置（pom/package.json/pyproject、lock、tsconfig、lint 与注释门配置、Dockerfile/compose）、分层与模块目录（空目录用 `.gitkeep`）、框架装配（启动入口、路由汇总、中间件、统一响应/异常、日志、配置加载、DB 连接与会话、迁移基线）、**必配基础组件**（自动化测试 AO 基类·fixtures·数据工厂·断言/allure 工具·env_config、前端按选定 UI 库的基础组件与请求封装、健康检查）、应用壳/欢迎页。
- **禁止落**：任何业务代码——业务实体/领域模型/业务表与业务种子、业务 API/Service/Repository 实现、业务页面/组件、业务用例与 BDD feature，以及 `users`/`todo`/`order` 之类示例业务模块。示例只用于理解分层，**不落盘**。
- **唯一允许的接口 = 健康检查**（Java `actuator/health`、FastAPI `/health`）；冒烟只验证编译/启动/健康检查/测试空跑，不验证业务功能。
- 初始化结束时业务目录为空是**正确状态**，不是未完成。

## 步骤 1：确认部件与技术栈

必须用 AskUserQuestion，禁纯文本问/禁瞎猜。用 AskUserQuestion 问清：

- ①这次初始化哪些部件（后端 / 前端 / autotest / 镜像部署）；
- ②技术栈是什么（后端 Java 还是 Python/FastAPI、前端 React / Vue / 纯前端无框架、DB 用什么、UI 组件库用什么）。

用户没明确就**先问再做**，禁止默认或猜——技术栈选错全盘返工。

## 步骤 2：确认版本基线

必须用 AskUserQuestion，未确认禁编码/禁落盘。读对应 reference 的版本基线，**把各部件版本表完整呈现给用户逐项确认**——推荐选项为「按团队基线」，备选为「指定偏离（请说明要改的项）」/「暂缓该部件」。用户确认后才进入下一步；基线项也不许默认暗落。用户提出偏离时，明确记录偏离项、影响与风险，再按确认结果执行。

## 步骤 3：落骨架

Java 后端与部署/autotest 部件走模板渲染，其余栈按 reference 对表。

   - **Java 后端**：先 `--dry-run` 看文件树、变量替换表与模板版本（输出含 `project@X.Y.Z`），确认后落盘：
     ```bash
     python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" render \
       --stack java --parts backend \
       --project-name <name> --group-id <group> --out <项目根> --dry-run
     ```
     去掉 `--dry-run` 执行（版本基线偏离用 `--set KEY=VALUE` 传入）。
   - **部署 / autotest 部件**（用户选中时才拉）：第二次调用按选中条目追加到同一项目根，CLI 自动续渲；同路径冲突即失败：
     ```bash
     python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" render \
       --item dockerignore --item docker-java --item nginx-web --item compose --item deploy --item autotest \
       --project-name <name> --out <项目根>
     ```
   - **模板版本**：渲染输出与 `.scaffold.json` 记录 `sources.<project|templates>.version`；收尾把所用模板版本写进交接报告（`project@X.Y.Z` / `templates@X.Y.Z`），后续 `diff/update` 才能对照。
   - **模板源解析顺序**：`--source` > 环境变量 `NEXUSOPS_SCAFFOLD_SOURCE` / `NEXUSOPS_TEMPLATES_SOURCE` > 项目 `project.local.yaml` 的 `REPO_NEXUSOPS_PROJECT_SCAFFOLD` / `REPO_NEXUSOPS_TEMPLATE_LIBRARY` > 插件 `references/scaffold-sources.yaml`。
     - `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/project/scripts/scaffold.py`。
     - **拉不到源或渲染失败 → 停下如实报错，禁凭记忆手敲模板。**
   - **Python / React / Vue / vanilla**：模板库尚未收录，按对应 reference 逐项对表落骨架（同样只落骨架与必配基础组件）。
   - **前端设计系统（前端部件必做）**：
     - 按 [design-tokens](../../references/design-tokens.md) 落根 `design-tokens.json`（值来自 DESIGN.md / 预设卡；DESIGN.md 不复制值），原样拷贝 `"${CLAUDE_PLUGIN_ROOT}/scripts/design-tokens.mjs"` 到项目 `scripts/`，生成 `src/styles/generated/`。
     - 按 [design-lint](../../references/design-lint.md) 落 `eslint.design-rules.mjs` 并接入 `eslint.config.js`。
   - 按「初始化边界」只落骨架与必配基础组件，**不写任何业务代码**。

## 步骤 4：冒烟验证

   - Java 后端：`mvn validate`（注释门）+ `mvn compile` + 起 health 接口。
   - Python 后端：`uv sync` + `uv run ruff check .` + `uv run mypy src` + 起 `/health`。
   - 前端：`pnpm dev` 打开页面。
   - autotest：`uv sync`（首次生成并提交 `uv.lock`）+ `uv run ruff check .` + `uv run pytest --collect-only`，后端没起时 conftest 探测 skip 全绿（exit 0）+ `uv run pre-commit run --all-files` 全绿。
   - 渲染过的项目先跑 `scaffold.py verify --dir <项目根>` 扫残留；再按渲染的 stack/条目分别加 `--stack` / `--item` 跑冒烟。

## 步骤 5：质量度量 CLI 检查

必做，机器级一次装多项目复用。跑 `nexusops-rules metrics doctor`（需 CLI ≥ 0.11.0）——检查默认目录 `~/.nexusops/tools`（`NEXUSOPS_HOME` 改根、`QUALITY_TOOLS_DIR` 改工具目录）下 `crapper/`、`dryer/`、`mutator/` 三库齐备（mutator 必须与 crapper 同级）、项目 `.gitignore` 含 `.metrics/`。

   - `[缺失]` 跑 `nexusops-rules metrics install`（CLI ≥ 2.2.0）自动补齐，CLI 不可用才手工 clone——网络不通即报阻塞，不继续初始化。
   - 三库是质量硬门必需依赖，不降级、不跳过。布局与调用细节以 `autotest:quality-metrics` 为准，本步只带最小动作。

## 步骤 6：全局架构篇（条件步，料齐即产）

扫项目已有业务文档（PRD/backlog/原型/需求文档）。

   - **有业务文档 → 先加载 `architecture:explore`**（强制共享门：`architecture-contract` + `evidence-model` + `diagramming:diagram-format-selection`），初始化阶段无业务代码按目标态蓝图建模（节点 `state=proposed/target`）。
   - 出 L1 系统上下文 + L2 容器/模块视图，图源按 `diagramming:diagram-format-selection` 选型落盘。
   - 再按 `ainmm:ainmm-knowledge` 的 agile-docs-layout「全局架构篇产出规约」的落点/内容最低集落 `docs/architecture/`（技术标准引用本 skill references 不重写 + 业务全景撑领域划分/边界/横切决策；目录未建则首篇落盘即建）。
   - **architecture / diagramming 未装或加载失败 → 不硬写纯文字清单**，交接语标注「架构方法论未接入，全局架构篇待 architect 补产（需启用 architecture + diagramming 插件）」。
   - **没有业务文档 → 跳过不硬产**（空壳复述标准无价值），交接语标注「全局架构篇待首个需规时由 architect 补产」。

## 步骤 7：交接

骨架落地后指路——编码加载对应栈 skill；AI 上下文（AGENTS.md/rules/CRG）跑 `/ainmm:initialize`；后续交付走 `/agile-dev:director`。

## 部件速查

| 部件 | reference | 一句话标准 |
| --- | --- | --- |
| 后端 Java | [references/java.md](../../references/java.md) | Java 25 + Boot 4.1 + MyBatis-Plus 3.5(boot4) + MapStruct + PostgreSQL 18/Flyway 12 + springdoc 3，DDD 五模块 + Checkstyle 注释门（C1–C10） |
| 后端 Python | [references/python.md](../../references/python.md) | Python 3.13 + uv + FastAPI + pydantic v2 + SQLAlchemy 2.0 + Alembic + ruff/mypy strict，api/service/repository/models/clients 分层 + ruff `D` docstring 门 |
| 后端 Go | [references/go.md](../../references/go.md) | Go 1.26 + net/http（+Chi 按需）+ sqlc/pgx + slog + Prometheus + 标准库 testing，cmd/internal/pkg 骨架 + gofmt/vet/-race；Go 骨架不由模板库渲染，按 reference 与 `go:` skill 手工搭建 |
| 前端 React | [references/react.md](../../references/react.md) | Node 24 + pnpm + Vite 8 + React 19 + TS 6 + Tailwind 4 + vitest 5；UI 库未确定默认 shadcn/ui（禁手搓）+ eslint-plugin-jsdoc 注释门 |
| 前端 Vue | [references/vue.md](../../references/vue.md) | Node 24 + pnpm + Vite 8 + Vue 3.5 + TS 6 + vue-router 5 + pinia 4 + element-plus + Tailwind 4 + vitest 5；UI 库未确定默认 element-plus（禁手搓）+ eslint-plugin-jsdoc 注释门 |
| 前端纯静态（无框架） | [references/vanilla.md](../../references/vanilla.md) | Node 24 + pnpm + Vite 8 + TS 6 + Tailwind 4 + 原生 DOM/Web Components + vitest，不用 React/Vue + eslint-plugin-jsdoc 注释门 |
| 前端设计系统 | [references/design-tokens.md](../../references/design-tokens.md) + [references/design-lint.md](../../references/design-lint.md) | 根 `design-tokens.json` 单一真相 + 生成物漂移门 + 设计红线 eslint；前端部件必做 |
| 自动化测试 | [references/autotest.md](../../references/autotest.md) | py3.13 + uv 管包（强制）+ pytest 9 + allure-pytest + pytest-bdd + DB 驱动，AO 骨架（BaseAO / ApiReply / 断言族 / DB 只读断言 / poll / Fake / BaseFactory / BasePage / Model 基类，业务不落）+ BDD 集中装配 + pre-commit ruff 门禁（行宽单处配置） |
| 镜像/部署 | [references/images.md](../../references/images.md) | temurin 25-jre 非 root + 宿主构建只 COPY + compose + PG 18 |

## 红线

- **禁**初始化阶段实现业务代码——只落骨架、必配基础组件与健康检查；业务实体/表/接口/服务/页面/用例一律留给需求开发（边界见「初始化边界」节）。
- **禁**技术栈/部件未经用户确认就动工——前端 React/Vue/纯前端、UI 组件库、DB 选型等分叉项必须先问，瞎猜选错全盘返工。
- **禁**跳过 AskUserQuestion 确认版本基线——**整个版本基线必须用 AskUserQuestion 呈现给用户逐项确认后才可编码/落盘**；基线项也不许默认暗落。
- **禁**搭骨架时把必配项降为「按需补」——各 reference 的「必配」清单是硬要求，标注「按需」的才可省。
- **禁**现场漂移版本基线——项目确需偏离（换 DB、换框架）先向用户确认，并把偏离记入项目 README/AGENTS.md；基线本身要改则改本插件发版。
- **禁** Python 项目用 poetry / pip / black / isort / flake8——工具链固定 **uv + ruff**；存量项目必须迁移，不提供「保留偏离」选项。
- **禁**把各栈编码方法论复制进本 skill——真相源在各栈 skill，本 skill 单向引用。
- **禁**现场改注释门规则——`checkstyle-comments.xml` 只从 `java:java-coding-style` 原样拷贝；规则要变先改插件发版。
- **禁**关注释门：Java Checkstyle / 前端 `eslint-plugin-jsdoc` / Python ruff `D` 一律开，违规即 Gate1 红；确需放宽按规则精确 ignore，不关整族、不加 skip。
- **禁**前端设计令牌只写在 DESIGN.md 或手写进 CSS——值只在根 `design-tokens.json` 与生成物里，生成物禁手改。
- **禁**设计红线只写文档不落 eslint——可机器判定的设计约束必须进项目 `eslint.design-rules.mjs`，Gate1 强制。

## Checklist（初始化完一个部件时）

- [ ] 只落骨架与必配基础组件 + 健康检查，无业务代码（业务目录为空是正确状态）。
- [ ] 部件、技术栈、UI 组件库经 AskUserQuestion 确认。
- [ ] **版本基线经 AskUserQuestion 逐项确认**（含所有默认基线项），无「默认暗落」。
- [ ] 必配清单全绿（依赖 + 配置文件 + 目录骨架），无「按需补」注释残留。
- [ ] Java 部件注释门已落：`checkstyle-comments.xml` 原样拷贝 + pom 绑 `validate`，`mvn validate` 零违规。
- [ ] 前端部件注释门已落：`eslint-plugin-jsdoc` 已配，导出函数 / hook / 组件 / 类 JSDoc 完整，`pnpm lint` 零错。
- [ ] 前端设计令牌已落：根 `design-tokens.json` + `scripts/design-tokens.mjs` + `src/styles/generated/`，`pnpm tokens:check` 零漂移，DESIGN.md 无令牌值副本。
- [ ] 前端设计红线已落：`eslint.design-rules.mjs` 接入 `eslint.config.js`，禁 antd / 令牌外色值 / 原生弹窗 / 整页跳转 / 直引图标库零命中。
- [ ] prettier 只有一份配置（`prettier.config.mjs`，无 `.prettierrc`），`pnpm format:check` 零差异。
- [ ] Python 部件注释门已落：ruff `D` 已开（google convention + 中文 ignore），模块 / 类 / 公开函数与方法 docstring 完整，`uv run ruff check .` 零错。
- [ ] Python 部件工具链为 uv + ruff（有 `uv.lock`、pyproject 单一配置），无 poetry/pip/black/isort/flake8。
- [ ] autotest 部件首次 `uv sync` 生成 `uv.lock` 并提交；`uv run ruff check .` 与 `uv run pytest --collect-only` 通过。
- [ ] 骨架冒烟通过（后端 compile/health、Python `uv run ruff/mypy`、前端 dev、autotest skip 全绿）。
- [ ] 质量度量 CLI 检查已过（三库齐 + mutator 与 crapper 同级 + `.metrics/` 已 gitignore）；缺任一即停，不跳过。
- [ ] 已向用户指路交接（编码栈 skill / /ainmm:initialize / /agile-dev:director）。
