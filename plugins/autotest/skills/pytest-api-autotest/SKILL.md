---
name: pytest-api-autotest
description: pytest 接口测试一体 skill（方法论总纲 + 开发全流程 + 架构审查三合一，原 api-test-method / pytest-api-dev / pytest-ao-architecture-reviewer）：AO 四层落地、两层断言纪律、Allure 分层标签、DB 只读断言、用例设计（AC 映射 + 正/负/批量/边界双入口）、搭四层基建、八步推导法、AC 覆盖核对、Gate4 质量门、架构合规审查、多环境配置与切换（settings/environments/.env 三层、八段配置模型、账号池、能力门控、受保护环境护栏）；工具链强制 uv + ruff（`uv run pytest`）。当用户要「pytest 接口自动化、接口测试方法论、AO 四层、两层断言、DB 只读断言、用例设计、AC 映射用例、从需求/story 写接口测试、字段校验对账、前后端与数据库约束一致性（前端规则×后端注解×DB 约束三方对账）、AC 覆盖、Gate4、搭分层骨架、写 AO/Service/Factory/Model、新建测试模块、加接口、给接口写测试、覆盖所有校验场景、逆向后端校验链、测一个新 Controller、端到端接入新接口、加 allure 装饰器、参数化标题、拆 step、attach 报文、生成查看报告、审查测试代码架构、检查 service/ao/factory 写得对不对、看分层边界、多环境跑测试、切测试环境、TEST_ENV、受保护环境、测试配置」时使用。 不要用于：单元测试（查 autotest:pytest-unit-test）、BDD 场景测试（查 autotest:pytest-bdd）、Java 侧单测（查 java:junit）、UI 测试（查 autotest:playwright-ui-autotest）、覆盖率补测闭环（查 autotest:autotest-loop）。分层边界判定（行为该进接口层还是留在单测/入口层）查 autotest:autotest-loop 的 references/testing-layer-boundaries。
user-invocable: false
paths:
  - "**/*.py"
---

# pytest-api-autotest —— pytest 接口测试一体（方法论 + 开发 + 审查）

本 skill 是 autotest 插件的接口测试**一体化 skill**：按使用形态路由——决策骨架在下方六节，细节全部在 references（单一真相源）。自包含、不读项目本地文件、不凭记忆。

## 按形态路由

| 你要做什么 | 走哪 | 读什么 |
| --- | --- | --- |
| **写/改接口测试**（搭四层基建 → AC 映射+八步法设计用例 → Allure 装饰出报告） | 开发形态 | [dev-workflow.md](references/dev-workflow.md)（双入口全流程+模板）+ [case-design.md](references/case-design.md)（按接口类型选读对应节） |
| **审查测试代码架构合规**（四层边界/纯度/装配/Allure） | 审查形态 | [architecture-review.md](references/architecture-review.md)（signal → 验证 → 失败症状，P0/P1/P2 可勾选清单 + 一页纸总清单） |
| **查规则红线**（层边界/断言/建模/Allure/DB/目录组织/陷阱） | 规则库 | 下方 References 规则库 5 篇 |
| **配置多环境 / 切环境 / 账号池 / 能力门控 / 受保护环境** | 规则库 | [environment-config.md](references/environment-config.md) |

## 决策骨架（六节速览——细节以上表 references 为准）

### 一、AO 四层落地

一次请求生命周期：`Test → Service → AO → APIClient → ApiResult`，跨步骤状态走 `TestContext`。

| 层 | 职责 | 禁止 |
| --- | --- | --- |
| **AO** | 纯 HTTP 通信，一个 Controller 一个 AO | 业务逻辑、碰 TestContext、依赖 Service |
| **Service** | 业务编排：context 取参 → Factory 构造 → AO 发请求 → 硬断言 → 写回 context | 持有 Fake、手搓 Request、绕过 AO 直连 api_client |
| **Factory** | 纯数据构建，注入项目 Fake，纯函数无副作用 | 网络、副作用、接 context 参数 |
| **Model** | 类型契约，继承基类，Request/Response 分离 | 照搬后端实体表 |

依赖单向：Service → AO → APIClient。

### 二、两层断言纪律

| 类别 | 函数族 | 行为 | 用在哪 |
| --- | --- | --- | --- |
| **硬断言** | `require_*` | 失败立即抛，Fail-Fast | Service 层前置、测试前置 |
| **软断言** | `check_*` | 失败收集到用例结束汇总 | Testcase 多检查点 |

Service 层只用硬断言；负向用例直调 AO（绕过 Service 的成功硬断言）；入口统一走项目断言层（`ResponseChecker` / `require_*` / `check_*`），禁散落 `assert_*`。

**断言自封装（强制，先建后用）**：项目开始写接口用例前，先落断言层 `utils/assert_utils.py`（模板 [assets/assert_utils.py](assets/assert_utils.py)：`ResponseChecker` 硬 `require_*` + 软 `check_*`；已有断言基建包的项目建适配层 re-export，不重复实现第二套）；Service 暴露领域语义 `require_<domain>`；`tests/` 只编排场景 + 调语义断言，**禁裸 `assert`**（含 `with check: assert`——多检查点用项目 `check_*` 助手，`with check:` 只出现在断言层内部）；纯逻辑自检（如数据目录长度）保留时须在该行或紧邻上一行注释「纯逻辑自检」。验收：`grep -rn '^[[:space:]]*assert ' tests/ services/` 应为 0（`unit_tests/` 与 `conftest.py` 除外；Hook P13 红线会拦截反馈）。

### 三、Allure 分层标签（团队强制）

- API 测试：`Epic` + `Feature` + `Story`（取自 requirements 同名）；单测：`suite` + `sub_suite`，**禁混用**。
- Title 必填语义化、Severity 必标、id 必填唯一稳定；请求级 step 由 APIClient 收口（多请求用例必拆业务 step）；attach 走项目工具不手写。lint P01（B 档）按层校验：API 测试 title/severity/id 全查，单测只查 title。

### 四、DB 只读断言（若项目接了 DB）

- 只在 API 不可信/不可见时用（软删除、审计字段、状态、关联表、计数）。
- 只读红线：不写、不替代 API 做数据准备。

### 五、用例设计（双入口，AC 是验收真相源）

- 按业务场景（非接口动作）组织；正向 / 负向 / 批量 / 边界 四类。
- **需求侧**（正向交付）：story AC 逐条映射正向用例，AC 覆盖不到的实现细节再走八步推导法补；用例名 / Allure 标题写全 AC ID（`<STORY-ID>-AC<n>`），供 `nexusops-rules autotest ac` 核对层级覆盖。
- **实现侧**（存量补测）：从后端校验链路（校验注解 + 业务异常 + 错误码）反推用例集。
- **字段校验对账（硬性，两入口共同底线）**：凡 Request DTO 带 jakarta 校验注解的接口，必产「注解 → 用例」对账矩阵（covered / n-a / skip 三态，模板见 [case-design.md](references/case-design.md)「四」）——真相源是后端 DTO 注解，AC 没提也照样扫，禁静默遗漏。
- 复用既有 AO/Service/Model，不重复造。

### 六、Gate4 质量门

- 后端在跑才能跑接口测试（按项目部署规则确认）；pytest 命令形态（全量/按域 marker/冒烟/回归/e2e）以项目 `.claude/rules/verification-gates.md` 的真实 marker 为准。
- **测试作用域默认受影响集**：按变更接口/受影响用例/marker 选择（如 `uv run pytest tests/epic_x/feature_y -m "<相关 marker>"`、返工 `--lf`），全量回归只在交付基线/公共契约/影响面不可判时跑并写触发条件；不在每批/每次返工跑全量。
- **测试工具链（强制 uv + ruff）**：团队统一 **uv + ruff + pytest**，测试命令一律 `uv run pytest ...`。**禁**新项目用 poetry / pip / black / isort / flake8；存量项目必须迁移到 uv + ruff（`uv init` → `uv add --dev ...` → `uv lock`，配置见 `python:python-quality-gates` 的 `references/pyproject-template.md`）；迁移完成前可临时 `poetry run pytest` / `pytest`，但列为阻塞项，不得作为终态。
- 跑 pytest 收结果，分类失败：断言失败 / 通信异常 / 后端没起。
- AC 逐条核对：covered / gaps / redundant；全覆盖不强行造、有缺口不瞒。
- 校验注解对账复核：带 jakarta 注解的接口都有对账矩阵，每条 covered / n-a / skip 有着落，矩阵与实际用例对得上，无静默遗漏。

## References

**规则库（硬约束唯一真相源）**：

- [structure-rules.md](references/structure-rules.md) —— 架构与目录规则三合一：AO 四层边界与跨层红线 / Model 建模规范（不照搬实体、Request-Response 分离、分组校验）/ tests/ 目录组织（epic-feature 镜像 requirements）。
- [assertion-rules.md](references/assertion-rules.md) —— 断言纪律二合一：响应两层断言（require_*/check_*、负向直调 AO、软断言不重跑）+ DB 只读断言（何时用、只读红线、ID 类型契约）。
- [assets/assert_utils.py](assets/assert_utils.py) —— 断言层模板：`ResponseChecker` 硬 `require_*` + 软 `check_*`、点分字段/列表断言；复制到项目断言层后按项目信封适配（成功码 / 字段名 / HTTP 客户端），用例与 Service 只消费。
- [allure-rules.md](references/allure-rules.md) —— Allure 报告规范：分层禁混用、Title/Severity/id 必填、请求级 step 收口 + 业务 step 拆分、attach 走工具。
- [pytest-pitfalls.md](references/pytest-pitfalls.md) —— 跨项目通用 pytest 陷阱骨架（ainmm:initialize 以此为骨架填项目专属陷阱；文件名是跨插件契约，不改）。
- [environment-config.md](references/environment-config.md) —— 多环境配置与切换：`settings.yaml` / `environments.yaml` / `.env.<env>` 三层载体、八段配置模型（http/web/db/data/auth/external/capabilities/limits）、`TEST_ENV` 单点解析与深合并、pydantic 校验、账号池与数据域隔离、`requires` 能力门控、受保护环境护栏、CI 按环境跑法。

**开发形态**：

- [dev-workflow.md](references/dev-workflow.md) —— 接口测试开发全流程：搭四层基建 → 八步推导法 → Allure 装饰出报告。
- [case-design.md](references/case-design.md) —— 用例设计指引一文件四节（按接口类型选读）：写操作 / 状态切换 / 查询 / 字段校验。
- [field-contract-consistency.md](references/field-contract-consistency.md) —— 字段契约三方一致性：前端校验规则 × 后端注解 × DB 约束的对账矩阵、判定处置（前端严 / 后端严 / DB 严 / 缺失）、边界口径（空白/多字节长度/精度/时区/唯一/大小写）与用例生成规则。

**审查形态**：

- [architecture-review.md](references/architecture-review.md) —— AO 四层架构合规审查清单（Model/AO/Factory/Service/Fixture/Allure 六表 + 发现问题后修法指向）。

## 边界与周边（全插件路由中心）

| 任务 | 去哪 |
| --- | --- |
| 写/改接口测试、开发全流程、架构审查、查规则 | 本 skill（按形态路由，见顶部表） |
| BDD 业务流程测试（Gherkin） | `autotest:pytest-bdd` |
| 基础设施单测（utils 纯逻辑 + pytest-cov） | `autotest:pytest-unit-test` |
| Playwright UI 自动化 | `autotest:playwright-ui-autotest` |
| 覆盖率补测闭环 / 分层边界判定 | `autotest:autotest-loop`（testing-layer-boundaries） |
| 覆盖率 CLI 命令细节 / MCP | `autotest:autotest-loop-cli` |
| 覆盖率采集（Maven/agent/jar/Docker 出 `.exec`） | `jacoco:jacoco` |
| 跑起来交互实测出报告 | `webapp-testing:webapp-testing` |
| 浏览器 CLI 直接操作 | `playwright-cli:playwright-cli` |
| TDD 流程纪律 | `tdd:tdd-method` |
| Java 侧单测 | `java:junit` |

周边：PostToolUse lint hook（P01-P13 机械规则，Edit/Write 落盘 `.py` 自动查）。
