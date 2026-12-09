# project —— 团队项目初始化标准

## 安装

```bash
/plugin install project --marketplace zhaojunkai/nexusops-plugins
```

新项目/新仓库初始化时的**标准清单**插件：后端 Java 技术栈与版本基线、前端初始化配置、pytest 自动化测试必配清单、镜像与运行时基线。管「初始化时用什么、配什么」（What）；编码方法论（How）归各栈插件。

初始化只交付**骨架、必配基础组件（统一响应/异常/日志/自动化测试工具类等）与健康检查**，不实现任何业务代码——业务实体/表/接口/服务/页面/用例留给需求开发。

## 入口与 skill

标准与模板收在 **[skills/project-scaffold/references/](skills/project-scaffold/references/)**（[standards/](skills/project-scaffold/references/standards/) 八份栈与部件标准 + [templates/](skills/project-scaffold/references/templates/) 五份工具链模板）——团队标准是插件的资产。两个手动入口 + 两个 skill：

- `/project:new`（项目初始化）—— 一步完成「工程骨架 + AI 上下文」：新项目先按 `project:project-scaffold`「一、新建」确认部件/技术栈/版本基线 → 落骨架（只落骨架/必配基础组件/健康检查，禁业务代码）→ 冒烟 → 质量度量检查；再加载 `ainmm:ainmm-init`（ainmm 插件）建 AGENTS.md / docs/ / MEMORY.md / project.local.yaml / `.claude/commands/project-workspace.md` / 机制 rules（可选模块由入口确认后传入）。已有代码项目跳过骨架、只建上下文。
- `/project:migrate`（存量对账与迁移）—— 存量项目按标准对表：缺项补齐、版本漂移迁移（按「四、版本基线迁移矩阵」，含 black+isort+flake8 → uv+ruff 工具链迁移）、注释门与 lint 圈范围补齐、质量度量 CLI 检查，冒烟复验出对账报告。
- `project-scaffold`（内部 skill，`user-invocable: false`）—— 新建标准与流程（「一、新建」）；「二、对账」+「四、版本基线迁移矩阵」由 `/project:migrate` 手动触发（`/ainmm:harness-update` 骨架漂移时也按需引用）。

> AI 上下文初始化能力归 ainmm：`ainmm:ainmm-init`（hidden 方法论 skill，由 `/project:new` 主会话直接加载执行）；`/project:new` 只负责判定、用户确认与门控。

## version-management

### 定位

版本管理方法论：提交规范（Conventional Commits）→ 版本纪律（SemVer / AI 时代版本模型）→ 功能点变更记录与发布说明，含发版建议与 Gate0 版本门禁。非全员、`disable-model-invocation: true`，用户 `/project:version-management` 显式调；项目初始化 / 结构重组在用户确认启用版本模块后加载。与「版本基线」（依赖 / JDK / 框架版本，`/project:new` / `project-scaffold` 管）是两件事。

skill references（`project-scaffold`）：

### standards

（八份栈与部件标准）
  - `standards/java.md` —— Java 25 + Boot 4.1 + MyBatis-Plus 3.5 + MapStruct 1.6 + PG18/Flyway 12 + springdoc 3.2 版本表、必配+按需公共依赖清单、Checkstyle 注释门（C1–C10）、DDD 五模块骨架、迁移结构
  - `standards/python.md` —— Python 3.13 + uv + FastAPI + pydantic v2 + SQLAlchemy 2.0 + Alembic + ruff/mypy strict/pytest/import-linter 版本表与必配清单、ruff `D` docstring 注释门、工具链纪律（pyproject 单一真相源、mypy strict 边界纪律、coverage ratchet、import-linter 契约、pre-commit 与 CI 快慢分布）、api/service/repository/models/clients 目录骨架、Dockerfile 多阶段非 root、冒烟六项
  - `standards/go.md` —— Go 1.26 + net/http（+Chi 按需）+ sqlc/pgx + slog + Prometheus + 标准库 testing 版本表与必配清单、cmd/internal/pkg 目录骨架、gofmt/vet 纪律与 Makefile/CI 同构、覆盖率 ratchet、Dockerfile 多阶段 distroless 非 root、对账 Checklist；Go 骨架不由模板库渲染，初始化按 reference 与 `go:` skill 手工搭建
  - `standards/react.md` —— Node 24 + pnpm + Vite 8 + React 19 + TS 6 + Tailwind 4 + vitest 5 配置清单（八 scripts / eslint flat + prettier / eslint-plugin-jsdoc 注释门 / alias）；UI 组件库未确定默认 shadcn/ui，禁手搓基础组件
  - `standards/vue.md` —— Node 24 + pnpm + Vite 8 + Vue 3.5 + TS 6 + vue-router 5 + pinia 4 + element-plus + Tailwind 4 + vitest 5（vue-tsc / unplugin 按需自动导入 / eslint-plugin-jsdoc 注释门）；UI 组件库未确定默认 element-plus，禁手搓
  - `standards/vanilla.md` —— 纯前端无框架：Node 24 + pnpm + Vite 8 + TS 6 + Tailwind 4 + 原生 DOM/Web Components + vitest + eslint-plugin-jsdoc 注释门，多页面 MPA，不引入 React/Vue
  - 前端设计系统（令牌 / 红线）—— 归 `ui:design-system`，本插件初始化/对账时加载，不在本插件维护副本
  - `standards/autotest.md` —— uv 管包（强制，poetry/pip 存量必须迁移）。
    - pytest 9 必配依赖清单（allure-pytest/pytest-bdd/pytest-check/pydantic/pyyaml/faker/psycopg，禁「按需补」）；pytest.ini 模板（smoke/regression/scenario/e2e 四 marker + requires 能力门控 + --alluredir）。
    - AO 骨架（BaseAO / ApiReply / 断言族 / DB 只读断言 / poll / Fake / BaseFactory / BasePage / Model 基类；业务 AO 不落）+ conftest 装配。
    - 多环境骨架（settings.yaml / environments.yaml / .env.example / utils/env_config.py + TEST_ENV）；BDD 集中装配（features + scenario/e2e 双驱动 + steps 分层 + loader）。
    - pre-commit ruff 门禁（行宽单处配置 + ruff `D` docstring 注释门）。
  - `standards/images.md` —— temurin 25-jre / PG 18 选型、宿主构建只 COPY、非 root 六条安全基线、compose 骨架

### templates

（五份工具链模板，照抄用）
  - `templates/pyproject-template.md` —— pyproject 全文 + pre-commit + CI 命令
  - `templates/dependency-baseline.md` —— Python 选型理由与准入清单
  - `templates/legacy-black-migration.md` —— 存量 black+isort+flake8 → uv+ruff
  - `templates/golangci-config.md` —— `.golangci.yml` 配置
  - `templates/makefile-template.md` —— Go Makefile 含 lint/coverage/generate 目标

## 模板渲染（Java 后端 / 部署 / autotest）

标准里的「字节确定」骨架由 [scripts/scaffold.py](scripts/scaffold.py) 渲染，不再靠模型重敲：

- 项目模板库 `nexusops-project-scaffold`：Java 后端 DDD 五模块（Boot 4.1 + springdoc + Checkstyle 注释门）。
- 收录库 `nexusops-template-library`：Dockerfile / compose / 部署脚本 / nginx / autotest 条目，可单独渲染。
- 模板源解析：`--source` > 环境变量 > 项目 `project.local.yaml` 的 `REPO_*` > [skills/project-scaffold/references/scaffold-sources.yaml](skills/project-scaffold/references/scaffold-sources.yaml)。
- **模板版本**：模板仓 `template.yaml` 必须声明 `version`（semver）；渲染写入项目 `.scaffold.json` 的 `sources.<project|templates>.version`，`diff` / `update` 报告版本漂移，缺版本直接报错。
- 渲染 = 变量校验 + 路径/内容替换 + 残留占位符扫描 + 目标冲突检查 + 原子落盘；失败非零退出，不降级为凭记忆生成。
- 渲染默认过滤 `.git` / `__pycache__` / `.venv` / `node_modules` / `.DS_Store` 等本机缓存，模板仓本地跑过测试也不会把垃圾带进新项目。
- autotest 条目走 uv + ruff + pytest：`uv.lock` 在渲染后的项目首次 `uv sync` 生成并提交；BDD 集中在 `tests/bdd/`（features 池 + scenario/e2e 双驱动 + steps 分层 + loader），不再散落 feature 目录。
- 收录条目靠 `.scaffold.json`（ref + 模板版本 + 逐文件 hash）做 `diff` / `update`，只覆盖未改动文件。

## git 门禁装配

[scripts/git-gate.sh](scripts/git-gate.sh)（幂等装配器）+ [scripts/pre-push](scripts/pre-push)（同步检查 hook 本体，零依赖自包含）。`/project:new` 落骨架时全栈必做，`/project:migrate` 对表补装。

- 装 pre-push 同步检查：push 前远端有新提交即拦，提示 `git pull --rebase`。
- 设项目级 `pull.rebase` / `rebase.autoStash` / `fetch.prune`（已有值不动）。
- hooks 落点尊重存量：已设 `core.hooksPath` 用现有路径，`.git/hooks` 已有自定义 hook 就地装。
- 已有自定义 pre-push 不覆盖，提示人工比对合并。

## 设计系统（前端）

前端设计令牌与设计红线归 `ui:design-system`：根 `design-tokens.json` 单一真相 + `scripts/design-tokens.mjs` 生成 / 漂移门 + `eslint.design-rules.mjs` 设计红线。`/project:new` 的前端部件流程加载该 skill，本插件不维护副本。

## 与其他插件的分工

- **只定标准，不写方法论**：分层与包结构查 `java:ddd-architecture`（其 minimal-example 是骨架对齐基准）、AO 四层与 Allure 纪律查 `autotest:pytest-autotest`、Dockerfile/compose 全文模板查 `devops:docker` / `devops:deploy`——本插件单向引用，不复制内容。
- **与 ainmm 分工**：本插件管**工程骨架 + 项目初始化入口**（`/project:new` 串 `project-scaffold` + 加载 `ainmm:ainmm-init`）；ainmm 管**AI 上下文初始化方法论**（`ainmm:ainmm-init`）、演进后的**漂移对账与结构重组**（`/ainmm:harness-update`）与 **harness 质量审查与分级优化**（`/ainmm:harness-optimize`）。
- 版本基线演进：升级窗口到了改本插件 reference 发版，不在单个项目现场漂移。
