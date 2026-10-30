# step 定义机制（given / when / then / step）

> 蒸馏自 pytest-bdd 源码（steps.py / scenario.py）。核心心智模型：**step 定义就是 pytest fixture**——`@given/@when/@then` 把函数注册成 fixture，场景执行时按步骤文本找到它注入调用。

## 本质与可见性

- step fixture 注册进**定义模块 globals**（`pytestbdd_stepdef_*` 名，注入机制见 [scenario-binding.md](scenario-binding.md)「收集前提」）；可见性规则照常生效：定义模块 → 所在目录 conftest → 上级 conftest → 插件。
- 同一步骤文本多处定义时，按 fixture 作用域**就近覆盖**（子目录 conftest 的 step 覆盖上层同名同文本 step）。
- 团队落点：steps 全部进 `tests/bdd/steps/` 按「层级 × 业务域」两维组织（`common/` 形态无关、`api/` 走 AO/Service、`ui/` 走 pages/ PO），经 `tests/bdd/conftest.py` star-import 对 `bdd/` 子树全场景可见；**同一步骤文本全域只定义一次**——收编后跨模块同文本按 import 顺序静默覆盖。

## 四个装饰器

- `@given` / `@when` / `@then`：限定类型，feature 里 `And`/`But`/`*` 跟随的类型也按此匹配。
- `@step`（通用）：不限定类型，三种关键字都能触发——同一步骤文本在不同场景里有时是前置有时是验证时用。
- **叠装饰器 = 别名**：同一函数多个名字，各自独立触发：
  ```python
  @given("已有预算")
  @given("预算已存在")
  def _budget_exists(budget_service):
      budget_service.create()
  ```

## 参数解析：四种 parser 选型

| parser | 匹配方式 | 参数提取 | 类型转换 | 适用 |
| --- | --- | --- | --- | --- |
| **string**（默认） | `==` 全等 | 无 | — | 固定文本步骤（绝大多数） |
| `parsers.parse('"{name}"')` | `{name}` 占位模板 | 占位名→参数名（必须一致） | `{n:d}` 内置 int/float 等；自定义类型传 `extra_types={"Code": str}` | 带 1~2 个参数的步骤（团队默认） |
| `parsers.cfparse` | parse 超集 | 同上 + **基数**：`{tags:Type+}`(1..N) / `{tags:Type*}`(0..N) / `{tag:Type?}`(0..1)，结果为 list | 自动派生基数转换器 | 参数是列表/可选的步骤 |
| `parsers.re(r'(?P<id>\d+)')` | 正则 fullmatch | named groups → 参数 | 只能靠 `converters` | 文本结构复杂、parse 表达不了的 |

- **converters**（所有 parser 通用）：parser 提取后二次加工——`converters={"id": int, "val": empty_to_none}`。Examples 空单元格转 `None`、字符串转枚举都靠它。
- 自定义 parser：继承 `parsers.StepParser` 实现 `is_matching` / `parse_arguments` 两个方法即可（罕见需求）。
- 匹配失败的报错形态：找不到能解析该步骤文本的 step → `StepDefinitionNotFoundError`（含 feature 文件与行号）；**同一文本被多个 parser 匹配** → 取作用域最近的那个，别造歧义模板。

## target_fixture：把步骤返回值暴露为 fixture

- `@given(..., target_fixture="x")` / `@when(...)` / `@then(...)` 均可：步骤返回值注入为 fixture `x`，后续步骤按名依赖，且**仅在该场景内生效**（覆盖同名普通 fixture）。
- 官方范式：`given` 造实体、`when` 造动作结果、`then` 消费断言——fixture 链依赖注入，无全局 context。
- **与团队约定的分工**：单步产出给紧邻步骤用（如 `when` 的响应给 `then` 断）→ 可用 target_fixture；跨多步共享读写 → 统一 `scenario_context`（可变 dict，多步读写直观、不必设计 fixture 链）。两种风格**不混用**于同一状态。

## 复用既有 fixture 作 step（空壳 step）

普通 pytest fixture 无需改造成步骤——写个空壳 step 声明依赖即可让它被场景触发：

```python
@pytest.fixture(scope="session")
def admin_session(): ...          # 单测时代就在用的 fixture

@given("已用超管建立会话登录")
def _admin_logged_in(admin_session):   # 函数体空——只负责触发 fixture 求值
    pass
```

fixture 在同 scope 内**只求值一次并缓存**（pytest 本义）——session 级登录不会每场景重复跑。

## conftest 共享 step

step 是 fixture → 直接写在 conftest.py 里即对该目录下所有场景可见，测试文件里零定义。适合登录、造基础数据等通用步骤。新布局里 `tests/bdd/conftest.py` 同时承担 steps 模块收编 import（`from steps.api.auth_steps import *`，见 [structure-rules.md](../../pytest-api-autotest/references/structure-rules.md)「三」conftest 分层）——直写通用步骤与收编 import 共存；conftest 里的 step 也占名字空间，文本起业务语义名防撞。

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

`stacklevel` 告诉装饰器注入到调用者的调用者模块（工厂函数场景防注入错层）。配 pytest-factoryboy 自动 fixture 时尤其实用。

## 内置默认 step

`given/when/then` 各内置一条 `trace` 步骤（`Given trace` → `pytest.set_trace()` 进 pdb 调试）——排障时在 feature 里临时插一行即可断点。

## 团队红线（回顾）

step 是薄胶水：取 `scenario_context` → 调 `service/ao` → 写回。禁手搓 HTTP/Request、禁写业务规则、禁判响应码（判定归 service/test）。上述机制（parser/target_fixture/共享 step）都不改变这条红线。
