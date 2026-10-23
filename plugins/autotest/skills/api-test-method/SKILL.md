---
name: api-test-method
description: pytest 接口自动化方法论：AO 四层落地、两层断言纪律、Allure 分层标签、DB 只读断言、用例设计（正向/负向/批量/边界）、AC 覆盖核对、Gate4 质量门。当接口测试需要方法论指引时使用——涉及「pytest 接口自动化、AO 四层、两层断言、Allure 分层、DB 只读断言、用例设计、AC 覆盖、Gate4」时使用。 不要用于：单元测试（查 autotest:pytest-unit-test）、BDD 场景测试（查 autotest:pytest-bdd）、Java 侧单测（查 java:junit）、UI 测试（查 autotest:ui-test-method）。分层边界判定（行为该进接口层还是留在单测/入口层）查 autotest:autotest-loop 的 references/testing-layer-boundaries。
user-invocable: false
paths:
  - "**/*.py"
---

# api-test-method —— pytest 接口自动化方法论

本 skill 是 autotest 插件的**方法论总纲与路由中心**：给决策骨架（下六节），规则细节在同插件的 references（单一真相源），实操流程与模板在 `pytest-api-dev`。自包含、不读项目本地文件、不凭记忆。

## 一、AO 四层落地

一次请求生命周期：`Test → Service → AO → APIClient → ApiResult`，跨步骤状态走 `TestContext`。

| 层 | 职责 | 禁止 |
| --- | --- | --- |
| **AO** | 纯 HTTP 通信，一个 Controller 一个 AO | 业务逻辑、碰 TestContext、依赖 Service |
| **Service** | 业务编排：context 取参 → Factory 构造 → AO 发请求 → 硬断言 → 写回 context | 持有 Fake、手搓 Request、绕过 AO 直连 api_client |
| **Factory** | 纯数据构建，注入项目 Fake，纯函数无副作用 | 网络、副作用、接 context 参数 |
| **Model** | 类型契约，继承基类，Request/Response 分离 | 照搬后端实体表 |

依赖单向：Service → AO → APIClient。

## 二、两层断言纪律

| 类别 | 函数族 | 行为 | 用在哪 |
| --- | --- | --- | --- |
| **硬断言** | `require_*` | 失败立即抛，Fail-Fast | Service 层前置、测试前置 |
| **软断言** | `check_*` | 失败收集到用例结束汇总 | Testcase 多检查点 |

Service 层只用硬断言；负向用例直调 AO（绕过 Service 的成功硬断言）；入口统一走项目 `ResponseChecker`，禁散落 `assert_*`。

## 三、Allure 分层标签（若项目用 allure）

- API 测试：`Epic` + `Feature` + `Story`（取自 requirements 同名）；单测：`suite` + `sub_suite`，**禁混用**。
- Title 必填语义化、Severity 必标、id 必填唯一稳定；请求级 step 由 APIClient 收口（多请求用例必拆业务 step）；attach 走项目工具不手写。

## 四、DB 只读断言（若项目接了 DB）

- 只在 API 不可信/不可见时用（软删除、审计字段、状态、关联表、计数）。
- 只读红线：不写、不替代 API 做数据准备。

## 五、用例设计

- 按业务场景（非接口动作）组织；正向 / 负向 / 批量 / 边界 四类。
- 从后端校验链路（校验注解 + 业务异常 + 错误码）反推用例集。
- 复用既有 AO/Service/Model，不重复造。

## 六、Gate4 质量门

- 后端在跑才能跑接口测试（按项目部署规则确认）；pytest 命令形态（全量/按域 marker/冒烟/回归/e2e）按项目实际。
- 跑 pytest 收结果，分类失败：断言失败 / 通信异常 / 后端没起。
- AC 逐条核对：covered / gaps / redundant；全覆盖不强行造、有缺口不瞒。

## 全插件路由表（唯一的分工表，其他 skill 指向这里）

**规则库（本 skill 的 references/，硬约束唯一真相源）**：

- [pytest-ao-layer.md](references/pytest-ao-layer.md) —— AO 四层边界、依赖方向、跨层红线表。
- [pytest-assertion.md](references/pytest-assertion.md) —— 两层断言纪律、负向直调 AO（规则四）、软断言写法。
- [pytest-allure.md](references/pytest-allure.md) —— 分层禁混用、Title/Severity/id 必填、请求级 step 收口 + 业务 step 拆分、留痕走工具。
- [pytest-model.md](references/pytest-model.md) —— 不照搬实体、Request/Response 分离、Field 约定、分组校验。
- [pytest-db-assertion.md](references/pytest-db-assertion.md) —— DB 只读红线、两层断言、雪花 id 转 int、表名速查。
- [pytest-test-structure.md](references/pytest-test-structure.md) —— tests/ 按 epic/feature 组织、snake_case、conftest 分层。
- [pytest-pitfalls.md](references/pytest-pitfalls.md) —— 跨项目通用 pytest 陷阱骨架（ainmm:initialize 以此为骨架填项目专属陷阱）。

**实操 skill（同插件，`autotest:` 命名空间）**：

- `pytest-api-dev` —— 接口测试开发全流程：搭四层基建 → 八步法设计用例 → Allure 装饰出报告（+4 份接口类型指引 references）。
- `pytest-ao-architecture-reviewer` —— 审查测试代码是否符合四层架构（signal→验证→失败症状清单）。
- `pytest-bdd` —— pytest-bdd（Gherkin）业务流程测试。
- `pytest-unit-test` —— 基础设施单测（utils 纯逻辑）+ pytest-cov 覆盖率。

**周边（同插件非 skill）**：PostToolUse lint hook（P01-P12 机械规则，落盘 `.py` 自动查）。
