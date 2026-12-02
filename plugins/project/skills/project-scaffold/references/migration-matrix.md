# 版本基线迁移矩阵

基线真相源是同目录 [standards/](standards/) 与 [templates/](templates/)（新建与对账共用）。版本漂移按下列目标迁移，每项迁移单独提交，不与业务改动混在一起：

## 迁移：Python

基线见 [standards/python.md](standards/python.md)。

- Python 3.12 → 3.13，三处配置同改：
  - `requires-python = ">=3.13"`。
  - `ruff target-version = "py313"`。
  - `mypy python_version = "3.13"`。
  - `.python-version` 写 `3.13`。
  - Dockerfile 两阶段 `python:3.13-slim`。
  - `uv lock` 重算。
- 工具链：ruff `0.17.4`（pre-commit rev 同步）、pre-commit-hooks `v6.0.0`、mypy `2.4.1`、uv `0.13.7`。
- 测试/依赖目标版本：pytest `9.2`、pytest-asyncio `1.4`、pytest-cov `7.1`、polyfactory `3.5`。
  - 另有 redis `8.1`、structlog `26.1`、gunicorn `26`。
  - 逐项改 `[dependency-groups] dev` / `[project.dependencies]` 后 `uv lock`。
- 注释门（必补）：ruff `D` 未开 → 按 [standards/python.md](standards/python.md) 二.2 注释门补齐。
  - `select = ["D"]` + `convention = "google"` + 中文 ignore。
  - ignore 清单：`D400` / `D415` / `D105` / `D107` / `RUF001-003`。
  - `__init__.py` 豁免 `D104`。
  - 补齐后 `uv run ruff check .` 零错。
- 冒烟：`uv sync --frozen` → `ruff format --check .` → `ruff check .`。
  - `mypy src` → `pytest`。

## 迁移：Java（[standards/java.md](standards/java.md)）

### JDK 升级

- JDK 17/21 → 25：根 pom `<java.version>25</java.version>`，maven-compiler `release` 25。
  - CI 镜像与运行时镜像 `eclipse-temurin:25-jre(-alpine)` 同步。

### Boot 4 跨代升级顺序

- Boot 3.x / 4.0 → 4.1.2（starter-parent）。Boot 4 是跨代升级，按下列顺序逐项迁移，每项单独验证：
  - starter 换名（旧名被上游弃用，迁移期先换名再清理）：
    - `spring-boot-starter-web` → `-webmvc`。
    - `-json` → `-jackson`。
    - `-aop` → `-aspectj`。
  - 接口文档切 springdoc 3.2.0：删旧接口文档组件依赖，引 `springdoc-openapi-starter-webmvc-ui`。
    - UI 地址切 `/swagger-ui/index.html`。
    - 配置迁到 `springdoc.*`。
    - 生产关文档改 `springdoc.swagger-ui.enabled: false`（细节查 `java:java-api-doc`）。
  - MyBatis-Plus：
    - `mybatis-plus-spring-boot3-starter` → `mybatis-plus-spring-boot4-starter`。
    - 版本 3.5.18。
    - 3.5.17+ 起包路径变为 `com.baomidou.mybatisplus.spring.service(.impl)`。
    - `IService`/`ServiceImpl` 全项目改 import（旧路径无兼容类）。
  - Jackson 2 → 3：Boot 4 默认 `tools.jackson`。
    - 自定义序列化器/反序列化器、`ObjectMapper` 自定义 Bean、Redis 多态序列化逐个验。
    - 注解仍 `com.fasterxml.jackson.annotation`。
  - Flyway 11 → 12（BOM 管）：PG 继续连引 `flyway-database-postgresql`，迁移脚本与命名不变。

### 依赖目标版本、换栈评估与注释门

- 依赖目标版本：MyBatis-Plus `3.5.18`（boot4 starter）、JaCoCo `0.8.16`。
  - java-jwt `4.5.0`、easyexcel `4.0.3`、redisson starter `4.8.0`、resilience4j `2.3.0`。
  - Spring Cloud `2025.1.4`、Spring Cloud Alibaba `2025.1.0.0`。
  - bcprov `1.80`、springdoc `3.2.0`。
- RocketMQ / 文件存储：`rocketmq-spring-boot-starter` 2.3.6（Boot 2.7 基线）在 Boot 4 不保留。
  - 改 SCA `spring-cloud-starter-stream-rocketmq`（编程模型要改）或 `rocketmq-client-java` 自行封装。
  - `x-file-storage` 无 Boot 4 starter。
  - 改 `spring-cloud-aws-starter-s3` 或官方 SDK 在 infra 层包 `FileStorageService`。
  - 这是换栈级迁移，只识别并指路 architect / `/agile-dev:director`，本 skill 不直接实施。
- 注释门（必补，不设保留偏离）：缺两件 checkstyle XML 或 pom 未绑 `validate` 时补齐。
  - 两件指 `checkstyle-comments.xml` / `checkstyle-suppressions.xml`。
  - 从 `java:java-coding-style` 的 `references/` 原样拷贝（同目录）。
  - 绑插件：Checkstyle 14.4.0 + maven-checkstyle-plugin 3.6.0（绑法见 `standards/java.md` 三）。
  - `failOnViolation=true`、`includeTestSourceDirectory=true`。
  - 配置存在但与插件基线不一致（如旧版仍用 `JavadocType` / `WriteTag` 校验 `@author` / `@date`）→ 用现行两件覆盖。
    - 配置是拷贝件，禁手改 XML。
    - 补齐后 `mvn validate` 零违规。
- 冒烟：`mvn compile` → 启动 → `/actuator/health` 200。

## 迁移：Go（[standards/go.md](standards/go.md)）

- Go 版本：`go.mod` 的 `go` / `toolchain`、CI 镜像、Dockerfile 构建镜像三处同步到目标版本。
  - `go mod tidy` 后提交 `go.mod` / `go.sum`。
- 目录骨架：缺 `cmd/` + `internal/` 分层 → 按 [standards/go.md](standards/go.md) 的骨架逐步收敛。
  - 存量项目不一次性搬目录，按「改到即迁」处理。
- 门禁补齐：无 `gofmt -l` / `go vet` / `go build` / `go test -race` 入口时补齐。
  - 按 [standards/go.md](standards/go.md) 落 Makefile 最小目标。
  - 项目启用 golangci-lint 时配置与 CI 版本 pin，未启用不硬装。
- 生成物：有 `sqlc.yaml` / proto 时，CI 加生成后 `git diff --exit-code` 漂移门。
- 容器：Dockerfile 非多阶段/root/无 pin → 按 [standards/go.md](standards/go.md) 与 `devops:docker` 迁移。
- 冒烟：`gofmt -l .` 无输出 → `go vet ./...` → `go build ./...` → `go test -race ./...`。

## 迁移：前端（react / vue / vanilla）

### 设计系统与工程配置

- 设计系统（必补）：按 `ui:design-system` 的「存量迁移」落设计令牌与设计红线。
  - 设计令牌：根 `design-tokens.json` + 脚本 + 生成物 + tokens:check。
  - 设计红线：`eslint.design-rules.mjs` 接入 eslint。
  - 存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。
  - 规则命中即 Gate1 红。
- 配置唯一性：同目录同时存在 `.prettierrc` 与 `prettier.config.mjs` 时，`.prettierrc` 优先、Tailwind 插件静默失效。
  - 确认后删 `.prettierrc`，Gate1 加 `pnpm format:check`。

### 框架版本、Tailwind 4 与注释门

- Node 20 → 24：`engines.node >= 24`、CI/builder `node:24-alpine`、pnpm `12`。
- 构建/语言：Vite `8`（React 用 `@vitejs/plugin-react` 6，Vue 用 `@vitejs/plugin-vue` 6）。
  - TypeScript `6`、ESLint `10` + `@eslint/js` 10 + typescript-eslint `8.72`。
- React：React `19.3` + react-router `8`。
- Vue：Vue `3.5` + vue-router `5` + pinia `4` + element-plus `2.14`。
- Tailwind 3 → 4：加 `@tailwindcss/vite` 并在 vite 插件接入。
  - CSS 入口改 `@import "tailwindcss"` + `@theme inline`。
  - 删 `tailwind.config.js` / `postcss.config.js`。
  - `components.json` 的 `tailwind.config` 置空。
  - `tailwindcss-animate` 换 `tw-animate-css`。
- 注释门（必补）：缺 `eslint-plugin-jsdoc` 时按 [standards/](standards/) 前端三份（react/vue/vanilla）补齐。
  - 依赖 `eslint-plugin-jsdoc` 65.4.4。
  - flat `flat/recommended-typescript`。
  - `require-jsdoc` / `require-param` / `require-returns` 规则。
  - 补齐后 `pnpm lint` 零错。
- 冒烟：`pnpm install` → `pnpm type-check` → `pnpm lint` → `pnpm test` 空跑 → `pnpm build`。

## 迁移：autotest

基线见 [standards/autotest.md](standards/autotest.md)。

- pytest `9.2`、pytest-bdd `9.0`、pytest-check `2.10`、allure-pytest `2.16`。
- faker `40`、requests `2.34`、ruff `0.17.4`、pre-commit `4.x`。
- Python 版本与工具链同上（3.13）。
- 冒烟：`uv sync --frozen` → `ruff check .` → `pytest --collect-only` → 后端未起时 SKIPPED 全绿。

## 迁移：镜像与部署（images + `devops:docker`）

- 运行镜像：`eclipse-temurin:25-jre(-alpine)`、`node:24-alpine`。
- 数据库与中间件镜像：`postgres:18-alpine`、`mysql:8.4`、`redis:8-alpine`。
- 一处不能漏，四处一起改（只改一处会拉出混搭版本）：
  - Dockerfile 的 `FROM` / `ARG *_IMAGE` 默认值。
  - compose 的 `image:`。
  - `.env.example` 与部署脚本的镜像默认值。
- 架构后缀纪律：
  - 国内单架构源 arm64 用 `<tag>-linuxarm64`。
  - 架构敏感 `*_IMAGE` 由部署脚本 `uname -m` 解析后注入，`.env` 禁配架构敏感镜像行（见 `devops:docker` 三）。
- 冒烟：`docker compose up -d` → health 200。
- `docker image inspect <image> --format '{{.Architecture}}'` 核对架构。
