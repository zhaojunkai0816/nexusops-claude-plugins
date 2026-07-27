---
name: pytest-bdd-flow-test
description: 写业务流程测试（pytest-bdd / Gherkin）。当用户要「写业务流程测试/多步骤场景/加 .feature 测试/端到端流程/审批或全生命周期场景」，或提到 pytest-bdd/Gherkin/Scenario/step_defs/feature 时使用。单接口测试查 pytest-api-test-case-design（同插件内），脚手架查 pytest-ao-scaffold（同插件内）。流程测试放项目流程测试目录（如 tests/flow/，按项目实际，含 features/ + step_defs/），用 Epic/Feature/Story 分层，@smoke 标签按项目约定自动映射 CRITICAL 严重度（若有）。
---

# pytest-bdd-flow-test —— 业务流程测试（pytest-bdd）

## 这个 skill 解决什么

用 **pytest-bdd（Gherkin）** 写**多步骤多状态**的端到端业务流程测试（创建→更新→切换→删除、审批流、全生命周期）。单接口测试（一个 Controller 方法的正/负/边界）→ `pytest-api-test-case-design`（同插件内），不是本 skill。

## 与单接口测试的区别

| 维度 | 单接口（项目单接口测试目录） | 业务流程（项目流程测试目录，如 tests/flow） |
| --- | --- | --- |
| 范式 | pytest 函数/类 | pytest-bdd Gherkin（.feature + step_defs） |
| 状态 | 单请求 | 跨步骤共享（流程上下文 fixture） |
| 断言 | 单响应字段 | 业务终态（多步后查状态） |
| 分层 | Epic/Feature/Story | Epic/Feature/Story（同） |

## 命名约定铁律（最高优先级）

三者**同名**绑定，任一不一致 pytest-bdd 就绑不上或 Allure 标签错：

```
<项目流程目录>/features/<name>.feature          ← Gherkin 场景
<项目流程目录>/step_defs/test_<name>.py         ← 薄胶水步骤定义
scenarios("../features/<name>.feature")          ← step_def 模块顶部绑定（路径相对 step_def 文件）
```

> 项目流程目录为通用示例（如 `tests/flow/`），按项目实际目录结构替换。

## feature 文件写法（4 要素）

```gherkin
@flow
Feature: 用户全生命周期管理           ← 顶部 @flow 标签 + Feature 3 段式（作为…我希望…以便…）
  作为系统管理员
  我希望依次执行创建、更新邮箱、禁用、删除
  以便验证用户管理接口（UserController /user）的完整业务流程

  @smoke                              ← @smoke 标签 → 按项目约定自动映射 Allure severity CRITICAL（若有）
  Scenario: 创建用户后更新邮箱、禁用并删除
    Given 已用超管建立会话登录
    When 创建一个新用户
    Then 返回的用户编码与 ID 均非空
    When 将该用户邮箱更新为 "flow_user@example.com"   ← 参数用 "{email}" 占位
    Then 用户详情的邮箱应为 "flow_user@example.com"
    When 禁用该用户
    Then 用户状态应为 0
    When 删除该用户
    Then 删除接口应返回业务成功
```

- 顶部 `@flow` 标签：标识流程测试（便于 `-m flow` 过滤）。
- `@smoke` 标签：核心场景标，项目约定（若有）由项目流程 conftest 自动映射 `severity=CRITICAL`（其余 NORMAL）；无此约定则手标 severity。
- 步骤用**中文业务语言**（「创建用户」非「调用 create 接口」）。
- 参数化步骤：`"{email}"` 占位，step_def 用 `parsers.parse('... "{email}"')` 匹配（占位名必须与参数名一致）。

## step_defs 写法（薄胶水原则）

每个 step = 「取流程上下文 → 调 service/ao → 结果写回流程上下文」。

```python
from pytest_bdd import given, parsers, scenarios, then, when
import allure
import pytest

scenarios("../features/user_lifecycle.feature")   # ← 命名铁律

pytestmark = [
    allure.epic("项目平台"),  # 示例，按项目实际替换
    allure.feature("用户全生命周期"),
    allure.tag("Flow", "UserController"),  # 示例，按项目实际替换
    pytest.mark.flow,
]

_FLOW_USER_ID = "flow_user_id"   # 流程上下文键（模块级常量，禁魔法字符串）


@when("创建一个新用户", target_fixture="created_user")
def _create_user(user_service, flow_context):  # flow_context 为项目流程上下文 fixture（若有）
    data = user_service.create()
    flow_context[_FLOW_USER_ID] = int(data["id"])    # 写回共享状态
    return data                                       # target_fixture 暴露给下一个 step


@when(parsers.parse('将该用户邮箱更新为 "{email}"'), target_fixture="updated_user")
def _update_email(user_service, flow_context, email):
    return user_service.update(user_id=flow_context[_FLOW_USER_ID], email=email)
```

**禁止**（薄胶水红线）：
- ❌ step 里手搓 HTTP / 拼 Request（必须走 service/ao）。
- ❌ step 里写业务规则 / 重复 service 逻辑。
- ❌ step 里 `if response.code == 0` 判定（判定归 service/test）。

## 跨步骤状态：流程上下文 + 模块级常量键

- 流程上下文 fixture（项目流程 conftest 的 **function 级** fixture，如有 `flow_context`）：单个 Scenario 内共享 dict，隔离每个场景。
- step 之间**禁**靠返回值传状态（pytest-bdd 只在设了 `target_fixture` 时把返回值暴露为 fixture，多步链式传值脆弱）。统一读写 `flow_context[<模块级常量>]`。
- session 级共享（如登录令牌）仍走项目登录 fixture（如有 `session_auth`）+ 项目测试上下文（如有 `TestContext`，由项目根 conftest 管）。

## 多角色切换

项目当前若用单一超管会话（项目登录 fixture，如有 `session_auth`）。若需要多角色：
- **不要**在 step 里手写登录污染共享客户端。
- 用项目独立鉴权方式（若有，如 `isolated_auth_service` 独立客户端 + 本地上下文，或新加一个 `with_user(role)` 风格 fixture，`with` 块结束自动还原）。

## 断言：业务终态

- 流程测试断**多步后的业务终态**（用户状态==0、邮箱已更新、删除后不可查），不是单响应 success。
- 前置 / Given / When 里走 service（隐式信任其硬断言）；终态 Then 里可直调 ao 查状态 + 项目断言工具软断言（如有 `check_*`）。

## 前置数据与清理

- 需要业务数据 → 流程内 `service.create()` 自建，并在流程末步删除（见样例的「禁用→删除」收尾）。
- 项目若无预算/组织/审批流预置数据体系，用 `.env` 超管经项目登录 fixture（如有 `session_auth`）登录即可。
- 破坏性负向场景（如故意制造脏数据）**不要**在 flow 里跑——flow 只跑「业务应成功」的正向链路。

## 坑清单

- **命名铁律**三者不一致 → 场景绑不上 / Allure Feature 错。
- **step 文本必须 byte 一致**（含标点 / 引号 / 空格）；参数化用 `parsers.parse`，别手抠字符串。
- **禁**靠 step 返回值跨多步传状态 → 用流程上下文。
- `@smoke` → severity 由项目流程 conftest（如有 `pytest_collection_modifyitems`）自动标，别手写；无此约定则手标。
- 项目登录 fixture 是 session 单例，**禁**在 step 里重复登录污染共享令牌。

## Checklist

- [ ] `features/<name>.feature` ↔ `step_defs/test_<name>.py` ↔ `scenarios("../features/<name>.feature")` 同名。
- [ ] feature 顶部 `@flow`，核心场景 `@smoke`；Feature 3 段式；步骤中文业务语言。
- [ ] step 薄胶水：只 context→service/ao→写回；无业务逻辑 / 无裸 HTTP / 无手搓 Request。
- [ ] 跨步骤状态走流程上下文 + 模块级常量键，不靠返回值。
- [ ] 终态断言查业务状态；前置走 service 隐式信任。
- [ ] Epic/Feature/Story + `pytest.mark.flow`；severity 按项目约定自动标或手标。

## 与其它 skill / 规则的分工

- 单接口用例 → `pytest-api-test-case-design`（同插件内）；脚手架 → `pytest-ao-scaffold`（同插件内）；断言纪律 → 项目本地 `.claude/rules/pytest-assertion.md`（若有，先确认存在再读，缺失跳过）；Allure → 项目本地 `.claude/rules/pytest-allure.md`（若有）。

## 参考

- canonical 产物：项目内 canonical 流程测试文件（如有 `features/<name>.feature` + `step_defs/test_<name>.py` + 流程 conftest，按项目实际路径替换）。
