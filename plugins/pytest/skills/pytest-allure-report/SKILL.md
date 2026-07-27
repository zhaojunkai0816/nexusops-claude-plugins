---
name: pytest-allure-report
description: Allure 报告操作指南——加装饰器、写 Epic/Feature/Story、参数化 title 占位符、拆 step、attach 报文、生成与查看报告、配置分层标签。当用户要「加 allure 装饰器/写 epic feature story/参数化标题/拆 step/attach 报文/生成查看报告」时使用。硬约束（分层禁混用、Title/Severity 必填、反模式）在项目本地 .claude/rules/pytest-allure.md（若有，先确认存在再读，缺失跳过），本 skill 只讲怎么做。
---

# pytest-allure-report —— Allure 报告操作

## 这个 skill 解决什么

Allure 报告的**操作**指南：装饰器怎么放、title 怎么写、step 怎么拆、报文怎么 attach、报告怎么生成查看。**硬约束**（分层禁混用、Title/Severity 必填）在项目本地 `.claude/rules/pytest-allure.md`（若有，先确认存在再读，缺失跳过），本 skill 不重复。

## 装饰器速查表

| 位置 | 装饰器 | 说明 |
| --- | --- | --- |
| 模块顶部（pytestmark） | `@allure.epic` + `@allure.feature` | API 测试的业务线 / 功能模块 |
| 模块顶部（pytestmark） | `@allure.tag("XxxController")` | 可选，按 Controller 筛选 |
| 类 | `@allure.story("...")` | 场景分组（API）；多 Feature 文件用 `@allure.feature` |
| 方法 | `@allure.title("...")` + `@allure.severity(...)` | 必填 |
| 方法（可选） | `@allure.issue(url, name)` / `@allure.link` | 关联缺陷 / 需求 |

> **单测**（项目单测目录）不用 Epic/Feature/Story，改用类级 `@allure.suite("基础设施单测")` + `@allure.sub_suite("Fake 工具")`。两套**禁混用**。

## 用模块级常量复用 Epic / Feature

```python
import allure
import pytest

_EPIC = "项目平台"   # 示例，按项目实际替换
_FEATURE = "用户管理"  # 示例，按项目实际替换

pytestmark = [
    allure.epic(_EPIC),
    allure.feature(_FEATURE),
    allure.tag("UserController"),  # 示例，按项目实际 Controller 名替换
]


@allure.story("查询")
@pytest.mark.platform  # 示例标记，按项目实际 marker 替换
class TestUserQuery:
    @allure.title("分页查询用户：默认分页返回 records 与 total")
    @allure.severity(allure.severity_level.NORMAL)
    def test_page_default(self, user_service): ...
```

或用项目 allure 工具一键挂标签（等价于上面 pytestmark，若项目提供该工具）：

```python
# 项目 allure 工具（若有，如 utils/allure_utils.py 的 apply_common_allure_labels）
from utils.allure_utils import apply_common_allure_labels  # 示例，按项目实际路径替换
apply_common_allure_labels(epic="项目平台", feature="用户管理", controller="UserController")
```

多 Feature 文件（一个文件两个功能）：模块级只挂 `allure.epic`，每个类用 `@allure.feature(...)` 各自标（参照项目 canonical 多 Feature 用例，若有）。

## 参数化 title：占位符 vs ids

```python
# 方式一：{} 占位符（必须与参数名完全一致）
@pytest.mark.parametrize("status", [0, 1])
@allure.title("按状态 {status} 过滤用户")
def test_filter(status): ...

# 方式二：ids（优先级更高，覆盖占位符）
@pytest.mark.parametrize("status", [0, 1], ids=["禁用", "启用"])
@allure.title("按状态过滤用户")
def test_filter(status): ...
```

- **二选一**，不要既写 `{status}` 又传 `ids`。
- **title 内禁止 `{...}` 字面量**（会被 Allure 当格式占位符，`{x:fmt}` 直接报 `Invalid format specifier`）。要表达花括号请改写文案或转义。

## step 怎么拆、怎么命名

- 多请求 / 复杂断言才拆 `with allure.step("..."):`。
- 单用例 step ≤5-7，嵌套 ≤2。
- 命名「动词+名词」业务语言：

```python
def test_user_crud_lifecycle(self, user_service):
    with allure.step("创建用户"):
        created = user_service.create()
    with allure.step("禁用并校验状态"):
        user_service.update_status([created["id"]], 0)
        assert user_service.get_by_id(created["id"])["status"] == 0
```

## attach 报文留痕

- **不要手写** `allure.attach(json.dumps(...))`。走项目 allure 工具（若有）：

```python
# 项目 allure 工具（若有，如 utils/allure_utils.py 的 attach_json / attach_response）
from utils.allure_utils import attach_json, attach_response  # 示例，按项目实际路径替换

attach_json("创建用户请求", request.to_payload())  # to_payload 为项目 Model 序列化方法（示例，按项目实际替换）
attach_response("创建用户响应", result)
```

- 项目 APIClient（若有）已默认**自动 attach** 每个请求 / 响应（如 `attach_allure=True`，敏感头脱敏、超长截断）。**用例里不要重复 attach 同一报文**。
- 关闭自动 attach：`APIClient(base_url=..., attach_allure=False)`（纯单测 / 不需报告时，按项目 APIClient 实际 API 替换）。

## 报告生成与查看

```bash
# 跑测试（--alluredir 已在 addopts 默认开启，按项目实际 pytest 配置）
poetry run pytest tests/<backend>/test_user.py -v   # 路径示例，按项目实际测试目录替换

# 本地起服务看报告（需 allure CLI：brew install allure）
allure serve allure-results

# 生成静态报告
allure generate allure-results -o pytest-allure-report --clean
open pytest-allure-report/index.html

# 跑前清空历史结果
poetry run pytest --clean-alluredir -v
```

## Checklist

- [ ] API 测试 Epic/Feature（模块级常量）+ 方法级 Story + Title + Severity。
- [ ] 单测 suite/sub_suite（类级），未与 Epic/Feature 混用。
- [ ] 参数化 title 用 `{}` 或 `ids`；无 `{...}` 字面量。
- [ ] step ≤5-7、嵌套 ≤2、命名业务化。
- [ ] attach 走项目 allure 工具（若有）；未手写 attach、未重复 attach。

## 参考

- 硬约束：项目本地 `.claude/rules/pytest-allure.md`（若有，先确认存在再读，缺失跳过，不凭记忆）。
- canonical API 测试 / 单测：项目 canonical 用例文件（若有，按项目实际路径替换）。
