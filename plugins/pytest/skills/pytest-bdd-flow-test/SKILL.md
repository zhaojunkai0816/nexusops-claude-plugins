---
name: pytest-bdd-flow-test
description: 用 pytest-bdd（Gherkin）写业务流程测试。当用户要「写业务流程测试/多步骤场景/加 .feature 测试/端到端流程/审批或全生命周期场景」，或提到 pytest-bdd/Gherkin/Scenario/step_defs/feature 时使用。单接口测试查 pytest-api-test-case-design，脚手架查 pytest-ao-scaffold。**先看「适用边界」判断该不该用 BDD**——不是所有场景测试都适合 BDD（负向越权/断言密集/数据驱动用 pytest 编排更直接）。BDD 放该 feature 的 scenario/（feature 内跨接口流程）或 tests/flow/（跨 feature/epic 流程），用 Epic/Feature/Story 分层，@smoke 标签按项目约定自动映射 CRITICAL 严重度（若有）。
---

# pytest-bdd-flow-test —— 业务流程测试（pytest-bdd）

## 这个 skill 解决什么

用 **pytest-bdd（Gherkin）** 写**多步骤多状态**的业务流程测试（创建→更新→切换→删除、审批流、全生命周期）。单接口测试（一个 Controller 方法的正/负/边界）→ `pytest-api-test-case-design`（同插件内），不是本 skill。

## 适用边界：何时用 BDD，何时用 pytest 编排（先读）

**不是所有 scenario/ 都该用 BDD。** BDD 的价值是「Gherkin 让非技术人员读懂验收标准」，只有**有业务叙事的正向主流程**才兑现这个价值。负向越权、断言密集、数据驱动用 BDD 是过度工程——pytest 编排（`test_*.py` 里串多个 AO + 断言）更直接。

| 场景类型 | 形式 | 理由 |
| --- | --- | --- |
| ✅ **正向治理主流程**（有业务故事线、PM/测试经理关心、AC 是 Given-When-Then） | BDD | Gherkin 让非技术人员读懂验收标准；步骤是业务语言（「转移所有权」非「调 transfer 接口」） |
| ❌ **负向越权矩阵**（N 种角色调同一接口断言 403/越权） | pytest 编排 | `@pytest.mark.parametrize` 几行搞定；BDD 要给每角色写 Scenario Outline + step，更啰嗦 |
| ❌ **断言密集型**（级联删除查 A/B/C/D 的 DB 状态 + 关联行数） | pytest 编排 | 核心是断言细节，Gherkin 表达不了，全塞进 Then step 里 feature 成摆设、真实逻辑还在 step_defs |
| ❌ **数据驱动**（同流程跑 N 组参数） | pytest 编排 | BDD `Scenario Outline` 远不如 `parametrize` 灵活 |
| ⚠ **保护不变式**（如「某实体始终至少一名管理员」贯穿多步） | 看主线 | 若主线是正向治理主流程 → BDD（不变式作为其中一个 Then）；若纯粹只验不变式无叙事 → pytest |

**判定口诀**：问自己「这条场景讲得出一个业务故事吗（作为谁、为某目的、做某事、得到某业务结果）」——讲得出且 PM 会想读 → BDD；讲不出、本质是「N 种输入 × 断言」 → pytest 编排。**BDD 不是 scenario/ 的强制形式，是其中一种可选形式。**

> 判定后：越权 / IDOR / 级联断言这类保持 pytest 编排（归 `feature_*/api/` 或 `scenario/test_*.py`）；管理员交接、误删恢复这类有叙事的正向主流程才用 BDD。

## 与单接口测试的区别

| 维度 | 单接口（`feature_*/api/`） | 业务流程（`feature_*/scenario/` 或 `tests/flow/`） |
| --- | --- | --- |
| 范式 | pytest 函数/类 | pytest-bdd Gherkin（.feature + step_defs） |
| 状态 | 单请求 | 跨步骤共享（scenario_context） |
| 断言 | 单响应字段 | 业务终态（多步后查状态） |
| 分层 | Epic/Feature/Story | Epic/Feature/Story（同） |

## 放哪：scenario/ 还是 tests/flow/

BDD 有两个位置（目录组织详见 `api-test-method` 的 references/pytest-test-structure.md）：

- **feature 内的跨接口流程**（最常见）→ 该 feature 的 `scenario/features/` + `scenario/step_defs/`。
- **跨 feature / 跨 epic 的流程** → `tests/flow/features/` + `tests/flow/step_defs/`。

> 不要为「跨 feature」硬把 feature 内的流程塞进 `tests/flow/`——feature 内聚优先；只有真跨 feature/epic 才提升到 `tests/flow/`。

## 命名约定铁律（最高优先级）

三者**同名**绑定，任一不一致 pytest-bdd 就绑不上或 Allure 标签错：

```
<scenario 或 tests/flow>/features/<name>.feature     ← Gherkin 剧本
<scenario 或 tests/flow>/step_defs/test_<name>.py    ← 薄胶水步骤定义
scenarios("../features/<name>.feature")               ← step_def 模块顶部绑定（路径相对 step_def 文件）
```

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
- `@smoke` 标签：核心场景标，BDD 所在目录的 `conftest.py`（若有）自动映射 `severity=CRITICAL`（其余 NORMAL）；无此约定则手标 severity。
- 步骤用**中文业务语言**（「创建用户」非「调用 create 接口」）。
- 参数化步骤：`"{email}"` 占位，step_def 用 `parsers.parse('... "{email}"')` 匹配（占位名必须与参数名一致）。

## step_defs 写法（薄胶水原则）

每个 step = 「取 scenario_context → 调 service/ao → 结果写回 scenario_context」。

```python
from pytest_bdd import given, parsers, scenarios, then, when
import allure
import pytest

# 项目 allure 常量（若有，如 constants/allure.py），按项目实际路径/常量名替换
from constants.allure import EPIC_XXX, FEATURE_XXX, TAG_DOMAIN_XXX

scenarios("../features/user_lifecycle.feature")   # ← 命名铁律

pytestmark = [
    allure.epic(EPIC_XXX),
    allure.feature(FEATURE_XXX),
    allure.tag(TAG_DOMAIN_XXX),   # ← 宏观业务域常量，非 Controller 名 / 非 "Flow"
    pytest.mark.flow,
]

_FLOW_USER_ID = "flow_user_id"   # scenario_context 键（模块级常量，禁魔法字符串）


@given("已创建一个活跃用户")
def _create_active_user(user_service, scenario_context):  # scenario_context 为项目 BDD 上下文 fixture（若有）
    created = user_service.create()
    scenario_context[_FLOW_USER_ID] = int(created["id"])    # 写回共享状态
```

**禁止**（薄胶水红线）：
- ❌ step 里手搓 HTTP / 拼 Request（必须走 service/ao）。
- ❌ step 里写业务规则 / 重复 service 逻辑。
- ❌ step 里 `if response.code == 0` 判定（判定归 service/test）。

## 跨步骤状态：scenario_context + 模块级常量键

- `scenario_context`（项目 pytest 包提供的 **function 级** plugin fixture，若有）：单个 Scenario 内共享 dict，每场景独立一份、隔离互不污染。
- step 之间**禁**靠返回值传状态（pytest-bdd 只在设了 `target_fixture` 时把返回值暴露为 fixture，多步链式传值脆弱）。统一读写 `scenario_context[<模块级常量>]`。
- session 级共享（如登录令牌）仍走项目登录 fixture（如有 `session_auth`，由根 conftest 管，session 级单例）。
- 命名用 `scenario_context`（突出 BDD 语义），**不是** `flow_context`——若项目 pytest 包已改名，以包实际提供的为准（agent 运行时 Grep 确认 fixture 名）。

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
- 破坏性负向场景（如故意制造脏数据）**不要**在 BDD 里跑——BDD 只跑「业务应成功」的正向链路（负向越权归 `api/` 的 pytest 编排，见「适用边界」）。

## 坑清单

- **适用边界没过**：越权 / 断言密集 / 数据驱动硬塞 BDD → feature 成摆设、step_defs 膨胀（先判定该不该 BDD）。
- **命名铁律**三者不一致 → 场景绑不上 / Allure Feature 错。
- **step 文本必须 byte 一致**（含标点 / 引号 / 空格）；参数化用 `parsers.parse`，别手抠字符串。
- **禁**靠 step 返回值跨多步传状态 → 用 `scenario_context`（不是旧称 `flow_context`，以项目包实际为准）。
- `@smoke` → severity 由 **BDD 所在目录的 `conftest.py`**（若有 `pytest_collection_modifyitems`，按 `nodeid` 含 `/step_defs/` 识别 BDD 用例）自动标；无此约定则手标。
- 项目登录 fixture 是 session 单例，**禁**在 step 里重复登录污染共享令牌。

## Checklist

- [ ] **先过「适用边界」**：这条场景有业务叙事、PM 会想读吗？是 → BDD；越权/断言密集/数据驱动 → 用 pytest 编排，别硬塞 Gherkin。
- [ ] 放对位置：feature 内跨接口 → 该 feature 的 `scenario/`；跨 feature/epic → `tests/flow/`。
- [ ] `features/<name>.feature` ↔ `step_defs/test_<name>.py` ↔ `scenarios("../features/<name>.feature")` 同名。
- [ ] feature 顶部 `@flow`，核心场景 `@smoke`；Feature 3 段式；步骤中文业务语言。
- [ ] step 薄胶水：只 scenario_context→service/ao→写回；无业务逻辑 / 无裸 HTTP / 无手搓 Request。
- [ ] 跨步骤状态走 `scenario_context` + 模块级常量键，不靠返回值。
- [ ] 终态断言查业务状态；前置走 service 隐式信任。
- [ ] Epic/Feature/Tag 走项目 allure 常量（非硬编码、非 Controller 名）；`pytest.mark.flow`；severity 按项目约定自动标或手标。

## 与其它 skill / 规则的分工

- 单接口用例 → `pytest-api-test-case-design`（同插件内）；脚手架 → `pytest-ao-scaffold`（同插件内）；断言纪律 → 详见 `api-test-method` 的 references/pytest-assertion.md；Allure → 详见 `api-test-method` 的 references/pytest-allure.md；目录组织 → 详见 `api-test-method` 的 references/pytest-test-structure.md。

## 参考

- canonical 产物：项目内 BDD 试点（如有 `features/<name>.feature` + `step_defs/test_<name>.py` + 所在目录 conftest，按项目实际路径替换）。
