# Verification Gates（验证门禁映射）

> 把项目已有的验证手段显式映射到 AINMM 的 Gate1-4，让人与 AI 都清楚**「改完跑什么、什么算过」**。
> 配合陷阱清单（各栈插件的 pitfalls reference：`java:java-coding-style` 的 `references/java-pitfalls.md`、`react:react-coding-method` 的 `references/react-pitfalls.md`、`pytest:api-test-method` 的 `references/pytest-pitfalls.md`，加上本插件 [general.md](general.md)，项目侧填实为 `.claude/rules/known-bad-patterns.md`）：门禁报错时应能回答「违反了什么规则 + 为什么是问题 + 怎么修」。

## Gate 0 - 提交前门禁（pre-commit hook）

提交前自动校验，拦截不合规提交。由 git pre-commit hook 触发，无需手动跑。参考脚本：[scripts/check-version-bump.sh](scripts/check-version-bump.sh)。

### 前端项目（React / Node.js）

| 校验项 | 触发条件 | 通过标准 | 接入方式 |
| --- | --- | --- | --- |
| lint + format | staged 的 `src/*.ts/tsx`（排除 test/spec/d.ts） | eslint/prettier 零错（lint-staged 增量处理） | husky pre-commit + lint-staged |
| 版本号 + CHANGELOG 同步 | staged 含产品代码 | `package.json`（version 字段）+ `CHANGELOG.md` 必须同步 staged | husky pre-commit 追加 `bash scripts/check-version-bump.sh` |

> 版本号规则见项目 `versioning.md`：feat/fix/refactor/perf 必须 bump 版本 + 写 CHANGELOG（同一次提交）。纯文档/脚本/配置/测试文件不触发版本校验。

### Java 后端项目（Maven / Spring Boot）

| 校验项 | 触发条件 | 通过标准 | 接入方式 |
| --- | --- | --- | --- |
| 版本号 + CHANGELOG 同步 | staged 含产品代码（`src/main/*.java`，正则适配 Maven 多模块 `**/src/main/`） | `pom.xml`（`<version>` 标签）+ `CHANGELOG.md` 必须同步 staged | `.githooks/pre-commit` + `git config core.hooksPath .githooks`（后端无 npm，不用 husky） |

> Java 后端无 lint-staged/eslint，lint 靠 Gate1 编译 + Gate2 架构审查（code-review-graph `detect_changes`）。若项目接了 spotless/checkstyle，可在 pre-commit 追加 `mvn spotless:check`。

### 浏览器扩展项目（manifest.json）

| 校验项 | 触发条件 | 通过标准 | 接入方式 |
| --- | --- | --- | --- |
| 版本号 + CHANGELOG 同步 | staged 含产品代码（`src/*.js`） | `manifest.json`（`version` 字段）+ `CHANGELOG.md` 必须同步 staged | `.githooks/pre-commit` + `git config core.hooksPath .githooks` |

### 校验脚本逻辑

`git diff --cached --name-only` 取 staged 文件 -> grep 产品代码正则（`(^|/)src/main/.*\.(java|kt)$` 或 `(^|/)src/.*\.(ts|tsx|js|jsx)$`，排除 test/spec/d.ts）-> 命中则检查 CHANGELOG + 版本文件（`pom.xml` / `package.json` / `manifest.json`）是否也在 staged 列表 -> 缺则 `exit 1` 拦截。项目侧复制 [scripts/check-version-bump.sh](scripts/check-version-bump.sh) 到 `scripts/` 即可。

## Gate 1 - 编译 / 类型

最低门槛：代码能编译通过、类型正确。

| 目标 | 命令 | 通过标准 |
| --- | --- | --- |
| 后端单模块（+依赖） | `mvn -q -pl <项目后端模块A>,<项目后端模块B> -am compile`（按项目实际模块名） | BUILD SUCCESS |
| 后端全量 | `mvn -f <项目对应后端 pom 路径> clean compile -DskipTests` | BUILD SUCCESS |
| 改了 base 先重装 | 项目 base 模块（若有）`mvn -q -pl <项目-base-某模块> -am install -DskipTests`（按项目实际模块名） | BUILD SUCCESS（其他服务才能拿到新 base） |
| 前端类型 | 项目对应前端模块 `pnpm type-check`（按项目实际包管理器与模块路径） | tsc 零错 |
| 前端 lint | 项目对应前端模块 `pnpm lint`（按项目实际包管理器与模块路径） | eslint 零错（`lint:fix` 自动修） |

## Gate 2 — 架构 / 约束

DDD 分层合规、无循环依赖、不违反陷阱清单（`java:java-coding-style` 的 `references/java-pitfalls.md`、`react:react-coding-method` 的 `references/react-pitfalls.md`，加上本插件 [general.md](general.md)，项目侧填实为 `.claude/rules/known-bad-patterns.md`）。

| 手段 | 用法 | 关注 |
| --- | --- | --- |
| **code-review-graph** `detect_changes` | 改完后跑，看风险打分 + 受影响函数/流 | 改动是否越层（web 直接碰 infra、domain 引入 Spring 注解等） |
| `get_impact_radius` / `get_affected_flows` | 评估改动爆炸半径 | 是否意外波及无关执行路径 |
| rules 自检 | 对照 `java:java-coding-style` / `react:react-coding-method`（命名、分层、样式、API 放置合规） | 命名、分层、样式、API 放置合规 |
| known-bad-patterns | 逐条核对 | `javax.*`、`saveOrUpdate`、裸 `name()`、硬编码色值、`@/` 别名等 |

> code-review-graph 图谱由 git post-commit hook 在提交后增量更新本仓库图谱（提交哪个仓库就更新哪个），无需手动 build；未提交的改动不进图谱，需手动 `code-review-graph update --repo <path>` 刷新。

## Gate 3 — 单元测试

| 目标 | 命令 | 通过标准 |
| --- | --- | --- |
| 后端单测 | `mvn -f <项目对应后端 pom 路径> test` | 测试全绿 |
| 后端测试编译 | `mvn -f <项目对应后端 pom 路径> test-compile` | BUILD SUCCESS（先确保测试代码本身能编译） |
| 后端覆盖率 | 跑完 `mvn ... test` 后看 `*-domain｜*-biz/target/site/jacoco/index.html` | 新增/修改的服务类覆盖率不下降（JaCoCo 已接入 base pom；覆盖率基线按项目实际，已测服务类建议 75–100%） |

> JaCoCo 已接入项目 base 父 pom（`prepare-agent` + `report`），`mvn test` 自动生成 `target/site/jacoco/`（HTML/CSV/XML）。写法约定与分层策略见 `junit:junit`。未常驻硬 `jacoco:check` 阈值（见 pom 注释），靠人工 ratchet「不下降」。

## Gate 4 — 集成 / 端到端

需要后端服务在跑（按项目实际用 compose/启动脚本起全栈；网关若存在，应对外暴露，后端服务在内部）。**若项目有网关，网关是唯一入口**：pytest、调试、前端一律走网关端口，禁止直连后端服务端口（绕过网关 = 越权，可伪造可信头）。

| 目标 | 命令 | 通过标准 |
| --- | --- | --- |
| 全量 API 测试 | 项目对应 pytest 入口命令（在项目对应 pytest 目录，按项目实际） | 全绿 |
| 按域 | `poetry run pytest tests/ -m <域标记>`（按项目实际 marker） | 该域全绿 |
| 冒烟 | `poetry run pytest -m smoke` | 核心链路通 |
| 回归 | `poetry run pytest -m regression` | 无回归 |
| 端到端 | `poetry run pytest -m e2e` | 完整业务链路通 |
| 单测 | `poetry run pytest tests/path/to/test_xxx.py -k test_name` | 该用例通过 |

测试登录：按项目实际账号/密码（与改密规则一致；后端落库哈希按项目约定）。响应成功 = `code == 0`（按项目实际响应约定）。

## 前端可视化验证

需要 `pnpm dev` 起前端 + 后端在跑。优先用 **code-review-graph MCP** 或浏览器（Playwright/chrome-devtools MCP）走真实交互，确认：
- 三主题（antd / arco / arcoDark）切换无样式塌陷
- 表格宽屏填满不滚、窄屏横滚且首末列固定（见 `react:react-coding-method`）
- 状态展示「点+字+色」三件套，不只靠颜色
- 首进无 reset.css 层叠 bug（文字变黑 → 见 `react:react-coding-method` 的 `references/react-pitfalls.md` 诊断条）

## 默认改动后的最小验证集

- 纯后端：Gate0（pre-commit 自动）-> Gate1（`mvn compile`）-> Gate2（`detect_changes`）-> 触及逻辑则 Gate3
- 纯前端：Gate0（pre-commit 自动）-> Gate1（`type-check` + `lint`）-> Gate2（rules 自检 + 图谱）
- 跨端 / 接口变更：补 Gate4（pytest 对应 marker）
- 改项目 base（若有）：先 `install` base，再验依赖它的服务
