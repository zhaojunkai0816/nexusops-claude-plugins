---
name: api-test-method
description: pytest 接口自动化方法论：AO 四层落地、两层断言纪律、Allure 分层标签、DB 只读断言、用例设计（正向/负向/批量/边界）、AC 覆盖核对、Gate4 质量门。当接口测试需要方法论指引时使用；规则细节读项目本地 .claude/rules/pytest-*.md。
---

# api-test-method —— pytest 接口自动化方法论

本 skill 只给**方法论与流程**，规则细节（四层边界/断言/Allure/Model/DB/目录）读项目本地 `.claude/rules/pytest-*.md`，不在此复制。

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

## 何时读规则文件

本 skill 只给流程。具体规范查 reference + 项目本地 rules：

- **AO 四层边界/两层断言/DB 断言/Model 建模**（通用）：查本 skill 的 `references/pytest-ao-layer.md` / `pytest-assertion.md` / `pytest-db-assertion.md` / `pytest-model.md`（纯通用，跨项目适用）。
- **Allure 标签/测试目录组织**（项目专属）：读项目本地 `.claude/rules/pytest-allure.md` / `pytest-test-structure.md`（若有，先确认存在再读，缺失跳过不凭记忆——目录命名与 allure 约定各项目不同）。

不凭记忆，以规则原文为准。不同项目规则集可能不同，以被测项目本地规则为准。
