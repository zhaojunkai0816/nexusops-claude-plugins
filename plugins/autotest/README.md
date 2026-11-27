# autotest 插件

自动化测试一体插件：**pytest 接口测试 + Playwright UI 自动化（场景设计 + 工程结构） + 测试设计与变异门 + autotest-loop 补测闭环 + autotest-loop-cli 本地覆盖率 CLI + 质量度量工具族** 六块能力整合。给写接口/UI 自动化测试、按覆盖率补测的开发与测试 agent 用；跨项目通用（规则真相源在本插件 references，不读项目本地 rules），项目特化由 agent 运行时 Grep 项目现状。前端组件/单测方法论归 `web:web-unit-test`，前端性能验证归 `web:web-performance-testing`。

> **工具链强制**：Python 测试项目统一 **uv + ruff + pytest**，测试一律 `uv run pytest`；依赖/配置/迁移以 `python:python-quality-gates` 的 pyproject 模板与 legacy-black-migration 为准。**禁**新项目用 poetry / pip / black / isort / flake8；存量项目必须迁移到 uv + ruff（迁移期可临时用旧命令，但列为阻塞项，不得作为终态）。

## 入口 command（手动触发）

| 入口 | 做什么 |
| --- | --- |
| `/autotest:gaps` | 覆盖率与缺口驱动的补测编排：读项目上下文与真实 Gate 命令 → 按栈采集覆盖率 → autotest-loop store/analyze/suggest → 缺口分层归因（后端单元/接口、前端组件/单元、UI/E2E、视觉）→ 调对应 skill 落码 → 跑 Gate3/Gate4、过防退化门、diff 验收。 |

本入口只做编排；方法论、场景模板、断言纪律与分层判据全在下面各 skill。

## 五块能力

## 1. pytest 接口测试（AO 四层 + lint hook）

**方法论与实操 skill**（`pytest-api-autotest` 是 hidden 接口测试一体 skill——总纲 + 开发全流程 + 架构审查三合一，规则硬约束单一真相源在它的 references）：

| Skill | 用途 |
| --- | --- |
| `pytest-api-autotest` | 接口测试一体（三合一）：方法论总纲 + 开发全流程 + 架构合规审查 + 多环境配置；references 9 份（规则/开发/审查三类），按需读。 |
| `pytest-bdd` | pytest-bdd（Gherkin）业务流程测试：适用边界判定、`tests/bdd/` 唯一大本营（features 单一 Gherkin 池 + steps 层级×业务域共享 + scenario/e2e 双 runner）、tag 自动变 mark、marker 五件套（smoke/scenario/e2e/api/ui，e2e 默认屏蔽）+ `requires` 能力门控、scenario_context 跨步骤状态；references 4 份源码蒸馏 |
| `pytest-unit-test` | 基础设施单测（utils 纯逻辑）+ pytest-cov 覆盖率 |

**多环境**：

- 三层载体：环境无关 `config/settings.yaml`、环境差异 `config/environments.yaml`、敏感值 `.env.<env>`。
- 八段模型（http/web/db/data/auth/external/capabilities/limits）经 `TEST_ENV` / `--env` 选出并由 `utils/env_config.py` 深合并 + pydantic 校验。
- 环境差异不写 `if env ==`，用 `@pytest.mark.requires("write_ops")` 等能力门控自动 skip。
- 受保护环境（如 prod）只读配置 + 显式授权；Allure 报告带 `environment.properties`。
- 完整规则见 `pytest-api-autotest` 的 environment-config reference。

**PostToolUse lint hook + Stop 收尾复查**（Edit/Write 落盘 `.py` 后即时查 13 条接口测试专项规则）：

- Node 适配器调 **`nexusops-rules` CLI**（栈 `pytest`，规则实现在独立 CLI 仓）；Claude 侧红线 exit 2 + stderr，ZCode 侧降级 additionalContext。
- 轮次收尾复查未提交改动：B → `decision: block` 一次；W 只由 PostToolUse 报，Stop 不重复。
- 安装见根 [PREREQUISITES.md](../../PREREQUISITES.md)；CLI 缺失按 `PYTEST_LINT_FAILURE_MODE`（open 静默 / strict 拦截）。
- **格式化/通用 lint 归 L2（uv + ruff + pytest）；Uncle Bob 三件套等度量归 `autotest:quality-metrics`（L3）**。
- 规则总表 `nexusops-rules list --stack pytest`。
- **SessionStart 健康探测 + 测试伴随提醒**：会话启动探测 nexusops-rules CLI / Node 是否就绪（缺失一次性提示，门禁不假绿）；pytest 栈下 PostToolUse 改实现代码而本会话未动测试时提醒补测（会话内一次、不阻断；playwright 栈不启用）。
- **测试结果摘要**：`PostToolUse(Bash)` 解析 pytest / npm·pnpm·yarn test / vitest 输出，注入一行通过/失败摘要；命令不匹配或解析不到计数时静默跳过。

| 规则 ID | 规则 | 档 |
| --- | --- | --- |
| pytest-allure-annotations | Allure 注解完备性（AST）+ 文件内 id 重复（API 测试要求 title/severity/id；单测要求 title） | ERROR |
| pytest-allure-label-mixing | API 测试与单测标签混用 | ERROR |
| pytest-allure-hardcoded-label | Epic/Feature/Tag 硬编码字符串 | ERROR |
| pytest-ao-layer | AO 层红线（model_dump / check_* 软断言 / TestContext / 依赖 Service） | ERROR |
| pytest-service-soft-assert | Service 层禁 `check_*` 软断言（须 require_* 硬断言） | ERROR |
| pytest-service-raw-request | Service 层禁手搓 Request（须走 Factory build_*） | ERROR |
| pytest-service-api-client | Service 层禁直接用 api_client（必须经 AO） | ERROR |
| pytest-handwritten-attach | 手写 allure.attach（走项目 attach 工具） | ERROR |
| pytest-http-code-success | 接口/服务层 `status_code == 200` 判成功（业务码非 HTTP 码；单测假 Response 按路径排除） | ERROR |
| pytest-hyphen-test-dir | 测试目录含连字符（须 snake_case，改到即迁） | ERROR |
| pytest-bare-pydantic-model | Model 层裸 pydantic BaseModel（须继承项目统一基类） | ERROR |
| pytest-faker-direct-import | Factory 层直接 import faker（须走项目 Fake 封装） | ERROR |
| pytest-raw-assert | `tests/` / `services/` 裸 `assert`（须 `ResponseChecker` / `require_*` / `check_*`；纯逻辑自检须注释） | ERROR |

规则 ID 全局唯一（`pytest-<规则名>`），输出与代码注释都用它；实现在 CLI 仓 `src/rules/pytest/rules.ts`，台账见 CLI 仓 `docs/rules/pytest/`（4 份分类台账）。规则以全拼 ID 引用。

档位判据：本插件全部规则为 **ERROR 拦截**（exit 2 反馈给 Claude 即时修复，非阻塞）；WARN 提醒档只保留给「检测本身无法确定性判定」的启发式规则，不用于给存量/项目现状开豁免。手动全量扫描：`nexusops-rules lint --stack pytest <file.py|dir>`（退出码 0=干净、1=有 ERROR 拦截）。

消费侧圈范围：pytest 栈定位是接口测试专项，建议项目根配 `project.yaml` 的 `nexusops.rules.lint.scan_paths.pytest` 圈定测试工程目录（CLI ≥ 1.1.0；全仓扫时杂散 .py 会进检查面，规则自带 tests/services 目录段 scope 兜底）；手动全量加 `--respect-gitignore`（CLI ≥ 1.2.0，按 .gitignore 过滤构建产物噪声），圈范围配置失效跑 `doctor lint` 体检（missing 即退出 1）。

## 2. Playwright UI 自动化一体

`playwright-ui-autotest` + `with_server.py`：`playwright-ui-autotest`（Claude 写/设计 UI 测试场景自动加载；原 ui-test-method）已扩为**场景设计 → 用例落码 → 工程化**一体：

- **场景设计**（`references/ui-case-design.md`）：AC 分层追溯 + **视觉层 AC 逐条映射到可观察断言**（可见/禁用/文案/aria/布局/浮层/响应式，无法自动化的显式标 manual）+ 交互面清单 + 正/负/边界/状态/权限/空加载错误/并发场景矩阵 + 覆盖率缺口归因补测。
- **字段契约三方一致性**（`references/field-contract-consistency.md`）：前端表单规则 × 后端校验注解 × DB 约束逐字段对账，判定前端严 / 后端严 / DB 严 / 缺失，UI 负向与 API 直调负向成对；覆盖多字节长度、精度、时区、唯一索引等边界口径。
- **工程结构**（`references/ui-structure-rules.md`）：目录镜像需求层级、Page/Flow/Factory/API 四层、fixtures 与数据隔离、network mock 边界、并行分片、trace/screenshot/video 报告留存。
- **多环境**（`references/ui-environment-config.md`）：baseURL 注入、账号池与 storageState 按环境隔离、能力门控、受保护环境禁写。
- **落码方法论**：稳健选器（role > label > test-id > css）/ web-first 断言（禁 fixed sleep）/ 自动等待 / 用例隔离 / flaky 排查 / 失败分类 / 选器失效自愈 / 登录页 fresh context / strict mode 多元素匹配；本地应用验证（`scripts/with_server.py` 前后端多服务器编排 + 侦察-行动 + networkidle 陷阱）。

`scripts/with_server.py`：起服务 → 等端口就绪 → 跑命令 → 统一清理的编排脚本，写 E2E 时把被测服务包起来；skill 内有路径解析说明（先 `--help` 当黑盒用）。

**PostToolUse lint hook + Stop 收尾复查（UI 定位纪律）**（与 pytest 栈同款装配：Edit/Write 落盘后即时查 6 条定位纪律规则）：

- Node 适配器 `autotest-cli-hook.mjs`（栈经参数区分）调 **`nexusops-rules` CLI**（栈 `playwright`，实现在独立 CLI 仓）；Claude 侧红线 exit 2 + stderr，ZCode 侧降级 additionalContext。
- Stop 复查只拦 ERROR。
- 生效需 CLI ≥ **2.7.0**；CLI 缺失/旧版按 `PLAYWRIGHT_LINT_FAILURE_MODE`（open 默认静默 / strict 拦截）。
- 规范真相源在 `playwright-ui-autotest` §一（选器优先级 role > label > test-id > css + 禁用清单）。
- 规则总表 `nexusops-rules list --stack playwright`。

| 规则 ID | 规则 | 档 |
| --- | --- | --- |
| playwright-locator-dom-position | 选择器内 `:nth-child` / `:nth-of-type`；`.nth()` 位置取元素（定位器链 / 定位器变量单实参） | ERROR |
| playwright-locator-xpath | xpath 定位（`//` / `(//` / `xpath=` 前缀） | ERROR |
| playwright-locator-legacy-handle | ElementHandle 旧 API（`page.$` / `$$` / `$eval` / `$$eval` / `$x`，绕过自动等待） | ERROR |
| playwright-testid-bare-selector | `locator('[data-testid=…]')` 裸属性选择器（改 `getByTestId`） | ERROR |
| playwright-locator-dynamic-selector | 选择器串内模板插值 `${}` / 字符串 `+` 相加（动态 class/id 信号） | ERROR |
| playwright-locator-css-fallback | CSS 类选择器兜底（优先 role/testid；可用性机器不可判定故 WARN 提醒不拦） | WARN |

- 模式全部锚定 Playwright API 面（`locator(` / `getBy*(` 实参、`page.$` 系成员、`.nth(` 接收链），不限文件名作用域。
- 消费侧圈范围：建议项目根配 `project.yaml` 的 `nexusops.rules.lint.scan_paths.playwright` 圈定 e2e 目录收窄检查面。
- 手动全量：`bash hooks/scripts/playwright-lint.sh <file|dir>` 或 `nexusops-rules lint --stack playwright <路径>`（台账见 CLI 仓 `docs/rules/playwright/locator-discipline.md`）。

## 3. autotest-loop 补测闭环

覆盖率驱动的自动化补测循环：看缺口 → 按优先级写/改自动化测试 → 再跑再量。

```text
跑测拿 .exec → cli-from-config.sh store → archive analyze --top 9999 → archive suggest --top 5
→ 翻源码按 ROI 排队补测（看 linesMissed）→ 再跑 → store → diff 验收（类级 DELTA）→ process.md 记一轮
```

- **`.autotest-loop/` 工作区**（被测仓根，对齐 `.code-review-graph` 模式）：`config.yaml`（钉死 exec/classfiles/label/db，建议提交）+ `process.md`（轮次台账）+ `rounds/*.json`（analyze/suggest 归档，gitignore）+ `coverage.db`（默认库，gitignore）。首次进仓 `scripts/init-autotest-loop.sh` 脚手架初始化，不要只建空目录。
- **ROI 简规**：未覆盖行多 / 公共路径 / 改一处踩一片优先；防御分支、生成代码、死代码延后；成效看类/方法 missed↓（diff），不盯全局行%。
- **UI 运行时轮（`live-<id>`）**：部署页人工操作/E2E 实时快照，采集件为独立仓 nexusops-fe-coverage-agent（CDP 拉取 / 页内 beacon 静默上报 → collector 聚合）；快照语义 = 操作路径覆盖（无断言强度），不设质量阈值。
- **硬约束**：`.exec` 与 `classfiles` 必须同一次构建；suggest 不写代码；默认排除 mismatch（失配靠同源重测）。

**mod：覆盖率驾驶舱侧栏面板（`/jacoco-loop` 只读）**——闭环数字的侧栏速览，纯只读报表零写路径（子进程只 python 解析链探测出的解释器解析 config 与 CLI 只读取数），失败全静默；**全功能网页版驾驶舱由 CLI 自带**：`nexusops-autotest-loop-cli report serve`（只读 127.0.0.1:7319，项目=租户域 IA + 首页跨项目总览 + 单轮明细包路径过滤 + 趋势，2.1.0 起）：

- **四区两态**：总览（多 label 分组行覆盖率/较上轮）· 趋势（归档聚合 + 当前库值）· 缺口明细（未覆盖行降序 + 下钻）· 对比（最近两轮自动配对）；未初始化仓只给初始化指引。
- **刷新三时机**（全自动）：打开时 · 观察到 store 类命令去抖 3s · 打开期间周期刷新（默认 180s，面板关着零子进程）。
- **userConfig（/config 面板配）**：`JACOCO_LOOP_PANEL_ENABLED`（默认开）、`JACOCO_LOOP_PANEL_INTERVAL_SECONDS`（默认 180，30–3600）。
- 版本基线：CLI v2.1.287+ / Desktop v2.1.286+ / VS Code v2.1.299+（旧版本忽略 `modules` 静默降级，三 skill 照常）；测试 `claude plugin test plugins/autotest`。

## 4. autotest-loop-cli

本地覆盖率 CLI / 可选 MCP：**双源自动识别**——JaCoCo `.exec`（Java）+ istanbul JSON（前端 vitest / E2E / live 快照，配 `--source-root`）→ report / store / analyze / suggest / diff / trend，落 SQLite `coverage.db`（默认 `.autotest-loop/coverage.db`）。

- **驾驶舱看板**：`report serve`，只读 127.0.0.1:7319，项目=租户域 IA。
- **插件启用即挂 PATH**：`bin/` 挂上 Bash PATH，裸命令直接用（需 JRE 8+）。
- **2.4.0**：**项目归属先定**（`--project`，缺省 git 仓名推导，首轮 store 即注册——勿落 unassigned，跨项目 diff 拒绝）、Java store 默认排除实体类、跨源同标识写入拒绝、history 带 PROJECT/SOURCE 列。

```bash
nexusops-autotest-loop-cli --version
nexusops-autotest-loop-cli analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
nexusops-autotest-loop-cli store coverage/coverage-final.json --source-root <仓根> --label live-01 --project gab   # 前端 istanbul JSON 自动识别；首轮 store 即注册项目
nexusops-autotest-loop-cli report serve   # 覆盖率驾驶舱看板
```

命令全集（report/store/history/show/analyze/suggest/diff/trend）与可选 MCP 见 `autotest:autotest-loop-cli` SKILL.md（单文件自包含，含「命令全参数」节）。`suggest` 只做结构化推断不生成代码——永远打开源码看 missed 行再动手。

## 5. quality-metrics 质量度量工具族（外置 CLI，三库必需）

Uncle Bob 开源三件套（BSD-0-Clause，六语言 Java / TS·JS / Go / Rust / Python / Clojure）使用方法论，既是质量硬门的执行依据，也给补测排队与审查供度量信号：

- **crapper**：CRAP 风险分 = CC² × (1−覆盖率)³ + CC——「复杂 ∧ 欠测」函数排序，补测优先级的权重信号（autotest-loop ROI 排队叠加）
- **mutator**：变异测试——幸存变异体定位「测试过了但断言不住」，tdd 变异检查的工具化落地
- **变异分两类**：源码变异归 mutator（`.metrics/`，变异体是生成物、不持久化）；测试资产变异归 AC 样例变异门（`tests/mutation/{examples,runner}`，样例与 runner 入库）。落点与持久化边界见 `autotest:quality-metrics` 第六节。
- **dryer**：结构重复检测（Jaccard 指纹，剥命名/字面量）——零测试成本的重复代码候选

- **安装与真相源**：机器级安装（`nexusops-rules metrics install` → 默认 `~/.nexusops/tools`；**mutator 必须与 crapper 同级**）、调用速查、分数解读与行动映射的真相源在 `autotest:quality-metrics` 第一节。
- **初始化/对账检查步**：`project:project-scaffold` 的流程含三库齐备检查 + 项目 `.gitignore` 加 `.metrics/`。
- **安装日志**：在 `~/.nexusops/logs/metrics-install.log`（`nexusops-rules logs clean` 清理）。
- **第四库 uml-viewer**：动态 UML 可视化，需 Clojure CLI + Java 21+，暂不进交付链，致谢见根 README「外置质量工具族」。
- **纪律**：**三库是硬门必需依赖，缺任一即停并引导安装，不降级人工判读、不伪造通过**；硬门阈值 CRAP < 10 / 重复 < 0.8 / 变异幸存 0，由 `nexusops-rules metrics gate` 执行。

## 6. test-design 测试设计与变异门

编码前产测试设计、验收时做变异验证的方法论唯一真相源（skill：`test-design`）：

- **test-design.md 六节**：AC 层矩阵、结果锚点证据映射、交互面清单、字段三方对账、状态转移矩阵、文案断言；每行状态 + 断言意图 + AC ID。
- **结果锚点**：核心链路的产物与消费方、证据类型、可破坏点由设计侧给出；本 skill 映射到证据断言与原产物读取方式。
- **AC 样例变异门两类变异**：样例值变异（改输入/期望）+ 结果变异（码置坏 / 文件截断 / 写后读回旧值 / 回执拒绝），样例落 `tests/mutation/examples/`，runner 落 `tests/mutation/runner/`。
- **两个指标**：变异覆盖率（有变异的锚点 / 应变异锚点）与变异检出率（被杀死 / 已执行），分开报、不合并。
- 源码变异（mutator）仍归 `quality-metrics`；本 skill 只管测试资产变异。

## 安装与启用

```text
/plugin install autotest@nexusops-plugins --scope project
```

- **项目级启用**：本插件带 PostToolUse lint hook 与覆盖率驾驶舱 mod，用户级全局开会在所有项目触发；项目 `.claude/settings.json` 的 `true` 只声明启用，每台机器仍需 `--scope project` 安装一次。
- 更新：`/plugin marketplace update` 后重启会话。
- CLI 经插件 `bin/` 挂 PATH，与 skill 版本绑定（避免全局 npm 包漂移）；内置 `lib/nexusops-autotest-loop-cli.jar` 为 2.0.0 vendored fat jar，更新方法见 [lib/README.md](lib/README.md)。
- CLI 命令统一 `nexusops-autotest-loop-cli`（插件内置 bin 优先，PATH 次之）；旧名 `nexusops-jacoco` 与 `JACOCO_BIN` 环境变量不再支持。

## 目录结构

```text
plugins/autotest/
├── bin/nexusops-autotest-loop-cli   # CLI 入口（bash 包装，全部 skill 共用）
├── lib/nexusops-autotest-loop-cli.jar  # vendored fat jar 2.0.0（更新见 lib/README.md）
├── lib/README.md
├── hooks/
│   ├── hooks.json                   # mod（modules）+ PostToolUse lint hook 合并注册
│   ├── register.ts                  # mod：覆盖率驾驶舱 /jacoco-loop
│   └── scripts/                     # python 适配器：autotest-cli-hook.mjs（协议互译，规则在 nexusops-rules CLI）+ 薄 sh 入口
├── tests/register.test.ts           # mod 测试（claude plugin test）
├── tsconfig.json                    # mod 类型检查基座
├── scripts/with_server.py           # 本地多服务器编排（playwright-ui-autotest 配套）
└── skills/
    ├── pytest-api-autotest/         # 接口测试一体：总纲+开发+审查+多环境（references 9 份：structure/assertion/allure/pitfalls/environment/field-contract-consistency + workflow/case-design/review；assets/env_config.py 加载器 + assert_utils.py 断言层模板）
    ├── pytest-bdd/                  # Gherkin 业务流程测试（references 4 份）
    ├── pytest-unit-test/            # utils 单测 + pytest-cov
    ├── playwright-ui-autotest/      # UI 测试一体（references 5 份：ui-case-design 场景设计+视觉 AC 映射 / ui-structure-rules 工程结构 / ui-environment-config 多环境 / local-app-verification 本地联调；field-contract-consistency 在 pytest-api-autotest 下）
    ├── autotest-loop/               # 补测闭环（scripts + references + assets 脚手架）
    ├── autotest-loop-cli/           # CLI 用法（SKILL.md 单文件自包含）
    ├── test-design/                 # 测试设计与变异门方法论（六节结构 + 结果锚点 + AC 样例变异门两类变异；references/ac-example-mutation.md）
    └── quality-metrics/             # 质量度量工具族方法论（crapper/mutator/dryer 外置 CLI，三库必需）
```

## 与 jacoco 插件分工

| 能力 | 归属 |
| --- | --- |
| 覆盖率**采集**（maven/javaagent/jar/Docker 四档出 `.exec`、Maven HTML、ratchet 门禁） | `jacoco:jacoco`（采集专项插件） |
| 覆盖率**分析/补测**（闭环 / CLI / 驾驶舱面板） | 本插件（`autotest:autotest-loop` / `autotest:autotest-loop-cli` / `/jacoco-loop`） |
| 接口测试 / UI 测试 / BDD / 后端基础设施单测 | 本插件 |
| 前端组件/单元测试方法论（Vitest + Testing Library） | `web:web-unit-test`（Vue 细节 `vue:vue-test`） |

相关插件：

- 跑起来交互实测出报告归 `webapp-testing:webapp-testing`
- 浏览器 CLI 直接操作归 `playwright-cli:playwright-cli`
- TDD 流程纪律归 `tdd:tdd-method`
- 前端性能量化验证归 `web:web-performance-testing`
- 自动化工程骨架（强制 uv + ruff + pytest.ini + AO 目录）标准归 `project:project-scaffold`

## 整合来源

本插件由三个插件整合而来（2026-10）：

| 原插件 / skill | 版本 | 现命名空间 |
| --- | --- | --- |
| pytest 插件全部（5 skills + lint hook） | 1.2.0 | `autotest:pytest-api-autotest`（api-test-method + pytest-api-dev + ao-architecture-reviewer 三合一）/ `autotest:pytest-bdd` / `autotest:pytest-unit-test` |
| playwright 插件全部（ui-test-method + with_server.py） | 1.0.1 | `autotest:playwright-ui-autotest` |
| jacoco 插件的 jacoco-autotest-loop（连 bin/lib/mod 组件） | — | `autotest:autotest-loop`（驾驶舱 `/jacoco-loop` 随迁） |
| jacoco 插件的 jacoco-cli | — | `autotest:autotest-loop-cli` |
| 命令名 nexusops-jacoco | — | `nexusops-autotest-loop-cli` |

jacoco 插件瘦身为纯采集专项继续存在（`/plugin install jacoco@nexusops-plugins`）。
