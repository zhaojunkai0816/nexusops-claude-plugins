# BDD 绑定与 step 机制

场景怎么绑定成测试、feature 文件去哪找、step 怎么定义与解析、缺的代码怎么生成。绑定不上、场景没跑或写带参 step 时读。

## 两种绑定方式

| 方式 | 写法 | 何时用 |
| --- | --- | --- |
| `@scenario` 手动 | `@scenario("x.feature", "场景名")` 装饰 test 函数 | 要自定义测试函数名/加文档/单独 skip 的少数场景 |
| `scenarios()` 批量 | 模块顶部 `scenarios("../features/x.feature")` | 团队默认，一个 runner 模块绑一个 feature 文件 |

- `scenarios()` 把找到的每个场景注入调用模块，生成 `test_<场景名转合法标识>` 函数，调用模块即 runner（`tests/bdd/scenario|e2e/test_*.py`），天然被 pytest 收集。
- 参数可以是文件或目录（递归绑定目录下全部 feature）。
- 团队不用目录绑定：命名铁律要求 runner 与 feature 1:1 可追溯，读别人代码会遇到。
- 手动优先：先写 `@scenario` 再调 `scenarios()`，已手动绑定的场景不会被批量重复绑定。
- 手动绑定不要与 pytest `parametrize` 组合做参数化，参数化场景走 Scenario Outline（官方已拒绝 outline+parametrize 组合的写法）。

## 收集前提（runner 默认收集，steps 经 conftest 收编）

- 新结构 runner 即测试模块（`tests/bdd/scenario/`、`tests/bdd/e2e/` 下 `test_*.py`），pytest 默认收集，无需 `python_files` 扩展。
- `steps/` 模块无 test 函数、不收集：step fixture 注册在定义模块 globals，必须经 `tests/bdd/conftest.py` star-import 进 conftest globals 才对 `bdd/` 子树全场景可见。
  - 机制：`@given` 等装饰器把 fixture 以 `pytestbdd_stepdef_*` 名注入定义模块。
  - 新建 steps 模块必须同步在 conftest 加 import（`from steps.api.auth_steps import *`），漏了场景报 `StepDefinitionNotFoundError`。
- star-import 能收编的前提：注入名非下划线开头且 steps 模块不定义 `__all__`（定义了会截断 star-import，注入名导不出去）。
- 历史 step_defs 免前缀模式（step_defs 含绑定与定义一体，pytest 不默认收集）配 `python_files = ["test_*.py", "*/step_defs/*.py"]`（pattern 含分隔符按全路径匹配，pytest `fnmatch_ex` 语义）。维护存量项目时保留，新工程不用。
- 各目录放 `__init__.py`（包化，同 [structure-rules.md](structure-rules.md)「三」）：防同层级目录同名模块冲突 + steps 作为包被 import。
- 自查：`pytest --collect-only -q` 应列出场景名，没列出 = 绑定/收集断了（见文末排障）。

## feature 文件路径解析（三层，就近覆盖）

1. 默认相对 runner 模块所在目录：`scenarios("../features/x.feature")`（团队默认写法，`scenario/` 与 `e2e/` 两层 runner 都指向同一 `bdd/features/` 池）。
2. ini 全局：`bdd_features_base_dir = tests/bdd/features`（相对 pytest rootdir），runner 里可写 `scenarios("x.feature")` 免 `../`。团队默认仍用相对路径（不依赖 rootdir 位置，runner 目录挪动不破）。
3. 单场景覆盖：`@scenario("x.feature", "名", features_base_dir="./local-features/")`，个别场景的 feature 放特殊位置时。

省重复路径的惯用法（手动绑定多场景时）：`scenario = partial(pytest_bdd.scenario, "/path/to/x.feature")`，之后每个绑定只写场景名。

## 代码生成（三件工具）

- `pytest-bdd generate <feature 文件...> > tests/bdd/scenario/test_<流程>.py`：从 feature 生成全套骨架（场景绑定加全部 step 空定义）打印到 stdout，重定向落盘。
  - 新写一个 feature 后先跑它：绑定留在 runner，生成的 step 空定义按「层级 × 业务域」挪进 `steps/` 对应模块再填实现。
  - generate 产物是绑定与步骤一体的旧形态，人工分拣一次即可。
  - 比手敲 step 文本快且不会打错字，步骤文本 byte 一致性的坑直接消掉。
- `pytest --generate-missing --feature <目录> <测试目录>`：增量生成，只列没绑定到测试的场景与没定义的 step，给出可直接粘贴的代码，顺带校验 feature 语法与步骤顺序错误（Given/When/Then 排错会报）。
  - 存量 feature 加了新场景后跑它补齐。
- `pytest-bdd migrate <path>`：老写法迁移到新写法，历史项目从 4.x/5.x 升上来时用，团队新项目不需要。

## step 定义机制

核心心智模型：step 定义就是 pytest fixture，`@given/@when/@then` 把函数注册成 fixture，场景执行时按步骤文本找到它注入调用。

- step fixture 注册进定义模块 globals（`pytestbdd_stepdef_*` 名，注入机制见「收集前提」）。
- 可见性规则照常生效：定义模块 → 所在目录 conftest → 上级 conftest → 插件。
- 同一步骤文本多处定义时按 fixture 作用域就近覆盖（子目录 conftest 的 step 覆盖上层同名同文本 step）。

四个装饰器：

- `@given` / `@when` / `@then`：限定类型，feature 里 `And`/`But`/`*` 跟随的类型也按此匹配。
- `@step`（通用）：不限定类型，三种关键字都能触发，同一步骤文本在不同场景里有时是前置有时是验证时用。
- 叠装饰器 = 别名，同一函数多个名字，各自独立触发：

```python
@given("已有预算")
@given("预算已存在")
def _budget_exists(budget_service):
    budget_service.create()
```

## parser 选型与参数解析

- string（默认）：`==` 全等匹配固定文本，绝大多数步骤用它，标点/引号/空格逐字一致。
- `parsers.parse('"{name}"')`：占位模板提取参数，占位名必须与函数参数名一致，团队默认给带 1~2 个参数的步骤用。
- `parsers.cfparse`：parse 超集，参数是列表或可选时用（`{tags:Type+}` 1..N、`{tags:Type*}` 0..N、`{tag:Type?}` 0..1，结果为 list）。
- `parsers.re(r'(?P<id>\d+)')`：正则 fullmatch，named groups 作参数名，文本结构 parse 表达不了时用。
- converters（所有 parser 通用）：parser 提取后二次加工，如 `converters={"id": int, "val": empty_to_none}`，Examples 空单元格转 `None`、字符串转枚举都靠它。
- 同一文本被多个 parser 匹配 → 取作用域最近的那个，别造歧义模板。
- 匹配失败报 `StepDefinitionNotFoundError`（含 feature 文件与行号）。

## target_fixture：把步骤返回值暴露为 fixture

- `@given(..., target_fixture="x")` 把步骤返回值注入为 fixture `x`，后续步骤按名依赖，仅在该场景内生效（覆盖同名普通 fixture）。
- 官方范式是 given 造实体、when 造动作结果、then 消费断言，全程 fixture 链无全局 context。
- 与团队约定的分工：单步产出给紧邻步骤用（如 when 的响应给 then 断）可用 target_fixture，跨多步共享读写统一 `scenario_context`，两种风格不混用于同一状态。

## 复用既有 fixture 作 step（空壳 step）

普通 pytest fixture 无需改造成步骤，写个空壳 step 声明依赖即可让它被场景触发：

```python
@pytest.fixture(scope="session")
def admin_session(): ...          # 单测时代就在用的 fixture

@given("已用超管建立会话登录")
def _admin_logged_in(admin_session):   # 函数体空——只负责触发 fixture 求值
    pass
```

session 级 fixture 只求值一次并缓存，登录不会每场景重复跑。

## conftest 共享 step

step 是 fixture，直接写在 conftest.py 里即对该目录下所有场景可见，测试文件里零定义，适合登录、造基础数据等通用步骤。新布局里 `tests/bdd/conftest.py` 同时承担 steps 模块收编 import（`from steps.api.auth_steps import *`，见 [structure-rules.md](structure-rules.md)「三」conftest 分层），直写通用步骤与收编 import 共存。conftest 里的 step 也占名字空间，文本起业务语义名防撞。

## 程序化生成 step（批量）

给模型字段批量造步骤时，用工厂函数 + `stacklevel` 参数把生成的 step 注入正确的模块：

```python
def generate_user_steps(fixture_name="user", stacklevel=1):
    stacklevel += 1
    @given(f"已有用户 {fixture_name}", target_fixture=fixture_name, stacklevel=stacklevel)
    def _(request):
        return request.getfixturevalue(fixture_name)

generate_user_steps("user")
generate_user_steps("second_user")
```

`stacklevel` 告诉装饰器注入到调用者的调用者模块（工厂函数场景防注入错层），配 pytest-factoryboy 自动 fixture 时尤其实用。

## 内置默认 step

`given/when/then` 各内置一条 `trace` 步骤（`Given trace` → `pytest.set_trace()` 进 pdb 调试），排障时在 feature 里临时插一行即可断点。

## 排障：场景没被执行

按顺序查：

1. `pytest --collect-only -q` 里有没有场景名？没有 →
   - runner 文件不在收集范围（`test_*.py` 前缀掉了，历史 step_defs 项目查 `*/step_defs/*.py` 配置）。
   - `scenarios()` 的相对路径不对（相对 runner 文件算，`../features/` 是不是指错了层）。
   - 场景名与 feature 里 `Scenario:` 后的文本不一致（手动绑定时）。
2. 收集到了但报 `StepDefinitionNotFoundError` →
   - 步骤文本与 step 定义不一致（string parser 是 `==` 全等，标点/空格/引号逐字对）。
   - 定义它的 steps 模块没进 `bdd/conftest.py` star-import（新工程最常见）。
   - 同文本步骤在别的 steps 模块重复定义，收编时被覆盖。
3. 收集报 import error → 同层级目录同名模块冲突（补 `__init__.py`）。
