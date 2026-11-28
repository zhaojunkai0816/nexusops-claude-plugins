# pytest 陷阱清单

写 pytest 接口测试与自审时按分组对照。本文件是跨项目公共陷阱骨架，项目专属陷阱由 `/project:new` 探索代码库提取填实到项目 `.claude/pitfalls/pytest-pitfalls.md`，不在此。

## 目录 / 包名

| 反例 | 正例 | 踩坑点 |
| --- | --- | --- |
| `tests/epic-workspace-management/`（连字符）放 `__init__.py` 或模块级 conftest | 下划线包名 `tests/epic_workspace_management/`（对应 requirements kebab 名） | 连字符不是合法 Python 包名，按包导入报 `ModuleNotFoundError` |

## 断言强度

| 反例 | 正例 | 踩坑点 |
| --- | --- | --- |
| `assert resp is not None` 或只 `check_success(result)` | 断具体业务契约（`check_field_equals` / `check_msg_contains`） | 只断成功的用例在删字段、返回错数据时照样绿，等于没测 |
| `check_msg(result, "用户名长度必须在2到20之间")` | `check_msg_contains(result, "长度")` / `check_msg_matches(result, r"长度.*2.*20")` | 后端 message 带动态片段且随文案漂移，精确等让用例集体变红 |

## 稳定性

| 反例 | 正例 | 踩坑点 |
| --- | --- | --- |
| `api.do_x()` 后 `time.sleep(5)` 再断状态 | 轮询断终态（带超时），到达即过，超时才失败 | 快环境白等、慢环境不够，终态才是断言对象 |
| 模块级可变全局（`CREATED_IDS: list = []`）跨用例读写 | 每用例自建自清（`service.create()` + `finally` 删），共享走 context/fixture | 执行顺序不是承诺（随机化/并行/`-k` 单跑），隐式依赖单跑必挂 |
| 断 `total == 1` | 自建数据断 `total ≥ 1`，「无匹配」用带随机后缀的关键字 | 共享环境数据流动，`==` 是脆弱契约 |

## 报告可读性

| 反例 | 正例 | 踩坑点 |
| --- | --- | --- |
| `parametrize` 缺 `ids` 且 title 无占位符 | `ids=["禁用", "启用"]` 或占位符与参数名一致的 `@allure.title` | 报告裸 `[0]` 看不出组含义，失败定位要翻代码 |
| session fixture 返回可变 dict/list，用例往里塞数据 | 只放不可变/单例（登录令牌、客户端、AO），用例级状态走 function 级 fixture | 可变状态跨用例累积，重跑污染第二轮 |
