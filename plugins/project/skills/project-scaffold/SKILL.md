---
name: project-scaffold
description: "团队项目标准预设：技术栈与版本基线、必配依赖、分层骨架、注释门、设计令牌与设计红线、镜像基线。当用户要「新建项目、初始化项目、搭骨架、搭脚手架、初始化后端、初始化前端、初始化纯前端、新项目技术选型、检查项目配置、对表标准、补齐配置、配置体检、版本落后要不要升、技术栈对齐标准」时使用。"
user-invocable: false
---

# project-scaffold —— 项目骨架标准

## 场景路由

| 场景 | 入口 | 执行 |
| --- | --- | --- |
| 新建项目 | `/project:new` | 「一、新建」 |
| 存量对账与迁移 | `/project:migrate` | 「二、对账」与 migration/ |
| 项目上下文初始化 | 先 `/project:new` | 再走 `ainmm:ainmm-init` |

迁移矩阵按技术栈拆分见 [references/migration/](references/migration/)，只读当前栈。

幂等执行：已绿的项跳过，跑多次结果一致。

## 一、新建：按预设落骨架

新建不读 migration/ 下文件。

### 初始化约束：只搭骨架，禁业务代码

本 skill 只做项目标准与骨架，不做业务实现，不碰应用架构设计。
只交付能跑起来的地基。业务功能交 `/agile-dev:director`。

允许落：

- 落构建/依赖/配置：pom、package.json、pyproject、lock、tsconfig、lint 与注释门配置、Dockerfile/compose。
- 落分层与模块目录，空目录放 `.gitkeep`。
- 落框架装配：启动入口、路由汇总、中间件、统一响应/异常、日志、配置加载、DB 连接与会话、迁移基线。
- 落必配基础组件：自动化测试 AO 基类、fixtures、数据工厂、断言/allure 工具、env_config。
- 落前端选定 UI 库的基础组件与请求封装。
- 落健康检查与应用壳/欢迎页。

禁止落：

- 禁业务实体/领域模型、业务表与业务种子、业务 API/Service/Repository 实现。
- 禁业务页面/组件、业务用例与 BDD feature。
- 禁 `users`/`todo`/`order` 示例业务模块。示例只用于理解分层，不落盘。
- 唯一允许的接口是健康检查：Java `actuator/health`、FastAPI `/health`。
- 冒烟只验编译/启动/健康检查/测试空跑，不验业务功能。
- 初始化结束时业务目录为空是正确状态。

### 步骤 1：确认部件与技术栈

用 AskUserQuestion 问清两项，禁纯文本问、禁瞎猜：

- 部件：后端 / 前端 / autotest / 镜像部署。
- 技术栈：后端 Java 或 Python/FastAPI、前端 React / Vue / 纯前端、DB、UI 组件库。

用户未明确先问再做，禁默认或猜。

完成判据：两项均有用户确认答案。

### 步骤 2：确认版本基线

- 读对应 reference 的版本基线。
- 用 AskUserQuestion 逐项呈现完整版本表。
- 推荐「按团队基线」，备选「指定偏离（说明要改的项）」与「暂缓该部件」。
- 用户确认后才进入下一步，基线项不许默认暗落。
- 用户提出偏离时记录偏离项、影响与风险，再按确认结果执行。
- 未确认禁编码、禁落盘。

完成判据：版本表逐项确认，无默认暗落。

### 步骤 3：落骨架

#### 模板渲染

Java 后端与部署/autotest 部件走模板渲染，其余栈按 reference 对表。

- 渲染前先确认 `python3 -c "import yaml"` 可用。
  - 缺失即停下，给 `pip install pyyaml` 或 `uv pip install pyyaml` 指引，不静默失败。
- Java 后端先跑 `--dry-run`，看文件树、变量替换表与模板版本。
- 渲染输出含 `project@X.Y.Z`。

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" render \
  --stack java --parts backend \
  --project-name demo --group-id com.example --out /tmp/demo --dry-run
```

- 确认后去掉 `--dry-run` 执行。
- 版本基线偏离用 `--set KEY=VALUE` 传入。
- 部署 / autotest 部件在用户选中时才拉，第二次调用追加到同一项目根。
- CLI 自动续渲，同路径冲突即失败。

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" render \
  --item dockerignore --item docker-java --item nginx-web --item compose --item deploy --item autotest \
  --project-name <name> --out <项目根>
```

#### 模板源与版本

- 模板版本：渲染输出与 `.scaffold.json` 记录 `sources.<project|templates>.version`。
- 收尾把模板版本写进交接报告（`project@X.Y.Z` / `templates@X.Y.Z`），供 `diff/update` 对照。
- 模板源解析顺序（优先级从高到低）：
  - `--source` 参数。
  - 环境变量 `NEXUSOPS_SCAFFOLD_SOURCE` / `NEXUSOPS_TEMPLATES_SOURCE`。
  - 项目 `project.local.yaml` 的 `REPO_NEXUSOPS_PROJECT_SCAFFOLD`。
  - 项目 `project.local.yaml` 的 `REPO_NEXUSOPS_TEMPLATE_LIBRARY`。
  - skill `references/scaffold-sources.yaml`。
- `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/project/scripts/scaffold.py`。
- 拉不到源或渲染失败即停下如实报错，禁凭记忆手敲模板。

#### 非模板栈与前端

- Python / React / Vue / vanilla：模板库未收录，按对应 reference 逐项对表落骨架。
- 前端设计系统（前端部件必做）：
  - 先确认 `ui:design-system` 可用。不可用即停下，提示在项目 `.claude/settings.json` 启用 `ui` 插件后重跑，不静默跳过。
  - 加载 `ui:design-system`，按其「设计令牌落地」落根 `design-tokens.json` 与拷贝脚本。
  - 生成 `src/styles/generated/`，令牌值来自 DESIGN.md / 预设卡，DESIGN.md 不复制值。
  - 按其「设计红线」落 `eslint.design-rules.mjs` 并接入 `eslint.config.js`。
- 按初始化约束只落骨架与必配基础组件，不写业务代码。

#### git 门禁装配

全栈必做，幂等：

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/git-gate.sh" <项目根>
```

- 装 pre-push 同步检查：push 前远端有新提交即拦，提示 `git pull --rebase`。
- 设项目级 `pull.rebase` / `rebase.autoStash` / `fetch.prune`。
- 逐行核输出：已有自定义 pre-push 或已有同名配置时装配器跳过并提示，不覆盖、不重装。

完成判据：文件树匹配 reference 必配清单，无业务代码；git 门禁装配完成且无装配失败提示。

### 步骤 4：冒烟验证

- Java 后端：`mvn validate`（注释门）+ `mvn compile` + 起 health 接口。
- Python 后端：`uv sync` + `uv run ruff check .` + `uv run mypy src` + 起 `/health`。
- 前端：`pnpm dev` 打开页面。
- autotest：`uv sync`（首次生成并提交 `uv.lock`）+ `uv run ruff check .`。
  - `uv run pytest --collect-only`。
  - 后端没起时 conftest 探测 skip 全绿（exit 0）。
  - `uv run pre-commit run --all-files` 全绿。
- 渲染过的项目先跑 `scaffold.py verify --dir <项目根>` 扫残留。
  - 再按渲染内容跑对应冒烟：栈用 `--stack`，条目用 `--item`。

完成判据：各部件冒烟全过，无残留占位符。

### 步骤 5：质量度量 CLI 检查

必做，机器级一次装多项目复用。

- 跑 `nexusops-insight metrics doctor`。
- 检查默认目录 `~/.nexusops/tools`，`NEXUSOPS_HOME` 改根、`QUALITY_TOOLS_DIR` 改工具目录。
- 确认 `crapper/`、`dryer/`、`mutator/` 三库齐备，mutator 与 crapper 同级。
- 确认项目 `.gitignore` 含 `.metrics/`。
- `[缺失]` 跑 `nexusops-insight metrics install` 补齐。
- insight 不可用才手工 clone。
- 网络不通即报阻塞，不继续初始化。
- 三库是质量硬门必需依赖，不降级、不跳过。
- 布局与调用细节以 `code-quality:quality-metrics` 为准。

完成判据：doctor 无 `[缺失]`。

### 步骤 6：全局架构篇（条件步，料齐即产）

- 扫项目已有业务文档：PRD、backlog、原型、需求文档。
- 有业务文档 → 加载 `architecture:architecture-method`（正文即架构契约与证据模型）：
  - 建模走其 system-modeling 视图
  - `diagramming:diagram-method`
- 初始化阶段无业务代码，按目标态蓝图建模，节点 `state=proposed/target`。
- 模块划分与架构建模按项目现状判断，不套模板。
- 出 L1 系统上下文 + L2 容器/模块视图，图源由 `diagramming:diagram-method` 选型落盘。
- 按 `ainmm:ainmm-knowledge` 的结构 reference 落 `architecture/`。
- 内容最低集按 `architecture:architecture-method`。
  - 技术标准引用本 skill references 不重写，业务全景撑领域划分/边界/横切决策。
  - 目录未建则首篇落盘即建。
- architecture / diagramming 未装或加载失败：
  - 不硬写纯文字清单。
  - 交接语标注「架构方法论未接入，全局架构篇待 architect 补产（需启用 architecture + diagramming 插件）」。
- 没有业务文档：
  - 跳过不硬产。
  - 交接语标注「全局架构篇待首个需规时由 architect 补产」。

完成判据：有业务文档则架构篇落盘，无则交接语标注待补。

### 步骤 7：交接

- 编码加载对应栈 skill。
- 上下文初始化交 `ainmm:ainmm-init`。从 `/project:new` 进入时入口已执行，不重复。
- 后续交付走 `/agile-dev:director`。

完成判据：交接报告含栈 skill、上下文入口与后续交付入口。

## 二、对账：按预设补齐存量

### 步骤 1：确认对账范围

问清这次对哪些部件（后端 / 前端 / autotest / 镜像部署，或全部），并先确认栈。

- 后端栈用 Grep 依证据判断：`pom.xml` 为 Java、`pyproject.toml` 为 Python-FastAPI、`go.mod` 为 Go。
- 前端栈用 Grep `package.json` 判断 React 或 Vue。
- 拿不准问用户，不瞎猜。

完成判据：对账部件与栈均有确认结果。

### 步骤 2：扫现状

逐部件读项目实际配置。

- 后端 Java：读 pom.xml 的 properties 版本、依赖、模块结构。
- 后端 Python：读 pyproject.toml / uv.lock、alembic.ini、ruff/mypy/pytest 配置、src/app 目录骨架。
- 后端 Go：读 go.mod 的 module/go/toolchain/依赖、go.sum、sqlc.yaml、Makefile 目标。
  - 另读 Dockerfile、cmd/internal 目录骨架、测试 build tag。
- 前端：读 package.json 的依赖、scripts、配置文件存在性。
  - 另读 `design-tokens.json` / `scripts/design-tokens.mjs` / `src/styles/generated/`。
  - 另读 `eslint.design-rules.mjs`，核对 prettier 配置是否唯一。
- autotest：读 pyproject.toml / uv.lock、pytest.ini、.pre-commit-config.yaml、ruff 配置、目录骨架。
  - poetry.lock / requirements.txt / .flake8 / black 配置均为必须迁移信号。
  - 另读 `config/settings.yaml` / `config/environments.yaml`（多环境）。
  - 另读 `utils/env_config.py` 与 `.env.example`。
- 镜像：读 Dockerfile / docker-compose.yml / .env.example。

完成判据：各部件配置已读，栈证据齐。

### 步骤 3：逐项对表

#### 人工核对

- 人工核对注释门配置（无 CLI 规则时按 standards 对应节逐项看）。
  - Java：两件 XML + pom 绑定 + 旧基线 `@author` / `@date`。
  - Python：ruff `D`。
  - 前端：eslint-plugin-jsdoc。
- 人工核对 lint 圈范围配置（无 CLI 规则时按 standards 对应节逐项看）。
  - 解析失败 / 非法条目 / 圈定路径不存在 → missing。
  - pytest 栈未圈范围且项目有 .py → info 提示。

#### 对表与迁移

- 读对应 reference 的版本表 + 必配清单 + Checklist，逐项 diff。
- 基准为 [references/standards/](references/standards/) 八份标准。
- 版本、命令、红线照抄，不自行替换。
- 版本漂移 → 必读 [references/migration/](references/migration/) 下当前栈文件。
- 未涉版本漂移不加载 migration/ 下文件。
- 只改单栈时只读对应栈节。

#### 四类处置

- 按四类处置：
  - 缺：标准「必配」项在项目里找不到，含依赖、配置文件、骨架目录。列出，用户确认后按 reference 补齐。
  - 漂：同一项存在但与基线不同。
    - 版本漂移按基线迁移（默认动作）。列目标版本、breaking 风险、迁移步骤，用户确认范围后执行。
    - 版本漂移不默认保留旧版本。确需保留须写明理由与复评时间，记入项目 README/AGENTS.md。
    - 形态/换栈偏移（pip vs uv、antd vs element-plus、换 DB）只识别，本 skill 不实施。
    - 偏移项指路 architect 或 `/agile-dev:director`。
  - 按需：标准标注「按需」的项没配（如 openpyxl 或 POI），跳过不报或一行带过。
- Python 工具链不设「保留偏离」，必须迁移到 uv + ruff。执行闸门见「五、红线」。

完成判据：四类处置逐项有结论。

### 步骤 4：确认后补齐

- 缺项按 reference 落依赖 + 配置 + 骨架目录，逐项标注「补了什么、怎么验证」。
- 动存量文件前先读原文件，合并式补齐，不整体替换。
- 模板化项目（有 `.scaffold.json`）只对收录条目做模板 diff/update。
  - 收录条目：Dockerfile / compose / deploy / autotest。
  - 先跑 `scaffold.py diff <item> --dir <项目根>` 看上游差异。
  - 确认后跑 `scaffold.py update <item> --dir <项目根>`。
  - update 只覆盖 hash 未变的文件。项目改过的一律跳过并列出，不自动合并。
  - 项目骨架（`managed: false`）永远不重渲染。
  - `diff` 输出含模板版本（`recorded_version` → `source_version`），版本漂移写入对账报告。
  - `removed-upstream`（上游已删除的条目文件）默认保留。清理须带 `--prune` 并确认文件未被项目改动。
- 无 `.scaffold.json` 的存量项目走逐项对账，不做模板 diff。
- git 门禁对表与补装：项目根跑 `bash "${CLAUDE_PLUGIN_ROOT}/scripts/git-gate.sh" <项目根>`。
  - 输出「已就位 / 已配置」即绿。
  - 「⚠ 未覆盖」说明项目有自定义 pre-push，列入报告交用户决策。

完成判据：补齐项均带验证方式，存量文件未被整体覆盖。

### 步骤 5：冒烟复验

对齐 reference 各自 Checklist 的冒烟项，补齐后必须复验，不只改文件。

- 后端 Java：`mvn compile`。
- 后端 Python：`uv sync` + `ruff check` + `mypy src` + `/health`。
- 前端：`pnpm dev` / `pnpm test` 空跑。
- autotest：后端没起时 SKIPPED 全绿。
- 镜像：compose 起 health 200。

完成判据：各部件冒烟项全过，证据写进报告。

### 步骤 6：质量度量 CLI 检查

必做，机器级。

- 跑 `nexusops-insight metrics doctor`。
- 检查默认目录 `~/.nexusops/tools`，`NEXUSOPS_HOME` 改根、`QUALITY_TOOLS_DIR` 改工具目录。
- 确认 `crapper/`、`dryer/`、`mutator/` 三库齐备，mutator 与 crapper 同级。
- 确认项目 `.gitignore` 含 `.metrics/`。
- `[缺失]` 跑 `nexusops-insight metrics install` 补齐。
- insight 不可用才手工 clone。
- 网络不通即报阻塞，不继续对账。
- 三库是质量硬门必需依赖，不降级、不跳过。
- 已装齐则跳过（幂等）。

完成判据：doctor 无 `[缺失]`。

### 步骤 7：lint 圈范围对账（条件步，机器级）

- 项目接规则 lint（hook / launcher / 手动全量）时，在项目根 `project.yaml` 配 lint 圈范围。
  - 配置键：`nexusops.rules.lint.scan_paths`，按栈圈定生效目录。
  - 旧 `.claude/nexusops-plugins.yaml` 迁移期兼容。
- pytest 栈必圈：接口测试专项，不圈则全仓 .py 进检查面。
- 条目相对 `project.yaml` 所在目录即项目根解析，前缀包含判定，findUp 最近配置优先。
- 其余栈按工程布局按需。
- 语义按 `nexusops-plugins lint` 的项目级圈范围说明执行。
- 补齐后按 standards 清单人工复核 missing 清零。
- 项目不接 lint 或无对应栈源码可跳过（幂等）。

完成判据：missing 清零或明确跳过理由。

### 步骤 8：报告

对账报告必含：

- 对账结果：绿 / 缺 / 漂 / 按需四类计数。
- 补齐清单（文件:行 + 内容）与冒烟证据。
- 保留偏离清单：理由 + owner + 复评期限，无期限不得保留。
- 每项补齐附一行「如何回退」。

完成判据：四类计数、证据、回退行齐备。

## 三、标准速查

后端：

- Java：[standards/java.md](references/standards/java.md)
  - JDK 25 + Boot 4.1 + MyBatis-Plus 3.5(boot4) + MapStruct。
  - PostgreSQL 18 + Flyway 12 + springdoc 3。
  - DDD 五模块 + Checkstyle 注释门（C1–C10）。
- Python：[standards/python.md](references/standards/python.md)
  - Python 3.13 + uv + FastAPI + pydantic v2 + SQLAlchemy 2.0 + Alembic。
  - ruff/mypy strict，api/service/repository/models/clients 分层 + ruff `D` docstring 门。
- Go：[standards/go.md](references/standards/go.md)
  - Go 1.26 + net/http（+Chi 按需）+ sqlc/pgx + slog + Prometheus + 标准库 testing。
  - cmd/internal/pkg 骨架 + gofmt/vet/-race。
  - Go 骨架不由模板库渲染，按 reference 与 `go:` skill 手工搭建。

前端：

- React：[standards/react.md](references/standards/react.md)
  - Node 24 + pnpm + Vite 8 + React 19 + TS 6 + Tailwind 4 + vitest 5。
  - UI 库未确定默认 shadcn/ui（禁手搓）+ eslint-plugin-jsdoc 注释门。
- Vue：[standards/vue.md](references/standards/vue.md)
  - Node 24 + pnpm + Vite 8 + Vue 3.5 + TS 6 + vue-router 5 + pinia 4。
  - element-plus + Tailwind 4 + vitest 5。
  - UI 库未确定默认 element-plus（禁手搓）+ eslint-plugin-jsdoc 注释门。
- 纯静态：[standards/vanilla.md](references/standards/vanilla.md)
  - Node 24 + pnpm + Vite 8 + TS 6 + Tailwind 4 + 原生 DOM/Web Components + vitest。
  - 不用 React/Vue + eslint-plugin-jsdoc 注释门。
- 设计系统：`ui:design-system`
  - 根 `design-tokens.json` 单一真相 + 生成物漂移门 + 设计红线 eslint。
  - 前端部件必做。

测试与部署：

- autotest：[standards/autotest.md](references/standards/autotest.md)
  - py3.13 + uv 管包（强制）+ pytest 9 + allure-pytest + pytest-bdd + DB 驱动。
  - AO 骨架：BaseAO / ApiReply / 断言族 / DB 只读断言 / poll / Fake。
  - BaseFactory / BasePage / Model 基类，业务不落。
  - BDD 集中装配 + pre-commit ruff 门禁（行宽单处配置）。
- 镜像：[standards/images.md](references/standards/images.md)
  - temurin 25-jre 非 root + 宿主构建只 COPY + compose + PG 18。

工具链模板：[references/templates/](references/templates/)

- Python：dependency-baseline / pyproject-template / legacy-black-migration。
- Go：golangci-config / makefile-template。

## 四、版本基线迁移（按栈）

版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

按漂移栈读对应文件：

| 漂移栈 | 读哪份 |
| --- | --- |
| Python | [python.md][py] |
| Java | [java.md][java] |
| Go | [go.md][go] |
| 前端 | [frontend.md][fe] |
| autotest | [autotest.md][at] |
| 镜像与部署 | [images.md][img] |

[py]: references/migration/python.md
[java]: references/migration/java.md
[go]: references/migration/go.md
[fe]: references/migration/frontend.md
[at]: references/migration/autotest.md
[img]: references/migration/images.md

## 五、红线

- 禁初始化阶段实现业务代码。只落骨架、必配基础组件与健康检查。
- 禁技术栈/部件未经用户确认就动工。React/Vue/纯前端、UI 组件库、DB 选型必须先问。
- 禁跳过 AskUserQuestion 确认版本基线。整个版本基线逐项确认后才可编码/落盘。
- 禁搭骨架时把必配项降为「按需补」。各 reference 的「必配」清单是硬要求。
- 禁现场漂移版本基线。项目确需偏离先向用户确认并记入项目 README/AGENTS.md。
  - 基线本身要改则改本插件发版。
- 禁 Python 项目用 poetry / pip / black / isort / flake8。工具链固定 uv + ruff。
  - 存量项目必须迁移，不提供「保留偏离」选项，向用户明确列为必做项。
  - 迁移执行按 [legacy-black-migration.md](references/templates/legacy-black-migration.md)。
  - 配置模板见 [pyproject-template.md](references/templates/pyproject-template.md)。
  - 迁移期可临时保留旧命令，但列为阻塞项，不得作为终态记入「保留偏离」清单。
- 禁把各栈编码方法论复制进本 skill。真相源在各栈 skill，本 skill 单向引用。
- 禁现场改注释门规则。`checkstyle-comments.xml` 只从 `java:java-coding-style` 原样拷贝。
  - 规则要变先改插件发版。
- 禁关注释门。Java Checkstyle、前端 `eslint-plugin-jsdoc`、Python ruff `D` 一律开，违规即 Gate1 红。
  - 确需放宽按规则精确 ignore，不关整族、不加 skip。
- 禁设计令牌只写在 DESIGN.md 或手写进 CSS。
  - 值只在根 `design-tokens.json` 与生成物里，生成物禁手改。
  - 存量项目对账时必须迁到根 `design-tokens.json`。
- 禁设计红线只写文档不落 eslint。
  - 可机器判定的设计约束必须进项目 `eslint.design-rules.mjs`，Gate1 强制。
- 禁未经用户确认动存量。版本漂移默认按基线迁移，确认范围后执行。
  - 确需保留必须写理由 + owner + 复评期限，无期限不得保留。
  - 记入项目 README/AGENTS.md。
- 禁迁移与业务改动混提交。每项版本迁移单独提交，迁移失败可整体回退。
- 禁只改一处版本。同一版本散布多处时逐处同步，漏一处即混搭。
  - 多处指 pom、pyproject、package.json、pre-commit、Dockerfile、compose、.env、部署脚本。
- 禁换栈迁移的实施。组件库/DB/包管理形态大迁移只识别 + 指路，不越界改存量代码。
  - 唯一例外：Python 工具链迁移（poetry/pip/black/isort/flake8 → uv + ruff），先向用户确认范围。
  - 迁移本身是强制项。
- 禁盲覆盖项目已有配置。合并式补齐，不动项目自有内容。
- 禁补齐后不冒烟就报完成。每个部件按其 Checklist 复验。
- 禁 Java 注释门设保留偏离。所有 Java 项目必须接 Checkstyle 注释门。
  - 配置原样拷贝，规则真相源在 `java:java-coding-style`。

## 六、验收

逐栈验收项：

- Java：[standards/java.md](references/standards/java.md) 的 Checklist。
- Python：[standards/python.md](references/standards/python.md) 的 Checklist。
- Go：[standards/go.md](references/standards/go.md) 的 Checklist。
- React：[standards/react.md](references/standards/react.md) 的 Checklist。
- Vue：[standards/vue.md](references/standards/vue.md) 的 Checklist。
- 纯静态：[standards/vanilla.md](references/standards/vanilla.md) 的 Checklist。
- autotest：[standards/autotest.md](references/standards/autotest.md) 的 Checklist。
- 镜像：[standards/images.md](references/standards/images.md) 的 Checklist。

三条机器可判定验收命令，全部退出 0 才算过：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" verify --dir <项目根>
nexusops-insight metrics doctor
nexusops-plugins lint --changed
```
