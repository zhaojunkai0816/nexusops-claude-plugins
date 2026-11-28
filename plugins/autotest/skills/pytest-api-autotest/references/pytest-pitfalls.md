# pytest 陷阱清单

> pytest-api-autotest skill 的踩坑 reference：AI 写 pytest 测试易踩的陷阱。每条 `❌ 错误 → ✅ 正确 → 为什么`。
> 接口测试方法论（AO 四层 / 两层断言 / Allure / DB 断言 / Model / 接口与 E2E 验证）详见 `autotest:pytest-api-autotest` SKILL 正文与本 skill 其他 references。
> 本文件是跨项目公共陷阱骨架，项目专属陷阱由 `/project:new` 探索代码库提取填实到项目 `.claude/pitfalls/pytest-pitfalls.md`，不在此。

## 目录 / 包名

### pytest 测试目录禁用连字符

- ❌ `tests/epic-workspace-management/`（连字符）放 `__init__.py` 或建模块级 conftest
- ✅ `tests/epic_workspace_management/`（**下划线**，合法 Python 包名，对应 requirements kebab 名）
- **为什么**：连字符不是合法 Python 包名，pytest 按包导入报 `ModuleNotFoundError`。下划线才能 `__init__.py` + 模块级 conftest。用例组织详见 [structure-rules.md](structure-rules.md)「三」。

## 断言强度

### 断言过弱——只断「有响应」或「成功」

- ❌ `assert resp is not None` / 只 `check_success(result)`
- ✅ 断具体业务契约：`check_field_equals(result, "data.records.0.status", 0)`、`check_msg_contains(result, "不能为空")`
- **为什么**：只断成功的用例在接口删字段、返回错数据时照样绿——等于没测。查询用例尤其要断结构契约（见 `autotest:pytest-api-autotest` 的 query 指引）。

### 失败 message 用精确等

- ❌ `check_msg(result, "用户名长度必须在2到20之间")`
- ✅ `check_msg_contains(result, "长度")` / `check_msg_matches(result, r"长度.*2.*20")`
- **为什么**：后端 message 常带动态片段（插入值/时间）且随文案调整漂移，精确等让用例集体变红。断言纪律详见 [assertion-rules.md](assertion-rules.md)。

## 稳定性

### 用 `time.sleep` 硬等代替断终态

- ❌ `api.do_x(); time.sleep(5); assert api.get_status() == "DONE"`
- ✅ 轮询断终态（带超时）：循环内查状态，到达即断言通过；超时才失败。
- **为什么**：sleep 5 在快环境白等 4.8 秒（拖慢全量），慢环境 5 秒不够（flaky）。等待时长不该拍脑袋，终态才是断言对象。异步/最终一致场景（MQ 消费、缓存刷新）尤其如此。

### 用例间共享可变状态污染

- ❌ 模块级可变全局（`CREATED_IDS: list = []`）跨用例读写；用例 A 建的数据留给用例 B 当前置
- ✅ 每用例自建自清（`service.create()` + `finally` 删）；跨步骤共享走 context/fixture 显式传递
- **为什么**：用例执行顺序不是承诺（pytest 随机化/并行/单独跑 `-k` 都会变），隐式依赖让用例单跑必挂、排查时互相甩锅。

### 「无匹配」断言用固定值撞车

- ❌ 断 `total == 1`（库里恰好有别人并行建的同类数据就 flaky）
- ✅ 自建数据断 `total ≥ 1`；「无匹配」用带随机后缀的关键字（`no_such_zz{ts}`）
- **为什么**：共享测试环境下数据是流动的，== 是脆弱契约，≥/自造唯一值才稳。

## 报告可读性

### parametrize 缺 ids，报告裸 `[0]` `[1]`

- ❌ `@pytest.mark.parametrize("status", [0, 1])` + title 无占位符
- ✅ `ids=["禁用", "启用"]` 或 `@allure.title("按状态 {status} 过滤")`
- **为什么**：Allure 里 `test_filter[0]` 看不出第 0 组是什么，失败定位要翻代码。占位符必须与参数名完全一致。

### session 级 fixture 放可变对象

- ❌ session fixture 返回可变 dict/list，用例里往里塞数据互相读
- ✅ session fixture 只放不可变/单例（登录令牌、客户端、AO）；用例级状态走 function 级 fixture 或 context
- **为什么**：session fixture 活整个会话，可变状态跨用例累积——第一轮跑污染第二轮（`--reruns` 重跑时尤甚）。
