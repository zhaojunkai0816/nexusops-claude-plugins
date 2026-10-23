---
name: pytest-bdd
description: 用 pytest-bdd（Gherkin）写业务流程测试。当用户要「写业务流程测试/多步骤场景/加 .feature 测试/端到端流程/审批或全生命周期场景」，或提到 pytest-bdd/Gherkin/Scenario/step_defs/feature 文件时使用。单接口测试开发（脚手架+用例设计）查 autotest:pytest-api-dev。**先看「适用边界」判断该不该用 BDD**——不是所有场景测试都适合 BDD（负向越权/断言密集/数据驱动用 pytest 编排更直接）。 不要用于：接口自动化用例设计（查 autotest:pytest-api-dev）、单元测试（查 autotest:pytest-unit-test）。
paths:
  - "**/*.py"
  - "**/*.feature"
---

# pytest-bdd —— 业务流程测试（Gherkin）

用 **pytest-bdd（Gherkin）** 写**多步骤多状态**的业务流程测试（创建→更新→切换→删除、审批流、全生命周期）。单接口测试（一个 Controller 方法的正/负/边界）→ `autotest:pytest-api-dev`（同插件内），不是本 skill。

> 本 skill 的收集/解析机制均从 pytest-bdd 源码确认（`scenarios()` 注入调用模块、step 即 fixture、tag 自动变 mark），不是猜测。

## 适用边界：何时用 BDD，何时用 pytest 编排（先读）

**不是所有 scenario/ 都该用 BDD。** BDD 的价值是「Gherkin 让非技术人员读懂验收标准」，只有**有业务叙事的正向主流程**才兑现这个价值。

| 场景类型 | 形式 | 理由 |
| --- | --- | --- |
| ✅ **正向治理主流程**（有业务故事线、PM/测试经理关心、AC 是 Given-When-Then） | BDD | Gherkin 让非技术人员读懂验收标准；步骤是业务语言（「转移所有权」非「调 transfer 接口」） |
| ❌ **负向越权矩阵**（N 种角色调同一接口断言 403/越权） | pytest 编排 | `@pytest.mark.parametrize` 几行搞定；BDD 要给每角色写 Scenario Outline + step，更啰嗦 |
| ❌ **断言密集型**（级联删除查 A/B/C/D 的 DB 状态 + 关联行数） | pytest 编排 | 核心是断言细节，Gherkin 表达不了，全塞进 Then step 里 feature 成摆设、真实逻辑还在 step_defs |
| ❌ **数据驱动**（同流程跑 N 组参数） | pytest 编排 | 复杂数据驱动 `parametrize` 远比 Scenario Outline 灵活（Outline 只适合 2~3 组可读示例，见下文） |
| ⚠ **保护不变式**（如「某实体始终至少一名管理员」贯穿多步） | 看主线 | 主线是正向主流程 → BDD（不变式作为其中一个 Then）；纯验不变式无叙事 → pytest |

**判定口诀**：问自己「这条场景讲得出一个业务故事吗（作为谁、为某目的、做某事、得到某业务结果）」——讲得出且 PM 会想读 → BDD；讲不出、本质是「N 种输入 × 断言」 → pytest 编排（归 `feature_*/api/` 或 `feature_*/scenario/test_*.py`）。

## 与单接口测试的区别

| 维度 | 单接口（`feature_*/api/`） | 业务流程（BDD） |
| --- | --- | --- |
| 范式 | pytest 函数/类 | pytest-bdd Gherkin（.feature + step_defs） |
| 状态 | 单请求 | 跨步骤共享（scenario_context） |
| 断言 | 单响应字段 | 业务终态（多步后查状态） |
| 分层 | Epic/Feature/Story | Epic/Feature/Story（同） |

## 目录与命名（默认约定）

**默认叫法统一用 `scenario`**：目录 `tests/scenario/`、feature 内子目录 `scenario/`、上下文 fixture `scenario_context`、marker `@scenario`。**历史项目已有别的叫法（如 `tests/flow/`、`flow_context`、`flow` marker）则遵循项目现状**——agent 先看项目已有 BDD 产物的目录与命名再动手，不把旧项目硬迁新约。

两处落点：

- **feature 内的跨接口流程**（最常见）→ 该 feature 的 `scenario/features/<name>.feature` + `scenario/step_defs/<name>.py`。
- **跨 feature / 跨 epic 的流程** → `tests/scenario/features/<name>.feature` + `tests/scenario/step_defs/<name>.py`。

> 不要为「跨 feature」硬把 feature 内的流程塞进 `tests/scenario/`——feature 内聚优先；只有真跨 feature/epic 才提升。

### 命名铁律（三者同名绑定）

```
<scenario 或 tests/scenario>/features/<name>.feature      ← Gherkin 剧本
<scenario 或 tests/scenario>/step_defs/<name>.py          ← 薄胶水步骤定义（不带 test_ 前缀）
scenarios("../features/<name>.feature")                    ← step_def 模块顶部绑定（相对 step_def 文件）
```

**step_defs 不带 `test_` 前缀**（薄胶水层不是测试文件）。前提是 pytest 配置把 `step_defs/` 纳入收集（见下「收集机制」）：

```toml
# pyproject.toml
[tool.pytest.ini_options]
python_files = ["test_*.py", "*/step_defs/*.py"]
markers = [
    "scenario: BDD 业务流程测试",
    "smoke: 核心冒烟场景",
]
```

- `*/step_defs/*.py` 含路径分隔符，pytest 按全路径匹配（fnmatch 语义），所有 step_defs 下的模块都会被收集。
- markers 注册避免 `PytestUnknownMarkWarning`（Gherkin tag 会自动变成同名 pytest mark，见下）。
- 每个目录放 `__init__.py`（同 [pytest-test-structure.md](../api-test-method/references/pytest-test-structure.md)）——防两个 step_defs 目录下同名 `<name>.py` 触发 pytest 模块名冲突。

## 收集与解析机制（源码确认，排障用）

- **`scenarios()` 把场景注入调用模块**：它向 step_def 模块的 locals 写入 `test_<场景名>` 函数。模块必须被 pytest 收集（匹配 `python_files`）场景才会跑——step_defs 免 test_ 前缀就必须配上面的 `python_files`。
- **feature 路径解析**：`scenarios("../features/x.feature")` 相对 step_def 文件所在目录；也可配 ini 的 `bdd_features_base_dir`（单一 features 根时 `scenarios("x.feature")` 免相对路径——团队两处落点用相对路径更稳）。
- **step 定义就是 pytest fixture**（`@given/@when/@then` 注册为 fixture）：步骤可放 step_def 模块、conftest 或共享模块，按 fixture 可见性解析。同名 step 文本冲突时按 fixture 作用域就近覆盖。
- **步骤解析四种 parser**：
  - 默认 **string**：**全等匹配**（`==`）——step 文本含标点/空格/引号必须 byte 一致，这就是「命名铁律」的根源。
  - `parsers.parse('... "{email}"')`：`{name}` 占位（`{n:d}` 可转 int），参数名必须与占位名一致。
  - `parsers.cfparse`：parse 增强版（类型卡片 `{kind:Type+}`）。
  - `parsers.re(r'...(?P<id>\d+)')`：正则 fullmatch + named groups。
- **Gherkin tag 自动变 pytest mark**（`pytest_bdd_apply_tag` 默认行为）：feature 顶部 `@scenario` → 所有场景自动挂 `pytest.mark.scenario`，`-m scenario` 直接过滤——**step_defs 里不必再手挂 `pytest.mark`**，pytestmark 只留 allure 标签。
- **`@smoke` → severity 映射**：conftest 用 marker 判断（比 nodeid 字符串匹配稳）：

```python
# tests/scenario/conftest.py（或 BDD 所在目录 conftest，按项目实际）
def pytest_collection_modifyitems(items):
    for item in items:
        if item.get_closest_marker("smoke"):
            item.add_marker(allure.severity(allure.severity_level.CRITICAL))
```

## pytest-bdd 能力全集（references，按需读）

上面是写用例时的速览；完整能力蒸馏在 references，遇到对应场景再读：

- [gherkin-syntax.md](references/gherkin-syntax.md) —— Gherkin 全语法支持：Background、Outline 多表+tag、Rule、Datatable/Docstring、`# language: zh-CN`，及已移除特性清单。
- [step-definitions.md](references/step-definitions.md) —— step 定义机制：step 即 fixture（可见性/就近覆盖）、四种 parser 选型与 converters、target_fixture、复用 fixture 作 step、conftest 共享 step、程序化生成 step（stacklevel）。
- [scenario-binding.md](references/scenario-binding.md) —— 绑定与收集：@scenario 手动 vs scenarios() 批量、feature 路径三层解析、代码生成三件工具（`pytest-bdd generate` / `--generate-missing` / `migrate`）、场景没跑的排障。
- [hooks-and-reporting.md](references/hooks-and-reporting.md) —— 7 个场景/步骤级 hook、`pytest_bdd_apply_tag` 接管 tag（如 `@todo`→skip）、Cucumber JSON 报告、Gherkin 终端输出。

## feature 文件写法（4 要素）

```gherkin
@scenario
Feature: 用户全生命周期管理           ← 顶部 @scenario 标签 + Feature 3 段式（作为…我希望…以便…）
  作为系统管理员
  我希望依次执行创建、更新邮箱、禁用、删除
  以便验证用户管理接口（UserController /user）的完整业务流程

  @smoke                              ← @smoke 标签 → conftest 映射 Allure severity CRITICAL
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

- 步骤用**中文业务语言**（「创建用户」非「调用 create 接口」）；关键字（Given/When/Then）默认英文。要全文中文可加 `# language: zh-CN` 头（gherkin-official 解析器支持，关键字变 假如/当/那么/场景/功能）——团队默认英文关键字 + 中文步骤文本。
- `@scenario`/`@smoke` 是 Gherkin tag，自动变 pytest mark（见「收集与解析机制」）。

## step_defs 写法（薄胶水原则）

每个 step = 「取 scenario_context → 调 service/ao → 结果写回 scenario_context」。

```python
from pytest_bdd import given, parsers, scenarios, then, when
import allure

# 项目 allure 常量（若有，如 constants/allure.py），按项目实际路径/常量名替换
from constants.allure import EPIC_XXX, FEATURE_XXX, TAG_DOMAIN_XXX

scenarios("../features/user_lifecycle.feature")   # ← 命名铁律

pytestmark = [
    allure.epic(EPIC_XXX),
    allure.feature(FEATURE_XXX),
    allure.tag(TAG_DOMAIN_XXX),   # ← 宏观业务域常量，非 Controller 名 / 非 "Flow"
]   # pytest.mark.scenario 不用挂——feature 顶部 @scenario 标签已自动生效

_FLOW_USER_ID = "flow_user_id"   # scenario_context 键（模块级常量，禁魔法字符串）


@given("已创建一个活跃用户")
def _create_active_user(user_service, scenario_context):  # scenario_context 为项目 BDD 上下文 fixture（若有）
    created = user_service.create()
    scenario_context[_FLOW_USER_ID] = int(created["id"])    # 写回共享状态


@when(parsers.parse('将该用户邮箱更新为 "{email}"'))
def _update_email(user_service, scenario_context, email):  # 参数名与占位名一致
    user_service.update_email(scenario_context[_FLOW_USER_ID], email)
```

**禁止**（薄胶水红线）：
- ❌ step 里手搓 HTTP / 拼 Request（必须走 service/ao）。
- ❌ step 里写业务规则 / 重复 service 逻辑。
- ❌ step 里 `if response.code == 0` 判定（判定归 service/test）。

## 跨步骤状态：scenario_context + 模块级常量键

- `scenario_context`（项目 pytest 包提供的 **function 级** plugin fixture，若有）：单个 Scenario 内共享 dict，每场景独立一份、隔离互不污染。**默认就叫 scenario_context**（历史项目已改名则以项目 pytest 包实际为准，agent 运行时 Grep 确认 fixture 名）。
- step 之间**禁**靠返回值传状态，统一读写 `scenario_context[<模块级常量>]`。pytest-bdd 官方也有 `@given(..., target_fixture="x")` 把返回值注入为 fixture 的机制——适合「单步产出给紧邻步骤用」；跨多步读写共享状态仍统一 scenario_context（可变 dict 直观、不用管 fixture 链），两种风格不混用。
- session 级共享（如登录令牌）仍走项目登录 fixture（如有 `session_auth`，由根 conftest 管，session 级单例）。

## 多角色切换

项目当前若用单一超管会话（项目登录 fixture，如有 `session_auth`）。若需要多角色：
- **不要**在 step 里手写登录污染共享客户端。
- 用项目独立鉴权方式（若有，如 `isolated_auth_service` 独立客户端 + 本地上下文，或新加一个 `with_user(role)` 风格 fixture，`with` 块结束自动还原）。

## 断言：业务终态

- 流程测试断**多步后的业务终态**（用户状态==0、邮箱已更新、删除后不可查），不是单响应 success。
- 前置 / Given / When 里走 service（隐式信任其硬断言）；终态 Then 里可直调 ao 查状态 + 项目断言工具软断言（如有 `check_*`）。断言纪律详见 [pytest-assertion.md](../api-test-method/references/pytest-assertion.md)。

## Scenario Outline（Gherkin 原生参数化）

```gherkin
Scenario Outline: 按角色过滤可见成员
    Given 以 "<role>" 角色登录
    Then 可见成员数为 <count>
    Examples:
      | role    | count |
      | admin   | 5     |
      | member  | 1     |
```

Outline 自动变 parametrize（id 为各列值拼接）。**只用于 2~3 组业务可读的示例**；复杂数据驱动（动态生成、计算期望值）归 pytest `parametrize`（见「适用边界」）。

## 前置数据与清理

- 需要业务数据 → 流程内 `service.create()` 自建，并在流程末步删除（见样例的「禁用→删除」收尾）。
- 项目若无预算/组织/审批流预置数据体系，用 `.env` 超管经项目登录 fixture（如有 `session_auth`）登录即可。
- 破坏性负向场景（如故意制造脏数据）**不要**在 BDD 里跑——BDD 只跑「业务应成功」的正向链路（负向越权归 `api/` 的 pytest 编排，见「适用边界」）。

## 坑清单

- **适用边界没过**：越权 / 断言密集 / 数据驱动硬塞 BDD → feature 成摆设、step_defs 膨胀（先判定该不该 BDD）。
- **命名铁律**三者不一致 → 场景绑不上 / Allure Feature 错。
- **step 文本 byte 一致**（默认 string parser 是 `==` 全等，含标点/引号/空格）；参数化步骤必须用 `parsers.parse`，占位名与函数参数名一致。
- **step_defs 免 test_ 前缀忘了配 `python_files`** → 场景静默不被收集（`pytest --collect-only -q` 验证）。
- **markers 未注册** → `PytestUnknownMarkWarning` 刷屏（tag 自动变 mark，`@scenario`/`@smoke` 都要注册）。
- **两个 step_defs 目录同名文件无 `__init__.py`** → pytest 模块名冲突（import file mismatch）。
- **禁**靠 step 返回值跨多步传状态 → 用 `scenario_context`（历史项目以项目包实际为准）。
- 项目登录 fixture 是 session 单例，**禁**在 step 里重复登录污染共享令牌。

## Checklist

- [ ] **先过「适用边界」**：这条场景有业务叙事、PM 会想读吗？是 → BDD；越权/断言密集/数据驱动 → pytest 编排。
- [ ] 放对位置：feature 内跨接口 → 该 feature 的 `scenario/`；跨 feature/epic → `tests/scenario/`（历史项目遵循现有目录）。
- [ ] `features/<name>.feature` ↔ `step_defs/<name>.py`（无 test_ 前缀）↔ `scenarios("../features/<name>.feature")` 同名。
- [ ] `python_files` 含 `*/step_defs/*.py`；markers 注册 `scenario`/`smoke`；各目录有 `__init__.py`。
- [ ] feature 顶部 `@scenario`，核心场景 `@smoke`；Feature 3 段式；步骤中文业务语言。
- [ ] step 薄胶水：只 scenario_context→service/ao→写回；无业务逻辑 / 无裸 HTTP / 无手搓 Request。
- [ ] 跨步骤状态走 `scenario_context` + 模块级常量键，不靠返回值。
- [ ] 终态断言查业务状态；前置走 service 隐式信任。
- [ ] Epic/Feature/Tag 走项目 allure 常量（非硬编码、非 Controller 名）；severity 由 conftest 按 `@smoke` marker 映射或手标。
- [ ] `pytest --collect-only -q` 能收集到场景（防 python_files 配漏）。

## 与其它 skill 的分工

全部 skill 与 reference 的分工见 `autotest:api-test-method` 的全插件路由表（唯一路由中心，本 skill 不另维护）。
