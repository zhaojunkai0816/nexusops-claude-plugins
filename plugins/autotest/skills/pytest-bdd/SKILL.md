---
name: pytest-bdd
description: 用 pytest-bdd（Gherkin）写业务流程测试（tests/bdd/ 唯一大本营：features 单一 Gherkin 池 + steps 层级×业务域共享 + scenario/e2e 双 runner）。当用户要「写业务流程测试/多步骤场景/加 .feature 测试/端到端流程/审批或全生命周期场景/BDD 场景」，或提到 pytest-bdd/Gherkin/Scenario/feature 文件/steps/scenario_context 时使用。单接口测试开发（脚手架+用例设计）查 autotest:pytest-api-autotest。**先看「适用边界」判断该不该用 BDD**——不是所有场景测试都适合 BDD（负向越权/断言密集/数据驱动用 pytest 编排更直接）。 不要用于：接口自动化用例设计（查 autotest:pytest-api-autotest）、单元测试（查 autotest:pytest-unit-test）。
paths:
  - "**/*.py"
  - "**/*.feature"
---

# pytest-bdd —— 业务流程测试（Gherkin）

用 **pytest-bdd（Gherkin）** 写**多步骤多状态**的业务流程测试（创建→更新→切换→删除、审批流、全生命周期）。单接口测试（一个 Controller 方法的正/负/边界）→ `autotest:pytest-api-autotest`（同插件内），不是本 skill。

> 本 skill 的收集/解析机制均从 pytest-bdd 源码确认（`scenarios()` 注入调用模块、step 即 fixture、tag 自动变 mark），不是猜测。

## 适用边界：何时用 BDD，何时用 pytest 编排（先读）

**不是所有 scenario/ 都该用 BDD。** BDD 的价值是「Gherkin 让非技术人员读懂验收标准」，只有**有业务叙事的正向主流程**才兑现这个价值。

| 场景类型 | 形式 | 理由 |
| --- | --- | --- |
| ✅ **正向治理主流程**（有业务故事线、PM/测试经理关心、AC 是 Given-When-Then） | BDD | Gherkin 让非技术人员读懂验收标准；步骤是业务语言（「转移所有权」非「调 transfer 接口」） |
| ❌ **负向越权矩阵**（N 种角色调同一接口断言 403/越权） | pytest 编排 | `@pytest.mark.parametrize` 几行搞定；BDD 要给每角色写 Scenario Outline + step，更啰嗦 |
| ❌ **断言密集型**（级联删除查 A/B/C/D 的 DB 状态 + 关联行数） | pytest 编排 | 核心是断言细节，Gherkin 表达不了，全塞进 Then step 里 feature 成摆设、真实逻辑还在 steps |
| ❌ **数据驱动**（同流程跑 N 组参数） | pytest 编排 | 复杂数据驱动 `parametrize` 远比 Scenario Outline 灵活（Outline 只适合 2~3 组可读示例，见下文） |
| ⚠ **保护不变式**（如「某实体始终至少一名管理员」贯穿多步） | 看主线 | 主线是正向主流程 → BDD（不变式作为其中一个 Then）；纯验不变式无叙事 → pytest |

**判定口诀**：问自己「这条场景讲得出一个业务故事吗（作为谁、为某目的、做某事、得到某业务结果）」——讲得出且 PM 会想读 → BDD（进 `tests/bdd/`）；讲不出、本质是「N 种输入 × 断言」 → pytest 编排（归 `feature_*/api/`，流程场景另手挂 `pytest.mark.scenario`）。

## 与单接口测试的区别

| 维度 | 单接口（`feature_*/api/`） | 业务流程（BDD） |
| --- | --- | --- |
| 范式 | pytest 函数/类 | pytest-bdd Gherkin（.feature + steps + runner） |
| 状态 | 单请求 | 跨步骤共享（scenario_context） |
| 断言 | 单响应字段 | 业务终态（多步后查状态） |
| 分层 | Epic/Feature/Story | Epic/Feature/Story（同） |

## 目录与命名（bdd/ 唯一大本营）

目录结构与 marker 体系的**真相源在 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」**（tests/ 镜像 requirements + `tests/bdd/` 大本营 + marker 五件套 + `requires` 能力门控 + conftest 分层），本节只留 BDD 专属细节，不另维护结构矩阵。

BDD 全部进 `tests/bdd/`：

- **`features/` 唯一 Gherkin 池**——剧本按业务流程命名（`<域>_<流程>.feature`），不分 api/ui 形态（形态只体现在 runner 与 steps）。
- **`steps/` 共享步骤库**——按「层级 × 业务域」两维组织：`common/`（数据/DB 等形态无关）、`api/`（走 AO/Service）、`ui/`（走 pages/ PO）；step 薄胶水，全项目流程复用，不随 feature 1:1。
- **`scenario/` 接口驱动 runner**——`test_<流程>.py` 与 feature 同名 1:1 绑定，pytestmark = api + scenario。
- **`e2e/` 页面驱动 runner**——页面级真 e2e（从 UI 出发依赖完整前后端栈），pytestmark = ui + e2e，默认 `-m "not e2e"` 屏蔽（addopts 样板在 structure-rules）。
- **`bdd/conftest.py`**——steps 收编 star-import + `scenario_context` 唯一收口（收编机制见下「收集与解析机制」）。

**历史项目已有别的叫法/布局（如 `tests/flow/`、feature 内 `scenario/` 子目录、`step_defs/` 免前缀模式、`flow_context`）则遵循项目现状**——agent 先看项目已有 BDD 产物的目录与命名再动手，不把旧项目硬迁新约；新工程一律 bdd/ 大本营。

### 绑定命名铁律（runner ↔ feature 同名 1:1）

```text
tests/bdd/features/<流程>.feature             ← Gherkin 剧本
tests/bdd/scenario/test_<流程>.py             ← runner（test_ 前缀，pytest 默认收集）
scenarios("../features/<流程>.feature")        ← runner 模块顶部绑定（相对 runner 文件，e2e/ 同理）
```

- runner 文件**带 test_ 前缀**（新结构 runner 即测试模块，无需 `python_files` 扩展；历史 step_defs 免前缀模式的收集前提见 [scenario-binding.md](references/scenario-binding.md)）。
- steps 不随 feature 1:1——一个 feature 的剧本组合多个域的 steps；同一步骤文本全域只定义一次（跨模块同文本经 conftest 收编会静默覆盖）。
- 各目录放 `__init__.py`（包化，同 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」）。

## 收集与解析机制（速览——机制从源码确认，完整蒸馏在 references）

写用例只需知道三条：

- **step 定义就是 pytest fixture**（`@given/@when/@then` 注册为 fixture，注入**定义模块 globals**）：新结构里 steps 模块（`tests/bdd/steps/`）经 `tests/bdd/conftest.py` star-import 收编进 `bdd/` 子树可见域——**新建 steps 模块必须同步在 conftest 加 import**，漏了场景找不到 step；parser 选型 / target_fixture / 共享 step → [step-definitions.md](references/step-definitions.md)。
- **Gherkin tag 自动变 pytest mark**：feature 顶部 `@scenario` → 全场景自动挂 `pytest.mark.scenario`，`@smoke` → smoke 标，`-m scenario` / `-m smoke` 直接过滤——**steps 与 runner 都不必再手挂这两个 mark**；runner 的形态标（api/ui/e2e）走 pytestmark（样板见 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」marker 节）。语法与 tag 规则 → [gherkin-syntax.md](references/gherkin-syntax.md)。
- **`@smoke` → Allure severity 映射**走 conftest 的 `pytest_collection_modifyitems` + `get_closest_marker("smoke")`（比 nodeid 字符串匹配稳）——样板与 hooks 全表 → [hooks-and-reporting.md](references/hooks-and-reporting.md)。

场景没被收集 / 绑定不上等排障 → [scenario-binding.md](references/scenario-binding.md)「排障」节。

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
- `@scenario`/`@smoke` 是 Gherkin tag，自动变 pytest mark（见「收集与解析机制」）；**形态标签（api/ui/e2e）不进剧本**——形态是 runner 的事，pytestmark 自报（见下）。

## steps 写法（薄胶水原则）

steps 模块放 `tests/bdd/steps/<层级>/<域>_steps.py`（common/api/ui 三层），只定义步骤不绑剧本。每个 step = 「取 scenario_context → 调 service/ao（或 pages/ PO）→ 结果写回 scenario_context」。

```python
# tests/bdd/steps/api/user_steps.py
from pytest_bdd import given, parsers, when

_FLOW_USER_ID = "flow_user_id"   # scenario_context 键（模块级常量，禁魔法字符串）


@given("已创建一个活跃用户")
def _create_active_user(user_service, scenario_context):  # scenario_context 为 BDD 上下文 fixture（bdd/conftest 收口）
    created = user_service.create()
    scenario_context[_FLOW_USER_ID] = int(created["id"])    # 写回共享状态


@when(parsers.parse('将该用户邮箱更新为 "{email}"'))
def _update_email(user_service, scenario_context, email):  # 参数名与占位名一致
    user_service.update_email(scenario_context[_FLOW_USER_ID], email)
```

新写/新建 steps 模块后**必须**在 `tests/bdd/conftest.py` 加 star-import 收编：

```python
# tests/bdd/conftest.py —— steps 收编 + scenario_context 唯一收口
from pytest_bdd import given

from steps.common.data_steps import *   # noqa: F401
from steps.common.db_steps import *     # noqa: F401
from steps.api.auth_steps import *      # noqa: F401
from steps.api.user_steps import *      # noqa: F401
from steps.ui.auth_steps import *       # noqa: F401


@given("已用超管建立会话登录")
def _admin_session_login(session_auth):   # 通用步骤也可直写 conftest（fixture 可见性就近）
    pass


@pytest.fixture
def scenario_context() -> dict:
    """单 Scenario 共享 dict，每场景独立一份、隔离互不污染。"""
    return {}
```

## runner 写法（绑定 + 形态自报）

runner 模块只做两件事：`scenarios()` 绑定 feature + pytestmark 自报形态与 allure 标签。

```python
# tests/bdd/scenario/test_user_lifecycle.py —— 接口驱动 runner（api + scenario）
import allure
import pytest
from pytest_bdd import scenarios

# 项目 allure 常量（若有，如 constants/allure.py），按项目实际路径/常量名替换
from constants.allure import EPIC_XXX, FEATURE_XXX, TAG_DOMAIN_XXX

scenarios("../features/user_lifecycle.feature")   # ← 与 feature 同名 1:1

pytestmark = [
    pytest.mark.api,
    pytest.mark.scenario,
    allure.epic(EPIC_XXX),
    allure.feature(FEATURE_XXX),
    allure.tag(TAG_DOMAIN_XXX),   # ← 宏观业务域常量，非 Controller 名 / 非 "Flow"
]
# e2e runner（tests/bdd/e2e/test_*.py）形态标换 pytest.mark.ui + pytest.mark.e2e
```

**禁止**（薄胶水红线）：
- ❌ step 里手搓 HTTP / 拼 Request（必须走 service/ao 或 pages/ PO）。
- ❌ step 里写业务规则 / 重复 service 逻辑。
- ❌ step 里 `if response.code == 0` 判定（判定归 service/test）。

## 跨步骤状态：scenario_context + 模块级常量键

- `scenario_context`（function 级 BDD 上下文 fixture）：单个 Scenario 内共享 dict，每场景独立一份、隔离互不污染。**唯一收口在 `tests/bdd/conftest.py`**（收编旧布局多处重复定义；项目 pytest 包已提供同名 plugin fixture 的以包为准，agent 运行时 Grep 确认 fixture 名与来源）。
- step 之间**禁**靠返回值传状态，统一读写 `scenario_context[<模块级常量>]`。pytest-bdd 官方也有 `@given(..., target_fixture="x")` 把返回值注入为 fixture 的机制——适合「单步产出给紧邻步骤用」；跨多步读写共享状态仍统一 scenario_context（可变 dict 直观、不用管 fixture 链），两种风格不混用。
- session 级共享（如登录令牌）仍走项目登录 fixture（如有 `session_auth`，由根 conftest 管，session 级单例）。

## 多角色切换

项目当前若用单一超管会话（项目登录 fixture，如有 `session_auth`）。若需要多角色：
- **不要**在 step 里手写登录污染共享客户端。
- 用项目独立鉴权方式（若有，如 `isolated_auth_service` 独立客户端 + 本地上下文，或新加一个 `with_user(role)` 风格 fixture，`with` 块结束自动还原）。

## 断言：业务终态

- 流程测试断**多步后的业务终态**（用户状态==0、邮箱已更新、删除后不可查），不是单响应 success。
- 前置 / Given / When 里走 service（隐式信任其硬断言）；终态 Then 里可直调 ao 查状态 + 项目断言工具软断言（如有 `check_*`）。断言纪律详见 [assertion-rules.md](../pytest-api-autotest/references/assertion-rules.md)。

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
- **多环境**：账号从选中环境的账号池取（`account("role")`），feature / steps 禁写死地址、账号、租户；场景依赖环境能力（短信 / 审批流 / 写操作）时挂 `@pytest.mark.requires("能力名")`，缺能力自动 skip；完整机制见 [environment-config.md](../pytest-api-autotest/references/environment-config.md)。
- 破坏性负向场景（如故意制造脏数据）**不要**在 BDD 里跑——BDD 只跑「业务应成功」的正向链路（负向越权归 `api/` 的 pytest 编排，见「适用边界」）。

## 坑清单

- **适用边界没过**：越权 / 断言密集 / 数据驱动硬塞 BDD → feature 成摆设、steps 膨胀（先判定该不该 BDD）。
- **命名铁律**：runner 与 feature 不同名 / 绑定相对路径错层 → 场景绑不上 / Allure Feature 错。
- **step 文本 byte 一致**（默认 string parser 是 `==` 全等，含标点/引号/空格）；参数化步骤必须用 `parsers.parse`，占位名与函数参数名一致。
- **新建 steps 模块忘了在 bdd/conftest star-import** → 场景报 `StepDefinitionNotFoundError`（收编机制见「收集与解析机制」）。
- **steps 模块定义 `__all__`** → star-import 被截断，注入的 step fixture（`pytestbdd_stepdef_*` 名）导不出去 → 全域找不到 step。
- **同一步骤文本多处定义** → conftest star-import 后按 import 顺序静默覆盖（后者胜），先查 `bdd/steps/` 既有定义再写。
- **markers 未注册** → `PytestUnknownMarkWarning` 刷屏（tag 自动变 mark，五件套 + `requires` 全注册，样板见 structure-rules「三」）。
- **addopts 漏配 `-m "not e2e"`** → 常规跑会拉进页面级真 e2e（依赖完整前后端栈，CI 红一片）。
- **两个同层级目录同名模块无 `__init__.py`** → pytest 模块名冲突（import file mismatch）。
- **禁**靠 step 返回值跨多步传状态 → 用 `scenario_context`（收口 bdd/conftest，历史项目以项目包实际为准）。
- 项目登录 fixture 是 session 单例，**禁**在 step 里重复登录污染共享令牌。

## Checklist

- [ ] **先过「适用边界」**：这条场景有业务叙事、PM 会想读吗？是 → BDD（`tests/bdd/`）；越权/断言密集/数据驱动 → pytest 编排（`feature_*/api/` 手挂 scenario 标）。
- [ ] 放对位置：BDD 全进 `tests/bdd/`（features 唯一池，feature 内无 scenario/ 子目录；历史项目遵循现有布局）。
- [ ] `features/<流程>.feature` ↔ runner `test_<流程>.py` 同名 1:1；steps 按「层级 × 业务域」放 `steps/{common,api,ui}/`。
- [ ] 新建/改动 steps 模块后在 `bdd/conftest.py` 补 star-import；markers 五件套 + `requires` 全注册 + addopts `-m "not e2e"`（样板见 structure-rules「三」）。
- [ ] runner pytestmark 自报形态（scenario=api+scenario，e2e=ui+e2e）+ allure 标签；`__init__.py` 齐全。
- [ ] feature 顶部 `@scenario`，核心场景 `@smoke`；Feature 3 段式；步骤中文业务语言；形态标签不进剧本。
- [ ] step 薄胶水：只 scenario_context→service/ao（或 pages/ PO）→写回；无业务逻辑 / 无裸 HTTP / 无手搓 Request。
- [ ] 跨步骤状态走 `scenario_context` + 模块级常量键，不靠返回值。
- [ ] 终态断言查业务状态；前置走 service 隐式信任。
- [ ] 场景带规范需求 ID 注释（`# ORDER-003-AC5`）；需要按需求过滤时加下划线 tag（`@ORDER_003_AC5`），不做裸 `AC5` / 过程语言。
- [ ] Epic/Feature/Tag 走项目 allure 常量（非硬编码、非 Controller 名）；severity 由 conftest 按 `@smoke` marker 映射或手标。
- [ ] 场景依赖环境能力（短信 / 审批流 / 写操作）时挂 `requires` 标记；账号走 `account("role")`，不写死地址 / 账号 / 租户。
- [ ] `pytest --collect-only -q` 能收集到场景；`-m smoke` / `-m e2e` 过滤符合预期。

## 与其它 skill 的分工

全部 skill 与 reference 的分工见 `autotest:pytest-api-autotest` 的全插件路由表（唯一路由中心，本 skill 不另维护）。
