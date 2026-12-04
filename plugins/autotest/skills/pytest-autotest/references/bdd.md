# 流程剧本（BDD）视图

用 pytest-bdd（Gherkin）写多步骤多状态的业务流程测试：创建、更新、切换、删除等流程，以及审批流与全生命周期。与单接口用例同用一个 AO 工程底座（service / 账号池 / marker / 断言层），单接口的正/负/边界不进 BDD。

## 适用边界：先判定 BDD 还是 pytest 编排

Gherkin 只服务非技术人员可读的验收标准，有业务叙事的正向主流程才值得 BDD。

| 场景类型 | 形式 | 理由 |
| --- | --- | --- |
| 正向治理主流程（有业务故事线、AC 是 Given-When-Then） | BDD | 步骤是业务语言（「转移所有权」非「调接口」），非技术人员可读 |
| 负向越权矩阵（N 种角色调同一接口断言 403/越权） | pytest 编排 | `parametrize` 几行搞定，BDD 每角色一条 Outline 更啰嗦 |
| 断言密集型（级联删除查多实体 DB 状态与关联行数） | pytest 编排 | Gherkin 表达不了断言细节，全塞 Then 则 feature 成摆设 |
| 数据驱动（同流程跑 N 组参数） | pytest 编排 | `parametrize` 更灵活，Outline 只适合 2~3 组可读示例 |
| 保护不变式（如「始终至少一名管理员」贯穿多步） | 看主线 | 主线是正向主流程则作为其中一个 Then，纯验不变式无叙事则 pytest |

- 讲得出业务故事且 PM 会想读：进 `tests/bdd/`。
- 讲不出：pytest 编排归 `feature_*/api/`，流程场景另手挂 `pytest.mark.scenario`。
- 与单接口用例分界：单接口是 pytest 函数、单请求、断言单响应字段；BDD 是剧本加 runner，跨步骤靠 `scenario_context` 共享状态，断言多步后的业务终态。

## 目录与命名（bdd/ 唯一大本营）

改 tests/ 目录镜像、marker 五件套或 conftest 分层时，读 [structure-rules.md](structure-rules.md)「三」。

BDD 全部进 `tests/bdd/`：

- `features/` 唯一 Gherkin 池：剧本按业务流程命名 `<域>_<流程>.feature`。
- 剧本不分 api/ui 形态（形态只体现在 runner 与 steps）。
- `steps/` 共享步骤库：按「层级 × 业务域」两维组织，step 薄胶水、全项目流程复用。
  - `common/` 放数据与 DB 等形态无关步骤，`api/` 走 AO 或 Service，`ui/` 走 pages 目录的 PO。
- `scenario/` 接口驱动 runner：`test_<流程>.py` 与 feature 同名 1:1 绑定，pytestmark 为 api + scenario。
- `e2e/` 页面驱动 runner：从 UI 出发依赖完整前后端栈，pytestmark 为 ui + e2e。
- 默认 `-m "not e2e"` 屏蔽 e2e（addopts 样板见 structure-rules「三」）。
- `bdd/conftest.py`：收编 steps 并收口 `scenario_context`。

历史项目已有别的叫法或布局（`tests/flow/`、feature 内 `scenario/` 子目录、`step_defs/` 免前缀模式、`flow_context`）则遵循项目现状：先看项目已有 BDD 产物的目录与命名再动手，不把旧项目硬迁新约。新工程一律 bdd/ 大本营。维护历史 `step_defs/` 免前缀模式时读 [bdd-mechanics.md](bdd-mechanics.md)。

### 绑定命名铁律（runner 与 feature 同名 1:1）

```text
tests/bdd/features/<流程>.feature             ← Gherkin 剧本
tests/bdd/scenario/test_<流程>.py             ← runner（test_ 前缀，pytest 默认收集）
scenarios("../features/<流程>.feature")        ← runner 模块顶部绑定（相对 runner 文件，e2e/ 同理）
```

- runner 文件带 `test_` 前缀：新结构 runner 即测试模块，无需 `python_files` 扩展。
- 一个 feature 的剧本组合多个域的 steps，不随 feature 1:1。
- 同一步骤文本全域只定义一次，跨模块同文本经 conftest 收编会静默覆盖。
- 各目录放 `__init__.py` 包化。

## 收编与标记（团队约定）

- steps 模块经 `tests/bdd/conftest.py` star-import 收编进 `bdd/` 子树可见域；新建或改动 steps 模块后同步在 conftest 加 import，漏了场景报 `StepDefinitionNotFoundError`。
- steps 模块禁定义 `__all__`，star-import 被截断后注入名导不出去。
- 剧本顶部 `@scenario` / `@smoke` tag 自动变 pytest mark，steps 与 runner 不必再手挂这两个 mark；形态标（api/ui/e2e）走 runner 的 pytestmark，不进剧本。
- `@smoke` 到 Allure severity 的映射走 conftest 的 `pytest_collection_modifyitems`，用 `get_closest_marker("smoke")` 判定，比 nodeid 字符串匹配稳。
- 写带参 step 或选 parser、写 conftest hook 或接 CI 报告、场景没收集或绑不上时，读 [bdd-mechanics.md](bdd-mechanics.md) 与 [hooks-and-reporting.md](hooks-and-reporting.md)。

reference 按节点按需展开，不整包预读：只改 steps 不读 hooks-and-reporting，只跑 scenario 不读 e2e。

## feature 文件写法（4 要素）

```gherkin
@scenario
Feature: 用户全生命周期管理           ← 顶部 @scenario 标签 + Feature 3 段式（作为…我希望…以便…）
  作为系统管理员
  我希望依次执行创建、更新邮箱、禁用、删除
  以便验证用户管理接口的完整业务流程

  @smoke                              ← @smoke 标签 → conftest 映射 Allure severity CRITICAL
  Scenario: 创建用户后更新邮箱、禁用并删除
    Given 已用超管建立会话登录
    When 创建一个新用户
    Then 返回的用户编码与 ID 均非空
    When 将该用户邮箱更新为 "flow_user@example.com"   ← 参数用 "{email}" 占位
    Then 用户详情的邮箱应为 "flow_user@example.com"
```

- 步骤用中文业务语言（「创建用户」非「调用 create 接口」），关键字 Given/When/Then 默认英文。
- 全文中文时加 `# language: zh-CN` 头。
- 形态标签（api/ui/e2e）不进剧本，由 runner 的 pytestmark 自报。
- 写或改 feature 语法时读本节下方「Gherkin 语法能力地图」，Outline、多语言、已移除特性在内。

## Gherkin 语法能力地图

pytest-bdd 实现的是 Gherkin 官方规范的子集加若干扩展，写 feature 前按这张能力地图对齐，别按 Cucumber 全集想象。

### 结构元素

- 一文件一 Feature（硬约束，多 Feature 报错）。
- Feature 标题加 3 段式描述（作为…我希望…以便…），团队约定。
- Background 只允许 Given 步骤（When/Then 是动作与验证，放 Background 官方禁止）。
  - 团队落点：`Given 已用超管建立会话登录` 这类每场景都要的前置提进 Background，免得每个 Scenario 重复写。
- Scenario 与 Example 是别名，功能一致（Rule 下常用 `Example:`）。
- Rule 是 Feature 内的场景分组，其 tag 自动下传组内场景与示例表（团队不用，见文末速览）。

### 步骤关键字

- `Given`/`When`/`Then` 的 step 定义按类型匹配，`And`/`But`/`*` 跟随前一步类型（`But` 无否定语义）。

### Scenario Outline（参数化场景）

- `<var>` 模板只在 Scenario Outline 内解析，普通 Scenario 里是字面文本。
- 每行 Examples 生成一个参数化用例（底层即 pytest parametrize，id 为各列值拼接）。
- 参数可嵌进 Docstring 与 Datatable，表内/文档字符串内同样替换，复杂配置类场景不用拼字符串。
- 空单元格默认是 `""`，要 `None` 得在 step 定义配 converters（见 [bdd-mechanics.md](bdd-mechanics.md)「parser 选型与参数解析」）。
- 多 Examples 表可各自打 tag，按 tag 过滤时只跑对应表（tag→mark 机制）。
- 已移除（6.0 起，别写）：Feature 级 Examples、竖排 Example 表、Outline 与 pytest `parametrize` 组合。

### Datatable（步骤数据表）

步骤下方缩进表格，step 函数加 `datatable` 参数即得 `list[list[str]]`（含表头行，自己切）：

```gherkin
Given 以下用户已存在:
    | username | email             |
    | alice    | alice@example.com |
```

```python
@given("以下用户已存在:")
def _users_exist(datatable, user_service):
    header, *rows = datatable          # 首行当表头
    for row in rows:
        user_service.create(username=row[0], email=row[1])
```

- 步骤没有挂表却声明 `datatable` 参数 → 执行时报错。

### Docstring（步骤多行文本）

`"""` 包裹的多行文本，`docstring` 参数得一整条字符串（`\n` 连接，前导缩进剥离），适合放 JSON/配置原文：

```gherkin
Then 创建请求的载荷应为:
    """
    {"username": "alice", "gender": 1}
    """
```

- 同样：无 docstring 却声明参数 → 报错。

### tag（→ pytest mark）

- Feature/Rule/Scenario/Examples 表四个层级可打 tag，`@` 自动剥掉，tag 名即 pytest mark 名。
- 过滤即标准 pytest 表达式：`pytest -m "scenario and smoke"`、`-m "not slow"`。
- tag 名必须是合法 Python 标识符（字母/下划线开头），否则 mark 挂不上。
- `--strict-markers` 模式下所有 tag 都要在 pytest 配置 `markers` 注册（团队默认注册 `scenario`/`smoke`）。
- tag→mark 的转换可被 `pytest_bdd_apply_tag` hook 接管（如 `@todo` → skip，见 [hooks-and-reporting.md](hooks-and-reporting.md)）。

### 多语言（`# language:`）

feature 首行 `# language: zh-CN` 后可用中文关键字（假如/当/那么/场景/功能/背景等）。团队默认英文关键字加中文步骤文本，给非技术读者看全中文剧本时才开。

### 注释

`#` 开头行是注释（`# language:` 头是特例）。

- 需求追踪：场景上方注释行写规范 ID `# ORDER-003-AC5`（canonical，grep 直接命中），按需求过滤另加合法 tag `@ORDER_003_AC5`（tag 不能含 `-`/`.`）。注释是追溯锚，tag 是过滤手段，两者并存。

### 团队使用边界速览

- 常用：Background、Outline（2~3 组示例）、tag、`And`/`But`。
- 慎用：多 Examples 表（确有正负分组需求才用）、Datatable/Docstring（步骤参数超过 2 个时先考虑拆 step）。
- 不用：Rule（feature 粒度已够分组）、`*` 星号（And 足够）、全中文关键字（与团队存量风格不一致）。

## steps 写法（薄胶水原则）

steps 模块放 `tests/bdd/steps/<层级>/<域>_steps.py`，只定义步骤不绑剧本。每个 step 取 `scenario_context`，调 service 或 ao（页面场景走 pages 目录的 PO），结果写回 `scenario_context`。

```python
# tests/bdd/steps/api/user_steps.py
from pytest_bdd import given, parsers, when

_FLOW_USER_ID = "flow_user_id"   # scenario_context 键（模块级常量，禁魔法字符串）


@given("已创建一个活跃用户")
def _create_active_user(user_service, scenario_context):
    created = user_service.create()
    scenario_context[_FLOW_USER_ID] = int(created["id"])    # 写回共享状态


@when(parsers.parse('将该用户邮箱更新为 "{email}"'))
def _update_email(user_service, scenario_context, email):    # 参数名与占位名一致
    user_service.update_email(scenario_context[_FLOW_USER_ID], email)
```

薄胶水红线：

- 禁 step 里手搓 HTTP 或拼 Request，必须走 service/ao 或 pages/ PO。
- 禁 step 里写业务规则或重复 service 逻辑。
- 禁 step 里 `if response.code == 0` 判定，判定归 service/test。

`tests/bdd/conftest.py` 收编 steps 并收口 `scenario_context`（star-import 列表从简示意，全量按域补齐）：

```python
# tests/bdd/conftest.py —— steps 收编 + scenario_context 唯一收口
from steps.common.data_steps import *   # noqa: F401
from steps.api.user_steps import *      # noqa: F401


@pytest.fixture
def scenario_context() -> dict:
    """单 Scenario 共享 dict，每场景独立一份、隔离互不污染。"""
    return {}
```

## runner 写法（绑定 + 形态自报）

runner 模块只做两件事：`scenarios()` 绑定 feature + pytestmark 自报形态与 allure 标签。

```python
# tests/bdd/scenario/test_user_lifecycle.py —— 接口驱动 runner（api + scenario）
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

## 跨步骤状态：scenario_context + 模块级常量键

- `scenario_context` 是 function 级 BDD 上下文 fixture，单个 Scenario 内共享一份，唯一收口在 `tests/bdd/conftest.py`。
- 项目 pytest 包已提供同名 plugin fixture 的以包为准，agent 运行时 Grep 确认 fixture 名与来源。
- step 之间禁靠返回值传状态，统一读写 `scenario_context[<模块级常量>]`。
- pytest-bdd 的 `@given(..., target_fixture="x")` 只用于单步产出给紧邻步骤用；跨多步共享读写统一 `scenario_context`，两种风格不混用。
- session 级共享（如登录令牌）走项目登录 fixture（如 `session_auth`，根 conftest 管，session 级单例）。

## 多角色切换

项目若用单一超管会话，需要多角色时：

- 禁在 step 里手写登录污染共享客户端。
- 用项目独立鉴权方式（若有），不手写登录。
- 例：`isolated_auth_service` 独立客户端加本地上下文，或 `with_user(role)` 风格 fixture（`with` 块结束自动还原）。

## 断言：业务终态

- 流程测试断多步后的业务终态（用户状态==0、邮箱已更新、删除后不可查），不是单响应 success。
- 前置与 Given/When 里走 service（隐式信任其硬断言）。
- 终态 Then 里可直调 ao 查状态，加项目断言工具软断言（如有 `check_*`）。
- 断言纪律见 [assertion-rules.md](assertion-rules.md)。

## 前置数据与清理

- 业务数据流程内 `service.create()` 自建，流程末步删除，样例以禁用、删除收尾。
- 项目若无预算/组织/审批流预置数据体系，用 `.env` 超管经项目登录 fixture（如有 `session_auth`）登录即可。
- 多环境账号从选中环境的账号池取（`account("role")`），feature 与 steps 禁写死地址、账号、租户。
- 场景依赖环境能力（短信/审批流/写操作）时挂 `@pytest.mark.requires("能力名")`，缺能力自动 skip。
- 环境机制见 [environment-config.md](environment-config.md)。
- 破坏性负向场景（故意制造脏数据）禁在 BDD 里跑，只跑业务应成功的正向链路，负向越权归 `api/` 的 pytest 编排。

## 坑清单

- 适用边界没过：越权、断言密集、数据驱动硬塞 BDD，feature 成摆设、steps 膨胀。
- 命名铁律破：runner 与 feature 不同名或绑定相对路径错层，场景绑不上、Allure Feature 错。
- step 文本要 byte 一致：默认 string parser 是 `==` 全等，含标点、引号、空格。
- 参数化步骤必须用 `parsers.parse`，占位名与函数参数名一致。
- markers 未注册会刷 `PytestUnknownMarkWarning`，五件套加 `requires` 全注册。
- addopts 漏配 `-m "not e2e"`：常规跑拉进页面级真 e2e，依赖完整前后端栈，CI 红一片。
- 同层级目录同名模块无 `__init__.py`：pytest 模块名冲突（import file mismatch）。

## Checklist

- [ ] `pytest --collect-only -q` 能收集到场景。
- [ ] `-m smoke` / `-m e2e` 过滤符合预期。
