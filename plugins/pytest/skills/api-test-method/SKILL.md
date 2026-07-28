---
name: api-test-method
description: pytest 接口自动化方法论：AO 四层落地、两层断言纪律、Allure 分层标签、DB 只读断言、用例设计（正向/负向/批量/边界）、AC 覆盖核对、Gate4 质量门。当接口测试需要方法论指引时使用——涉及「pytest 接口自动化、AO 四层、两层断言、Allure 分层、DB 只读断言、用例设计、AC 覆盖、Gate4」时使用。
user-invocable: false
---

# api-test-method —— pytest 接口自动化方法论

本 skill 只给**方法论与流程**，规则细节（四层边界/断言/Allure/Model/DB/目录）在同插件其他 skill + 本 skill 的 references，自包含、不读项目本地文件、不凭记忆。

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

- Service 层**只用硬断言**（软断言进 Service 会污染下游）
- 负向用例用 `check_failed` + `check_msg_contains` 不精确等
- 入口统一走项目 `ResponseChecker`，禁散落 `assert_*`

## 三、Allure 分层标签（若项目用 allure）

- API 测试：`Epic` + `Feature` + `Story`（取自 requirements 同名）
- 单测：`suite` + `sub_suite`（禁与 Epic/Feature/Story 混用）
- Title 必填语义化、Severity 必标、id 必填唯一稳定
- attach 走项目 allure_utils，不手写

## 四、DB 只读断言（若项目接了 DB）

- 只在 API 不可信/不可见时用（软删除、审计字段、状态、关联表、计数）
- 只读红线：不写、不替代 API 做数据准备
- 两层断言（require_db_* / check_db_*）、雪花 id 转 int

## 五、用例设计

- 按业务场景（非接口动作）组织
- 正向 / 负向 / 批量 / 边界 四类
- @allure.id + severity + 业务 story（若项目有 allure 规则）
- 复用既有 AO/Service/Model，不重复造

## 六、Gate4 质量门

- 后端在跑才能跑接口测试（按项目部署规则确认）
- 跑 pytest 收结果，分类失败：断言失败 / 通信异常 / 后端没起
- AC 逐条核对：covered / gaps / redundant
- 全覆盖不强行造、有缺口不瞒（判例四）

## 规则来源（同插件 skill + reference，非项目本地文件）

本 skill 给方法论。具体规范查同插件其他 skill + 本 skill 的 references：

- **AO 四层边界**：[`references/pytest-ao-layer.md`](references/pytest-ao-layer.md)（AO/Service/Factory/Model 职责、依赖方向、跨层红线）。
- **断言纪律**：[`references/pytest-assertion.md`](references/pytest-assertion.md)（require_* 硬 / check_* 软两层、Service 只用硬断言、负向用例 check_failed）。
- **DB 断言**：[`references/pytest-db-assertion.md`](references/pytest-db-assertion.md)（只读红线、两层断言、雪花 id 转 int）。
- **Model 建模**：[`references/pytest-model.md`](references/pytest-model.md)（不照搬实体、Request/Response 分离、to_payload、Field 约定）。
- **Allure 标签**：[`references/pytest-allure.md`](references/pytest-allure.md)（分层禁混用、Title/Severity/id 必填、attach 走工具）。
- **测试目录组织**：[`references/pytest-test-structure.md`](references/pytest-test-structure.md)（按 epic/feature 组织、snake_case、api/scenario 分离）。

不凭记忆，以这些 reference 原文为准。
