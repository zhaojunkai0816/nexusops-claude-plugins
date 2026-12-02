# Verification Gates（验证门禁底稿）

> 项目门禁唯一底稿：门禁有哪些、执行顺序、每道门判什么。`/project:new` 与 `/ainmm:update` 按检测到的栈把本稿填实为项目 `.claude/rules/verification-gates.md`（会话自动加载）——项目真实命令、模块名、覆盖率基线由 init 扫描填实，工具链模板按栈配 `project:project-scaffold` 的 references。插件 skill 不复制本稿，编码时以项目版为准；项目未 init 时按「各栈命令形态速查」的通用形态执行、不凭记忆臆造。

## 术语与门序（执行顺序）

- 门序 = 执行顺序：Gate0 提交前（pre-commit 自动）→ Gate1 编译/类型 → Gate2 架构/约束 → Gate3 单元测试 → Gate4 集成/E2E；Gate6（AC 样例变异）是条件门；性能验证是专项活动（按发布/里程碑/热路径变更节奏，唯一真相源 `performance:performance-testing`）。
- 语义名是契约，编号只是顺序索引：插件方法论用语义名、不写编号；编号只在本底稿、项目 rules 与 `agile-dev` 编排侧出现。
- 归属分层：判定口径只在本底稿；某类测试的执行方法论在域插件（接口/UI → `autotest`，性能 → `performance`，样例变异 → `autotest:test-design`）；项目真实命令在项目 rules；门序与放行策略在 `agile-dev` 编排侧。
- 单独使用域插件不需要上游门禁上下文：域插件按自己的判定口径执行；只有编排侧按交付链决定跑哪些门、何时放行。
- 配合陷阱清单（init seed 的 `.claude/pitfalls/` 底稿）：门禁报错应能回答「违反了什么规则 + 错在哪 + 怎么修」。

## 可执行入口（项目侧硬约定）

项目 rules 里的门禁命令只写脚本入口：`bash scripts/check.sh`、`bash scripts/build.sh`、`bash scripts/test.sh <受影响参数>`、`bash scripts/dev.sh`。

真实命令、顺序、重试与健康等待都在脚本里；没有对应脚本的常用操作先补薄脚本再写门禁，禁止在 rules 里堆裸命令序列，或用「记得先 clean」这类口头约定代替。

脚本必须兼容 Linux / macOS / Windows（Git Bash）：不用 GNU-only 参数与 bash 4+ 特性，解释器走 `python3 → python → py` 解析链。

Java 构建脚本必须内置坏桩防护：build 前 clean（失败重试 + 强删 target 兜底）、暂停 IDE Java 语言服务（`redhat.java` / jdt.ls）、产物扫 class 常量池的 `Unresolved compilation` 标记（`jar tf` 扫不出，无效），有坏桩即重试，仍失败则非零退出。

## Gate 0 — 提交前门禁（pre-commit hook）

提交前自动校验，拦截不合规提交。由 git pre-commit hook 触发，无需手动跑。

- 核心校验①（版本模块，选装）：普通提交禁带版本字段变更。版本字段只由发版脚本改（方法见 `project:version-management` 的 versioning.md；发版提交 `--no-verify` 过）。门禁实现在 `nexusops-plugins version check --mode freeze`（判定细节 `nexusops-plugins explain version-freeze`），薄入口 `project:version-management` 的 `references/scripts/version-gate.sh`（`MODE=freeze`）。
- 核心校验②（版本模块，选装；Java/Maven）：pom 版本一致性，拦「bump 后跟全没有」（判定细节 `nexusops-plugins explain version-pom-sync`）。门禁实现在 `nexusops-plugins version check --pom-sync`，薄入口同上（`POM_SYNC=1`）。
- 核心校验③（默认装）：commit 署名与会话 id 自动注入，不剥除；门禁 `scripts/check-ai-signature.sh`（commit-msg）。
  - 挂 commit-msg hook（只有它拿得到 message 文件路径），脚本模板：[check-ai-signature.sh](../../ainmm-norms/references/scripts/check-ai-signature.sh)。

脚本模板项目侧复制到 `scripts/` 并接入：

- 前端 husky 挂 `.husky/`。
- 无 npm 仓库直装 `.git/hooks/`：追加一行转发，逻辑本体在版本化 `scripts/`，重克隆重接一次。
- check-ai-signature.sh 挂 commit-msg。

- ①② 选装判定：由命令按版本化交付信号判定选装（非版本化项目无此二校验），`.claude/rules/versioning.md` 填实方法见 `project:version-management`。
- ③ 默认装：署名校验与版本无关；溯源台账需另接 post-commit（脚本 `--post-commit` 形态），见脚本头接入说明。

| 校验项 | 触发条件 | 通过标准 |
| --- | --- | --- |
| lint + format（前端 / Python） | staged 含 `src/*.ts/tsx`（排除 test）或 `*.py` | eslint/prettier 零错（lint-staged）或 ruff format --check + ruff check 零错 |
| 版本字段冻结（版本模块，选装） | staged 含版本文件的修改 / 重命名（pom.xml/package.json/manifest.json；新建 / 删除 / 移动清单文件不算） | 普通提交不带版本字段变更（自身 `version` / `<revision>`）；发版提交 chore(release) 走 `--no-verify` |
| pom 版本一致性（版本模块，选装；Java） | staged 含任意 `pom.xml` | 子模块 `<parent><version>` == 父 pom 自身版本；`<properties><xxx.version>` == 对应模块自身版本（脚本见 `project:version-management`） |

## Gate 1 — 编译 / 类型

最低门槛：代码能编译通过、类型正确。

- 内环只做增量编译 / 类型检查：不 `clean`、不 `package` / `verify` / `build`（归交付基线）。`clean` 只在依赖变更、语言版本切换或增量产物疑似脏（ecj 病桩）时用，属全量重编。
- 项目接入注释门机检时，`validate` / lint 违规即 Gate1 红。
- 命令形态见「各栈命令形态速查」，项目真实命令优先（项目 rules 自动加载）。

## Gate 2 — 架构 / 约束

分层 / 组织合规、无循环依赖、不违反陷阱清单。手段：code-review-graph `detect_changes` 风险打分 + `get_impact_radius` 爆炸半径 + 栈规范自检 + 踩坑逐条对照；有分层边界机器门的项目（前端 eslint boundaries、Python import-linter）随 lint 一并跑，零命中才算过。

## Gate 3 — 单元测试（受影响优先）

相关单测全绿。作用域默认只跑受影响集：改动文件对应的测试 + 被改符号的调用方测试，不是全量套件。受影响集命令按栈见「各栈命令形态速查」，项目填实版在项目 rules。

全量只在以下触发条件跑，并在证据里写明：交付基线/发版/CI、跨模块公共契约变更、影响面无法判定、用户明确要求。项目只给了全量命令时，命令形态照项目、作用域自行限定（按栈选受影响集参数），不因项目命令是全量就每次跑全量。

- 覆盖率 ratchet 不下降：新增 / 修改代码补测到项目既有基线水平；配置与基线归栈工程标准（`project:project-scaffold` references），项目 rules 填实基线。
- 返工只重跑失败 + 受影响用例，不整轮全量重跑。
- `--changed` 类参数只跑改动过的测试文件，不覆盖被改动代码影响的测试，不能替代受影响集（如 `vitest related`）。

## Gate 4 — 集成 / 端到端

需要后端服务在跑（按项目实际用 compose/启动脚本起全栈）。若项目有网关，网关是唯一入口：测试、调试、前端一律走网关端口，禁止直连后端服务端口（绕过网关 = 越权，可伪造可信头）。命令形态见 `autotest:pytest-api-autotest`。作用域同样受影响优先：接口按受影响用例/marker，UI 按受影响 spec。全量回归只在交付基线/公共契约/影响面不可判时跑，证据写触发条件。

## 前端可视化验证（交互确认）

涉及交互 / 样式的前端改动补本节：需要前端 `dev` 起 + 后端在跑。起服务的编排（单/多服务器启停 + 端口就绪等待）用 `autotest:playwright-ui-autotest` 的 `scripts/with_server.py`（先 `--help` 当黑盒用）；验证时先等 `networkidle` 再查 DOM。优先用浏览器工具走真实交互（项目内 `/playwright-cli`、Playwright MCP / chrome-devtools MCP，按项目实际可用工具），确认：

- 主题切换无样式塌陷（多主题 / 暗色项目重点看组件库变量链是否跟随，如 EP 的 `--el-*`）
- 表格宽屏填满不滚、窄屏横滚且首末列固定（按项目表格组件实际）
- 状态展示「点+字+色」三件套，不只靠颜色
- 路由切换后无残留定时器副作用（控制台无卸载后告警）；首进无 reset.css 层叠 bug（文字变黑 → 先查未分层 reset.css）

页面查看工具分工（别混用）：

| 工具 | 是什么 | 何时用 |
| --- | --- | --- |
| CLI 驱动浏览器（如 `/playwright-cli`） | 项目内 skill，终端 CLI 连续操作（open/snapshot/click/type/eval/console/requests） | 日常页面查看 / 交互探查 / 抓 state·cookie·控制台·网络，默认首选 |
| Playwright MCP（`.mcp.json` `playwright`） | MCP 工具调用式单次交互（`browser_*`） | 工具调用形式（workflow/subagent 里）、单次截图/快照 |
| 独立 Playwright 测试仓（持久化 UI 回归） | 独立 repo 存长期跑的 UI 回归用例（四层映射 + storageState） | 写要沉淀成回归用例的、跨重跑的 |

三者不互斥，按场景选；别用测试仓做一次性查看，也别开 CLI 去跑要持久化的回归。项目实际工具集以项目 rules 为准（自动加载）。

## 性能验证（专项）

性能验证按发布/里程碑/热路径变更节奏执行。方法论、场景分层、判定口径与报告模板以 `performance:performance-testing` 为唯一真相源；输入依据是 spec 的性能目标与热点路径节（目标 + 环境 + 数据量/并发 + 场景三要素）。交付侧留下依据与「待专项验证」项。

## Gate 6 — AC 样例变异（条件门）

触发条件（满足任一即做，不是每次改代码都跑）：

- story 有非空业务规则表 / 字段约束表（`R<n>`）或状态机
- 涉及金额/计费/权限/审批流转
- 样例能表达为「输入 + 期望」的机器可核对对
- story spec 有结果锚点

纯 UI 布局/视觉走查、文档/配置/基建、无业务规则的 CRUD 透传不触发。

最低门槛：

- 测试按 `AC_EXAMPLES_FILE` 表驱动；样例与 runner 作为版本化测试资产（`tests/mutation/examples/<specId>.json` + `tests/mutation/runner/test_ac_mutation.py`），不散落魔法值；变异作业独立于默认测试套件，可进 CI（PR 受影响 + 夜间全量，manifest 走 cache）。
- 变异只改样例单元格（布尔/整数/浮点/日期/时长/列表/字符串抖动），一次一格；有结果锚点时另做结果变异（码置坏/文件截断/读回旧值/回执拒绝）；runner 退出码 0 = 通过、1 = 失败、其他 = 基础设施错误。
- `PASS`：全部执行变异 killed 且无 error；`survived` 说明断言弱、测试没消费样例或没读原产物，返工补断言；`error` 修 runner/环境，修不了记 `SKIP(未验: 原因)`，不算 PASS。
- 分报变异覆盖率（有变异的锚点 / 应变异锚点）与变异检出率（被杀死 / 已执行），两个数不合并。
- 差分复用：examples 内容哈希 + 测试实现哈希；默认 hard 级，单 story ≤50 个变异，只跑受影响用例。
- 执行器：`autotest:test-design 的 AC 样例变异门（nexusops-autotest ac-mutation）`；触发、schema 与 runner 契约见 `autotest:test-design` 的 `references/ac-example-mutation.md`。
- 不替代 Gate4，也不替代源码质量度量（CRAP/变异/DRY 归 `code-quality:quality-metrics`）。

## 各栈命令形态速查（init 填实用）

Gate1 / Gate3 按检测到的栈取对应行，再扫项目构建与测试配置提取真实命令填进项目 rules（扫不到的留 `<按项目实际填>`）；monorepo 命令按模块限定（Maven `mvn -pl <模块> -am`、pnpm `pnpm --filter <包>`、Python 子包 `cd <子目录> && uv run ...`），Gate 表可按模块行填，扫 `deploy/` 脚本提取端口 / 网关入口填进 Gate4。

### Gate1 编译 / 类型

| 栈 | 命令形态 | 通过标准 |
| --- | --- | --- |
| Maven | `mvn -pl <改动模块> -am compile` | BUILD SUCCESS |
| 前端（React/Vue/静态） | `pnpm type-check` + `pnpm lint`（Vue 内部必须 vue-tsc，tsc 不解析 .vue） | 类型检查与 eslint 零错 |
| Go | `gofmt -l .`（无输出）+ `go vet ./...` + `go build ./...`（有 `-tags` 时带上） | 零输出 / 零 error |
| Python | `uv run ruff format --check . && uv run ruff check . && uv run mypy src tests` | 零 diff / 零 error |

### Gate3 受影响集

| 栈 | 受影响集命令 |
| --- | --- |
| Maven | `mvn -pl <改动模块> -am -Dtest=<受影响测试类> -Dsurefire.failIfNoSpecifiedTests=false test` |
| pytest | `uv run pytest <受影响测试路径> -q`（返工收敛 `--lf`） |
| Go | `go test -race ./<改动包>/...`（返工加 `-count=1` 关测试缓存） |
| pnpm（vitest） | `vitest related --run <改动文件>` 或指定测试文件 |

### 条件门（按栈启用）

| 门 | 栈 | 命令 | 通过标准 |
| --- | --- | --- | --- |
| 依赖门禁 | Go | `go mod tidy && git diff --exit-code go.mod go.sum` + `govulncheck ./...` | 零漂移 / 零漏洞 |
| 依赖门禁 | Python | `uv lock --check` + `uv run pip-audit` + `uv run deptry .` | 全绿 |
| 分层契约 | Python | `uv run lint-imports` | 契约零违反 |
| 生成物漂移 | Go | `go generate ./...` 后 `git diff --exit-code` | 生成物零漂移 |
| 迁移 | Python | `uv run alembic check` / `alembic upgrade head` | 模型与迁移零漂移 |
| 迁移 | 各栈 | 项目迁移命令（Java/Flyway、Go 迁移入口按项目） | 全绿 |

## Gate 6 — AC 样例变异（条件门）

- 触发条件与样例 / runner 契约见 `autotest:test-design`；`ac-examples.json` 与 `tests/mutation/runner/` 是触发 story 的必产产物。
- 执行：`nexusops-autotest ac-mutation`（runner 读 `AC_EXAMPLES_FILE` / `AC_MUTATION_CASE_ID`）。
- 通过标准：两类变异全 killed 且无 error；survived 逐条补断言返工，**不得合并**。
- CI：配成 required job，路径过滤含 `tests/mutation/**` 与触发 story 的变更。
- 分层：本门管需求级断言；核心逻辑源码变异走 `code-quality` 的 `mutator`（幸存 0），两层互补。

## 默认改动后的最小验证集

- 纯后端：Gate0（pre-commit 自动）→ Gate1 → Gate2（`detect_changes` + 分层自检）→ 触及逻辑则 Gate3（受影响集，不全量）
- 纯前端：Gate0 → Gate1 → Gate2（图谱 + 组织自检）→ 涉及逻辑则 Gate3 → 涉及交互则可视化验证
- 跨端 / 接口变更：补 Gate4（受影响用例/marker/spec）
- 全量构建与全量测试属交付基线/发版/CI，不在每批内环与每次返工跑
- 性能验证按发布/里程碑节奏由性能专项执行，交付说明列出「待专项验证」项与依据
- 命中 AC 样例变异触发条件：补 Gate6（表驱动 + runner，全 killed 且无 error 才算过；survived 不允许合并）
- 改项目 base（若有）：先 `install` base，再验依赖它的服务；普通服务间依赖按模块增量编译覆盖，不重装
