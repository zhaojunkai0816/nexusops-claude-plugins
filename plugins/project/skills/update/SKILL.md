---
name: update
description: 存量项目对团队标准的对账与补齐——扫描现状逐项对表（版本漂移/必配缺失/骨架缺口），三分类处置（缺→补 / 漂→问 / 按需→跳），确认后补齐并冒烟复验。当用户要「检查项目配置、对表标准、补齐配置、配置体检、缺依赖/缺配置、版本落后要不要升、技术栈对齐标准」时使用。 不要用于：从零初始化项目（查 project:new）、换栈迁移的实施（antd→element-plus / 换 DB 这类改存量代码的迁移不自动做——本 skill 只识别偏离并问用户，实施按规模走 architect / /agile-dev:director 或先改插件基线）、AI 上下文对账（/ainmm:update）、CRG 图谱对账（/ainmm:update 的 crg 类或 /code-review-graph:setup）。
---

# update —— 存量项目对表补齐

> 基准与 project:new 同源：插件级 [references/](../../references/) 八份标准（java / python / go / react / vue / vanilla / autotest / images）——**new 正向对表落盘，本 skill 反向对账补齐**，单一真相源。幂等：已是绿的项跳过，跑多次结果一致。
> 场景：项目初始化时没按标准配齐（缺 allure/DB 驱动/faker 这类）、版本落后于基线、回头补某个部件。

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
     - 后端：[java](../../references/java.md) / [python](../../references/python.md) / [go](../../references/go.md)
     - 前端：[react](../../references/react.md) / [vue](../../references/vue.md) / [vanilla](../../references/vanilla.md)
     - 测试/镜像：[autotest](../../references/autotest.md) / [images](../../references/images.md)
   - 逐项 diff 后产出对账报告：

   | 分类 | 判定 | 处置 |
   | --- | --- | --- |
   | **缺**（必配项没有：依赖/配置文件/骨架目录） | 标准「必配」清单里的项项目里找不到 | 列出 → 用户确认后按 reference 补齐 |
   | **漂**（版本偏离基线 / 形态偏离：pip vs uv，requirements vs pyproject） | 同一项存在但与基线不同 | **版本漂移按基线迁移**（默认动作）：列目标版本、breaking 风险、迁移步骤 → 用户确认范围后执行（见「版本基线迁移矩阵」）；**形态/换栈偏移**（pip vs uv、antd vs element-plus、换 DB）只识别 + 指路 architect / /agile-dev:director，本 skill 不做实施。版本漂移不默认保留旧版本；确需保留须写明理由与复评时间并记入项目 README/AGENTS.md |
   | **按需**（标准标注「按需」的项没配） | openpyxl/POI 这类 | 跳过不报，或一行带过 |

   **Python 工具链不设「保留偏离」**：poetry / pip / black / isort / flake8 → **必须迁移到 uv + ruff**（按 `python:python-quality-gates` 的 `references/legacy-black-migration.md` 执行，配置见 `references/pyproject-template.md`）。迁移期可临时保留旧命令，但列为阻塞项，不得作为终态记入「保留偏离」清单。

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

## 版本基线迁移矩阵

基线真相源是同目录 [references/](../../references/)（new 与 update 共用）。版本漂移按下列目标迁移，**每项迁移单独提交，不与业务改动混在一起**：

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

- **设计令牌（必补）**：
  - 无根 `design-tokens.json` 而 DESIGN.md 有令牌 frontmatter → 按 [design-tokens](../../references/design-tokens.md) 搬迁：令牌值进 JSON，DESIGN.md 只留叙述 / `preset:` 锚。
  - 拷 `"${CLAUDE_PLUGIN_ROOT}/scripts/design-tokens.mjs"` 到项目 `scripts/`（已存在则与插件现行版本逐字比对，不同默认覆盖——纯机械件）；生成 `src/styles/generated/`，全局 CSS 手写令牌块换 import。
  - package.json 加 `tokens:generate` / `tokens:check`，Gate1 跑 `check`；存量迁移逐页回归，不一次全量替换。
- **设计红线（必补）**：项目无 `eslint.design-rules.mjs` → 按 [design-lint](../../references/design-lint.md) 落规则并接入 `eslint.config.js`；存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。规则命中即 Gate1 红。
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

## 红线

- **禁**未经用户确认动存量——版本漂移默认按基线迁移（确认范围后执行），但**不默认保留旧版本**；确需保留必须写理由与复评时间。形态/换栈偏移只识别指路，不做实施。**例外**：Python 工具链（poetry/pip/black/isort/flake8 → uv + ruff）不设保留偏离，必须迁移（向用户明确列为必做项，按确认流程实施）。
- **禁**迁移与业务改动混提交——每项版本迁移单独提交，迁移失败可整体回退。
- **禁**只改一处版本——同一版本散布在 pom/pyproject/package.json/pre-commit/Dockerfile/compose/.env/部署脚本时逐处同步，漏一处即混搭。
- **禁**换栈迁移的实施（组件库/DB/包管理形态大迁移）——识别 + 指路，不越界改存量代码；**例外**：Python 工具链迁移按 `python:python-quality-gates` 的 legacy 指引实施（先向用户确认范围，迁移本身是强制项）。
- **禁**盲覆盖项目已有配置——合并式补齐（往 pom 的 properties 加行、往 markers 加枚举），不动项目自有内容。
- **禁**补齐后不冒烟就报完成——每个部件按其 Checklist 复验。
- **禁** Java 注释门设保留偏离——所有 Java 项目必须接 Checkstyle 注释门（配置原样拷贝，规则真相源在 `java:java-coding-style`）。
- **禁**关注释门：前端 `eslint-plugin-jsdoc` / Python ruff `D` 同 Java 一样必开，违规即 Gate1 红；精确 ignore 可以，关整族/skip 不行。
- **禁**设计令牌继续留在 DESIGN.md 当唯一副本——存量项目对账时必须迁到根 `design-tokens.json`；生成物禁手改。
- **禁**设计红线只写文档——可机器判定的约束必须落 `eslint.design-rules.mjs` 并在 Gate1 强制。
- **注释门配置文件缺失 = 不合规项（不是建议补）**：`checkstyle-comments.xml` + `checkstyle-suppressions.xml` / `eslint-plugin-jsdoc` 依赖与规则 / ruff `D` select——团队要求**每个项目必须有**；对账时一律按「缺」强制补齐后才算完成，不设保留偏离、不做 baseline。

## Checklist（每次对账完）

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
