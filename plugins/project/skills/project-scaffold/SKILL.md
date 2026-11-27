---
name: project-scaffold
description: 团队项目标准预设：技术栈与版本基线、必配依赖、分层骨架、注释门、设计令牌与设计红线、镜像基线。当用户要「新建项目、初始化项目、搭骨架、搭脚手架、初始化后端、初始化前端、初始化纯前端、新项目技术选型、检查项目配置、对表标准、补齐配置、配置体检、版本落后要不要升、技术栈对齐标准」时使用。不要用于：已建项目写代码的方法论（后端分层查 java:ddd-code-style / python:python-coding-method、前端查 react:react-coding-method / vue:vue-coding-method、测试查 autotest:pytest-api-autotest）、Dockerfile/compose 完整规范（查 devops:docker / devops:deploy）、AI 上下文初始化（查 `ainmm:init-method`）、漂移对账（`/ainmm:update`）、CRG 对账、需求设计（/agile-dev:design）、版本管理（project:version-management）。
user-invocable: false
---

# project-scaffold —— 项目骨架标准

> 本 skill 是团队项目标准的单一真相源：skill 内 [references/](references/) 八份标准（java / python / go / react / vue / vanilla / autotest / images）；前端设计系统（令牌 / 红线）归 `ui:design-system`。

> 执行方式——`/project:new` 正向按标准落骨架；存量对账作为内部方法（无手动入口），由 `/ainmm:update` 在骨架漂移时按需引用。幂等：已是绿的项跳过，跑多次结果一致。

> 本 skill 只给**标准清单**（What：用什么栈、钉什么版本、必配什么）；**怎么写代码**（How）归各栈 skill——分层归 `java:ddd-code-style` / `python:python-coding-method`、AO 四层归 `autotest:pytest-api-autotest`、组件写法归 `react:react-coding-method` / `vue:vue-coding-method`。本 skill 不复制它们的内容。

> 版本随升级窗口演进——升级时改本插件 reference 发版，不在单个项目里现场漂移。

## 使用方式

- 新建项目：`/project:new`，执行本 skill「一、新建」。
- 存量对账（内部方法）：由 `/ainmm:update` 在骨架漂移时按需引用本 skill「二、对账」；无独立手动入口。
- 项目上下文初始化：先执行本 skill「一、新建」，再由入口编排上下文初始化（方法查 `ainmm:init-method`）。

# 一、新建：按预设落骨架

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
   - **模板源解析顺序**：`--source` > 环境变量 `NEXUSOPS_SCAFFOLD_SOURCE` / `NEXUSOPS_TEMPLATES_SOURCE` > 项目 `project.local.yaml` 的 `REPO_NEXUSOPS_PROJECT_SCAFFOLD` / `REPO_NEXUSOPS_TEMPLATE_LIBRARY` > skill `references/scaffold-sources.yaml`。
     - `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/project/scripts/scaffold.py`。
     - **拉不到源或渲染失败 → 停下如实报错，禁凭记忆手敲模板。**
   - **Python / React / Vue / vanilla**：模板库尚未收录，按对应 reference 逐项对表落骨架（同样只落骨架与必配基础组件）。
   - **前端设计系统（前端部件必做）**：
     - 加载 `ui:design-system`，按其「设计令牌落地」落根 `design-tokens.json`、拷脚本、生成 `src/styles/generated/`（值来自 DESIGN.md / 预设卡；DESIGN.md 不复制值）。
     - 按其「设计红线」落 `eslint.design-rules.mjs` 并接入 `eslint.config.js`。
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
   - 三库是质量硬门必需依赖，不降级、不跳过。布局与调用细节以 `code-quality:quality-metrics` 为准，本步只带最小动作。

## 步骤 6：全局架构篇（条件步，料齐即产）

扫项目已有业务文档（PRD/backlog/原型/需求文档）。

   - **有业务文档 → 先加载 `architecture:explore`**（强制共享门：`architecture-contract` + `evidence-model` + `diagramming:diagram-format-selection`），初始化阶段无业务代码按目标态蓝图建模（节点 `state=proposed/target`）。
   - 出 L1 系统上下文 + L2 容器/模块视图，图源按 `diagramming:diagram-format-selection` 选型落盘。
   - 再按 `knowledge:knowledge-layout` 组三 `architecture/` 落盘，内容最低集按 `architecture:explore`（技术标准引用本 skill references 不重写 + 业务全景撑领域划分/边界/横切决策；目录未建则首篇落盘即建）。
   - **architecture / diagramming 未装或加载失败 → 不硬写纯文字清单**，交接语标注「架构方法论未接入，全局架构篇待 architect 补产（需启用 architecture + diagramming 插件）」。
   - **没有业务文档 → 跳过不硬产**（空壳复述标准无价值），交接语标注「全局架构篇待首个需规时由 architect 补产」。

## 步骤 7：交接

骨架落地后指路——编码加载对应栈 skill；AI 上下文（AGENTS.md/rules/CRG）跑 `/project:new`；后续交付走 `/agile-dev:director`。

# 二、对账：按预设补齐存量

## 步骤 1：确认对账范围

问清这次对哪些部件（后端 / 前端 / autotest / 镜像部署，或全部）；后端先确认栈（Java / Python-FastAPI / Go——项目内 Grep `pom.xml` / `pyproject.toml` / `go.mod` 依证据判断，拿不准问用户，不瞎猜），前端先确认栈（React/Vue——项目内 Grep package.json 依证据判断，拿不准问用户，不瞎猜）。

## 步骤 2：扫现状

逐部件读项目实际配置。

   - 后端 Java：读 pom.xml（properties 版本 + 依赖 + 模块结构）。
   - 后端 Python：读 pyproject.toml/uv.lock + alembic.ini + ruff/mypy/pytest 配置 + src/app 目录骨架。
   - 后端 Go：读 go.mod（module/go/toolchain/依赖）+ go.sum + sqlc.yaml + Makefile 目标 + Dockerfile + cmd/internal 目录骨架 + 测试 build tag。
   - 前端：读 package.json（依赖 + scripts + 配置文件存在性）、`design-tokens.json` / `scripts/design-tokens.mjs` / `src/styles/generated/`、`eslint.design-rules.mjs`、prettier 配置是否唯一。
   - autotest：读 pyproject.toml/uv.lock（poetry.lock / requirements.txt / .flake8 / black 配置均为**必须迁移**信号）+ pytest.ini + .pre-commit-config.yaml + ruff 配置 + 目录骨架 + `config/settings.yaml` / `config/environments.yaml`（多环境）+ `utils/env_config.py` + `.env.example`。
   - 镜像：读 Dockerfile/docker-compose.yml/.env.example。

## 步骤 3：逐项对表

注释门存在性与基线可先跑 `nexusops-rules doctor gate`（CLI ≥ 8.4.0）拿机器清单（Java 两件 XML + pom 绑定 + 旧基线 `@author/@date` / Python ruff `D` / 前端 eslint-plugin-jsdoc）。

   - lint 圈范围配置可跑 `nexusops-rules doctor lint`（CLI ≥ 1.1.0）拿机器清单（解析失败 / 非法条目 / 圈定路径不存在 → missing；pytest 栈未圈范围且项目有 .py → info 提示）。
   - 再拿对应 reference 的版本表 + 必配清单 + Checklist 逐项 diff：
     - 后端：[java](references/java.md) / [python](references/python.md) / [go](references/go.md)
     - 前端：[react](references/react.md) / [vue](references/vue.md) / [vanilla](references/vanilla.md)
     - 测试/镜像：[autotest](references/autotest.md) / [images](references/images.md)
   - 逐项 diff 后产出对账报告：

   | 分类 | 判定 | 处置 |
   | --- | --- | --- |
   | **缺**（必配项没有：依赖/配置文件/骨架目录） | 标准「必配」清单里的项项目里找不到 | 列出 → 用户确认后按 reference 补齐 |
   | **漂**（版本偏离基线 / 形态偏离：pip vs uv，requirements vs pyproject） | 同一项存在但与基线不同 | **版本漂移按基线迁移**（默认动作）：列目标版本、breaking 风险、迁移步骤 → 用户确认范围后执行（见「版本基线迁移矩阵」）；**形态/换栈偏移**（pip vs uv、antd vs element-plus、换 DB）只识别 + 指路 architect / /agile-dev:director，本 skill 不做实施。版本漂移不默认保留旧版本；确需保留须写明理由与复评时间并记入项目 README/AGENTS.md |
   | **按需**（标准标注「按需」的项没配） | openpyxl/POI 这类 | 跳过不报，或一行带过 |

   **Python 工具链不设「保留偏离」**：poetry / pip / black / isort / flake8 → **必须迁移到 uv + ruff**（按 `python:python-quality-gates` 的 `references/legacy-black-migration.md` 执行，配置见 `python:python-quality-gates` 的 `references/pyproject-template.md`）。迁移期可临时保留旧命令，但列为阻塞项，不得作为终态记入「保留偏离」清单。

## 步骤 4：确认后补齐

缺项按 reference 落（依赖 + 配置 + 骨架目录），逐项标注「补了什么、怎么验证」；补齐动存量文件前先读原文件，不盲覆盖项目已有内容（已有配置合并着加，不整体替换）。
   - **模板化项目（有 `.scaffold.json`）**：收录条目（Dockerfile / compose / deploy / autotest）先跑 `scaffold.py diff <item> --dir <项目根>` 看上游差异，确认后 `scaffold.py update <item> --dir <项目根>`——只覆盖 hash 未变的文件，项目改过的一律跳过并列出，不自动合并；项目骨架（`managed: false`）永远不重渲染。
     - `diff` 输出含模板版本（`recorded_version` → `source_version`），版本漂移写入对账报告。
     - `removed-upstream`（上游已删除的条目文件）只在不带 `--prune` 时保留，清理须确认文件未被项目改动。
   - 无 `.scaffold.json` 的存量项目走上面的逐项对账，不做模板 diff。

## 步骤 5：冒烟复验

对齐 reference 各自的 Checklist 冒烟项——后端 Java `mvn compile`、后端 Python `uv sync` + `ruff check` + `mypy src` + `/health`、前端 `pnpm dev` / `pnpm test` 空跑、autotest 后端没起时 SKIPPED 全绿、镜像 compose 起 health 200。补齐后必须复验，不只改文件。

## 步骤 6：质量度量 CLI 检查

必做，机器级。跑 `nexusops-rules metrics doctor`（需 CLI ≥ 0.11.0）——检查默认目录 `~/.nexusops/tools`（`NEXUSOPS_HOME` 改根、`QUALITY_TOOLS_DIR` 改工具目录）下 `crapper/`、`dryer/`、`mutator/` 三库齐备（mutator 必须与 crapper 同级）与项目 `.gitignore` 含 `.metrics/`。

   - `[缺失]` 跑 `nexusops-rules metrics install`（CLI ≥ 2.2.0）自动补齐，CLI 不可用才手工 clone——网络不通即报阻塞，不继续对账。
   - 三库是质量硬门必需依赖，不降级、不跳过。已装齐则跳过（幂等）。

## 步骤 7：lint 圈范围对账（条件步，机器级）

项目接规则 lint（hook / launcher / 手动全量）时，项目根配 `project.yaml` 的 `nexusops.rules.lint.scan_paths` 按栈圈定生效目录（旧 `.claude/nexusops-rules.yaml` 迁移期兼容）。
   - pytest 栈必圈：接口测试专项，不圈则全仓 .py 进检查面；条目相对 `project.yaml` 所在目录即项目根解析、前缀包含判定，findUp 最近配置优先。
   - 其余栈按工程布局按需；语义详见 rules-cli `docs/api/protocol.md`「lint 项目级圈范围」。
   - 补齐后跑 `nexusops-rules doctor lint` 复验 missing 清零（CLI ≥ 1.1.0）；项目不接 lint 或无对应栈源码可跳过（幂等）。

## 步骤 8：报告

对账结果（绿/缺/漂/按需四类计数）+ 补齐清单（文件:行 + 内容）+ 保留偏离清单（用户确认的，含理由 + **owner + 复评期限**，无期限不得保留）+ 冒烟证据 + 每项补齐**附一行「如何回退」**。

# 三、标准速查

| 部件 | reference | 一句话标准 |
| --- | --- | --- |
| 后端 Java | [references/java.md](references/java.md) | Java 25 + Boot 4.1 + MyBatis-Plus 3.5(boot4) + MapStruct + PostgreSQL 18/Flyway 12 + springdoc 3，DDD 五模块 + Checkstyle 注释门（C1–C10） |
| 后端 Python | [references/python.md](references/python.md) | Python 3.13 + uv + FastAPI + pydantic v2 + SQLAlchemy 2.0 + Alembic + ruff/mypy strict，api/service/repository/models/clients 分层 + ruff `D` docstring 门 |
| 后端 Go | [references/go.md](references/go.md) | Go 1.26 + net/http（+Chi 按需）+ sqlc/pgx + slog + Prometheus + 标准库 testing，cmd/internal/pkg 骨架 + gofmt/vet/-race；Go 骨架不由模板库渲染，按 reference 与 `go:` skill 手工搭建 |
| 前端 React | [references/react.md](references/react.md) | Node 24 + pnpm + Vite 8 + React 19 + TS 6 + Tailwind 4 + vitest 5；UI 库未确定默认 shadcn/ui（禁手搓）+ eslint-plugin-jsdoc 注释门 |
| 前端 Vue | [references/vue.md](references/vue.md) | Node 24 + pnpm + Vite 8 + Vue 3.5 + TS 6 + vue-router 5 + pinia 4 + element-plus + Tailwind 4 + vitest 5；UI 库未确定默认 element-plus（禁手搓）+ eslint-plugin-jsdoc 注释门 |
| 前端纯静态（无框架） | [references/vanilla.md](references/vanilla.md) | Node 24 + pnpm + Vite 8 + TS 6 + Tailwind 4 + 原生 DOM/Web Components + vitest，不用 React/Vue + eslint-plugin-jsdoc 注释门 |
| 前端设计系统 | `ui:design-system` | 根 `design-tokens.json` 单一真相 + 生成物漂移门 + 设计红线 eslint；前端部件必做 |
| 自动化测试 | [references/autotest.md](references/autotest.md) | py3.13 + uv 管包（强制）+ pytest 9 + allure-pytest + pytest-bdd + DB 驱动，AO 骨架（BaseAO / ApiReply / 断言族 / DB 只读断言 / poll / Fake / BaseFactory / BasePage / Model 基类，业务不落）+ BDD 集中装配 + pre-commit ruff 门禁（行宽单处配置） |
| 镜像/部署 | [references/images.md](references/images.md) | temurin 25-jre 非 root + 宿主构建只 COPY + compose + PG 18 |

# 四、版本基线迁移矩阵

基线真相源是同目录 [references/](references/)（新建与对账共用）。版本漂移按下列目标迁移，**每项迁移单独提交，不与业务改动混在一起**：

## 迁移：Python（references/python.md）

- **Python 3.12 → 3.13**：`requires-python = ">=3.13"` + `ruff target-version = "py313"` + `mypy python_version = "3.13"` 三处同改；`.python-version` 写 `3.13`；Dockerfile 两阶段 `python:3.13-slim`；`uv lock` 重算。
- **工具链**：ruff `0.17.4`（pre-commit rev 同步）、pre-commit-hooks `v6.0.0`、mypy `2.4.1`、uv `0.13.7`。
- **测试/依赖**：pytest `9.2`、pytest-asyncio `1.4`、pytest-cov `7.1`、polyfactory `3.5`、redis `8.1`、structlog `26.1`、gunicorn `26`。逐项改 `[dependency-groups] dev` / `[project.dependencies]` 后 `uv lock`。
- **注释门（必补）**：ruff `D` 未开 → 按 `python:python-quality-gates` 第三节补 `select = ["D"]` + `convention = "google"` + 中文 ignore（`D400` / `D415` / `D105` / `D107` / `RUF001-003`）+ `__init__.py` 豁免 `D104`；补齐后 `uv run ruff check .` 零错。
- **冒烟**：`uv sync --frozen` → `ruff format --check .` → `ruff check .` → `mypy src` → `pytest`。

## 迁移：Java（references/java.md）

- **JDK 17/21 → 25**：根 pom `<java.version>25</java.version>`、maven-compiler `release` 25、CI 镜像、运行时 `eclipse-temurin:25-jre(-alpine)` 同步。
- **Boot 3.x / 4.0 → 4.1.2**（starter-parent）。Boot 4 是跨代升级，按下列顺序逐项迁移，每项单独验证：
  - **starter 换名**：`spring-boot-starter-web` → `-webmvc`、`-json` → `-jackson`、`-aop` → `-aspectj`（旧名 deprecated 别名，迁移期先换名再清理）。
  - **接口文档切 springdoc 3.2.0**：删旧接口文档组件依赖，引 `springdoc-openapi-starter-webmvc-ui`；UI 地址切 `/swagger-ui/index.html`；配置迁到 `springdoc.*`，生产关文档改 `springdoc.swagger-ui.enabled: false`（细节查 `java:java-api-doc`）。
  - **MyBatis-Plus**：`mybatis-plus-spring-boot3-starter` → `mybatis-plus-spring-boot4-starter`（3.5.18）；3.5.17+ 的 `IService`/`ServiceImpl` 包路径变为 `com.baomidou.mybatisplus.spring.service(.impl)`，全项目改 import（旧路径无兼容类）。
  - **Jackson 2 → 3**：Boot 4 默认 `tools.jackson`；自定义序列化器/反序列化器、`ObjectMapper` 自定义 Bean、Redis 多态序列化逐个验；注解仍 `com.fasterxml.jackson.annotation`。
  - **Flyway 11 → 12**（BOM 管）：PG 继续连引 `flyway-database-postgresql`，迁移脚本与命名不变。
- **依赖目标版本**：MyBatis-Plus `3.5.18`（boot4 starter）、JaCoCo `0.8.16`、java-jwt `4.5.0`、easyexcel `4.0.3`、redisson starter `4.8.0`、resilience4j `2.3.0`、bcprov `1.80`、Spring Cloud `2025.1.4`、Spring Cloud Alibaba `2025.1.0.0`、springdoc `3.2.0`。
- **RocketMQ / 文件存储**：`rocketmq-spring-boot-starter` 2.3.6（Boot 2.7 基线）在 Boot 4 不保留——改 SCA `spring-cloud-starter-stream-rocketmq`（编程模型要改）或 `rocketmq-client-java` 自行封装。
  - `x-file-storage` 无 Boot 4 starter，改 `spring-cloud-aws-starter-s3` 或官方 SDK 在 infra 层包 `FileStorageService`。
  - **这是换栈级迁移，只识别并指路 architect / `/agile-dev:director`，本 skill 不直接实施**。
- **注释门（必补，不设保留偏离）**：缺 `checkstyle-comments.xml` / `checkstyle-suppressions.xml` 或 pom 未绑 `validate` → 从 `java:java-coding-style` 的 `references/` 原样拷贝两份配置（同目录）+ 按 `references/java.md` 三、注释门绑插件（Checkstyle 14.4.0 + maven-checkstyle-plugin 3.6.0，`failOnViolation=true`、`includeTestSourceDirectory=true`）。
  - **配置存在但与插件基线不一致**（如旧版仍用 `JavadocType` / `WriteTag` 校验 `@author` / `@date`）→ 用现行两件覆盖（配置是拷贝件，禁手改 XML）；`nexusops-rules doctor gate` 的 `java-comment-baseline` 可机检旧基线，补齐后 `mvn validate` 零违规。
- **冒烟**：`mvn compile` → 启动 → `/actuator/health` 200。

## 迁移：Go（references/go.md）

- **Go 版本**：`go.mod` 的 `go` / `toolchain`、CI 镜像、Dockerfile 构建镜像三处同步到目标版本；`go mod tidy` 后提交 `go.mod` / `go.sum`。
- **目录骨架**：缺 `cmd/` + `internal/` 分层 → 按 `references/go.md` 的骨架逐步收敛；存量项目不一次性搬目录，按「改到即迁」处理。
- **门禁补齐**：无 `gofmt -l` / `go vet` / `go build` / `go test -race` 入口 → 按 `references/go.md` 落 Makefile 最小目标；项目启用 golangci-lint 时配置与 CI 版本 pin，未启用不硬装。
- **生成物**：有 `sqlc.yaml` / proto 时，CI 加生成后 `git diff --exit-code` 漂移门。
- **容器**：Dockerfile 非多阶段/root/无 pin → 按 `references/go.md` 与 `devops:docker` 的 Go 模板迁移。
- **冒烟**：`gofmt -l .` 无输出 → `go vet ./...` → `go build ./...` → `go test -race ./...`。

## 迁移：前端（references/react.md / vue.md / vanilla.md）

- **设计系统（必补）**：按 `ui:design-system` 的「存量迁移」落设计令牌（根 `design-tokens.json` + 脚本 + 生成物 + tokens:check）与设计红线（`eslint.design-rules.mjs` 接入 eslint）；存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。规则命中即 Gate1 红。
- **配置唯一性**：同目录同时存在 `.prettierrc` 与 `prettier.config.mjs` → `.prettierrc` 优先、Tailwind 插件静默失效；确认后删 `.prettierrc`，Gate1 加 `pnpm format:check`。
- **Node 20 → 24**：`engines.node >= 24`、CI/builder `node:24-alpine`、pnpm `12`。
- **构建/语言**：Vite `8`（React 用 `@vitejs/plugin-react` 6，Vue 用 `@vitejs/plugin-vue` 6）、TypeScript `6`、ESLint `10` + `@eslint/js` 10 + typescript-eslint `8.72`。
- **React**：React `19.3` + react-router `8`；**Vue**：Vue `3.5` + vue-router `5` + pinia `4` + element-plus `2.14`。
- **Tailwind 3 → 4**：加 `@tailwindcss/vite` 并在 vite 插件接入；CSS 入口改 `@import "tailwindcss"` + `@theme inline`；删 `tailwind.config.js` / `postcss.config.js`；`components.json` 的 `tailwind.config` 置空；`tailwindcss-animate` 换 `tw-animate-css`。
- **注释门（必补）**：缺 `eslint-plugin-jsdoc` → 按 `references/react.md` / `vue.md` / `vanilla.md` 补依赖 **65.4.4** + flat `flat/recommended-typescript` + `require-jsdoc` / `require-param` / `require-returns` 规则；补齐后 `pnpm lint` 零错。
- **冒烟**：`pnpm install` → `pnpm type-check` → `pnpm lint` → `pnpm test` 空跑 → `pnpm build`。

## 迁移：autotest（references/autotest.md）

- pytest `9.2`、pytest-bdd `9.0`、pytest-check `2.10`、allure-pytest `2.16`、faker `40`、requests `2.34`、ruff `0.17.4`、pre-commit `4.x`；Python 版本与工具链同上（3.13）。
- **冒烟**：`uv sync --frozen` → `ruff check .` → `pytest --collect-only` → 后端未起时 SKIPPED 全绿。

## 迁移：镜像与部署（references/images.md + `devops:docker`）

- **运行镜像**：`eclipse-temurin:25-jre(-alpine)`、`node:24-alpine`、`postgres:18-alpine`、`mysql:8.4`、`redis:8-alpine`。
- **一处不能漏**：Dockerfile 的 `FROM` / `ARG *_IMAGE` 默认值、compose 的 `image:`、`.env.example`、部署脚本的镜像默认值——四处一起改，只改一处会拉出混搭版本。
- **架构后缀纪律**：国内单架构源 arm64 用 `<tag>-linuxarm64`；架构敏感 `*_IMAGE` 由部署脚本 `uname -m` 解析后注入，`.env` 禁配架构敏感镜像行（见 `devops:docker` 三）。
- **冒烟**：`docker compose up -d` → health 200；`docker image inspect <image> --format '{{.Architecture}}'` 核对架构。

# 五、红线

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
- **禁**未经用户确认动存量——版本漂移默认按基线迁移（确认范围后执行），但**不默认保留旧版本**；确需保留必须写理由与复评时间。形态/换栈偏移只识别指路，不做实施。**例外**：Python 工具链（poetry/pip/black/isort/flake8 → uv + ruff）不设保留偏离，必须迁移（向用户明确列为必做项，按确认流程实施）。
- **禁**迁移与业务改动混提交——每项版本迁移单独提交，迁移失败可整体回退。
- **禁**只改一处版本——同一版本散布在 pom/pyproject/package.json/pre-commit/Dockerfile/compose/.env/部署脚本时逐处同步，漏一处即混搭。
- **禁**换栈迁移的实施（组件库/DB/包管理形态大迁移）——识别 + 指路，不越界改存量代码；**例外**：Python 工具链迁移按 `python:python-quality-gates` 的 legacy 指引实施（先向用户确认范围，迁移本身是强制项）。
- **禁**盲覆盖项目已有配置——合并式补齐（往 pom 的 properties 加行、往 markers 加枚举），不动项目自有内容。
- **禁**补齐后不冒烟就报完成——每个部件按其 Checklist 复验。
- **禁** Java 注释门设保留偏离——所有 Java 项目必须接 Checkstyle 注释门（配置原样拷贝，规则真相源在 `java:java-coding-style`）。
- **禁**设计令牌继续留在 DESIGN.md 当唯一副本——存量项目对账时必须迁到根 `design-tokens.json`；生成物禁手改。

# 六、Checklist

## 新建完成一个部件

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
- [ ] 已向用户指路交接（编码栈 skill / /project:new / /agile-dev:director）。

## 对账完成

- [ ] 对账范围与前端栈已确认（未瞎猜）。
- [ ] 报告四分类齐：绿 / 缺（已补）/ 漂（已确认处置）/ 按需（跳过）。
- [ ] 补齐是合并式落盘，未覆盖项目自有内容。
- [ ] 冒烟复验过（各部件 Checklist 项），证据在报告里。
- [ ] 质量度量 CLI 检查已过（三库齐 + mutator 与 crapper 同级 + `.metrics/` 已 gitignore）；缺任一即停，不跳过。
- [ ] lint 圈范围已对账（接 lint 场景：`lint.scan_paths` 已配 + `doctor lint` missing 清零；未接可跳过）。
- [ ] 版本漂移已按「版本基线迁移矩阵」处置：迁移项执行并冒烟，确需保留的偏离写理由 + 复评时间。
- [ ] 模板化项目：收录条目 `diff` 已看、`update` 只覆盖未改文件；项目骨架未重渲染。
- [ ] Java 部件注释门已补齐：`checkstyle-comments.xml` 落根且与插件现行基线一致（旧 `@author` / `@date` 校验配置已覆盖，`doctor gate` 的 `java-comment-baseline` 通过）+ pom 绑 `validate` + `mvn validate` 零违规（不设保留偏离）。
- [ ] 前端部件注释门已补齐：`eslint-plugin-jsdoc` 已配 + `pnpm lint` 零错。
- [ ] 前端设计令牌已对账：根 `design-tokens.json` 存在、生成物 `pnpm tokens:check` 零漂移、DESIGN.md 无令牌值副本。
- [ ] 前端设计红线已对账：`eslint.design-rules.mjs` 已落并接入，规则零命中或存量按「改到即迁」登记。
- [ ] prettier 配置唯一（无 `.prettierrc`），`pnpm format:check` 零差异。
- [ ] Python 部件注释门已补齐：ruff `D` 已开 + `uv run ruff check .` 零错。
- [ ] 迁移未与业务改动混提交；同一版本的多处落点已同步。
- [ ] 保留的偏离已记入项目 README/AGENTS.md，且带 owner + 复评期限（无期限不得保留）。
- [ ] 每项补齐附回退一行。