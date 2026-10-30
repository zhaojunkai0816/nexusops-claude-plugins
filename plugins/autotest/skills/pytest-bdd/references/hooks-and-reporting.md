# hooks 与报告

> 蒸馏自 pytest-bdd 源码（hooks.py / plugin.py / reporting.py / cucumber_json.py / gherkin_terminal_reporter.py）。写 conftest 做定制（severity 映射、跳过策略、自动留痕）或接 CI 报告时读。

## 场景/步骤级 hooks（写在 conftest.py）

| hook | 触发时机 | 典型用途 |
| --- | --- | --- |
| `pytest_bdd_before_scenario(request, feature, scenario)` | 场景执行前 | 场景级初始化、按 scenario.tags 分流 |
| `pytest_bdd_after_scenario(request, feature, scenario)` | 场景结束后（**步骤失败也调**） | 场景级清理/留痕 |
| `pytest_bdd_before_step(request, feature, scenario, step, step_func)` | step 函数执行前（参数求值前） | 记录步骤开始 |
| `pytest_bdd_before_step_call(..., step_func_args)` | step 参数求值后、调用前 | 审计入参 |
| `pytest_bdd_after_step(...)` | step 成功后 | 步骤级留痕 |
| `pytest_bdd_step_error(..., exception)` | step 抛异常 | 失败上下文收集 |
| `pytest_bdd_step_func_lookup_error(..., exception)` | 步骤文本找不到定义 | 缺 step 的报告化（比裸报错友好） |

- 参数里的 `feature` / `scenario` / `step` 是解析对象：`.name`、`.tags`、`.keyword`、`.line_number` 可用——按 tag/名字做逻辑不用解析 nodeid 字符串。
- 团队现状：`@smoke` → Allure severity 映射走 pytest 原生 `pytest_collection_modifyitems`（tag 已自动变 mark），需要 severity 映射时在 `tests/bdd/conftest.py` 加（根 conftest 已有 api/ui 路径自动打标 hook 的，两个 hook 各写各的职责，不混在一个函数里——打标口径见 [structure-rules.md](../../pytest-api-autotest/references/structure-rules.md)「三」marker 节）：

```python
def pytest_collection_modifyitems(items):
    for item in items:
        if item.get_closest_marker("smoke"):
            item.add_marker(allure.severity(allure.severity_level.CRITICAL))
```

- 上面 7 个 hook 是比 marker 更细粒度的补充，需要步骤级/场景级动作时再上。

## tag → mark 的接管：`pytest_bdd_apply_tag`

默认实现是「tag 名 → `pytest.mark.<tag>`」。conftest 里实现同名 hook 并 **return True** 即接管特定 tag：

```python
def pytest_bdd_apply_tag(tag, function):
    if tag == "todo":
        pytest.mark.skip(reason="Not implemented yet")(function)
        return True          # 已处理，不再走默认
    return None              # 其余 tag 走默认 mark
```

团队用法示例：feature 里标 `@todo` 的场景自动 skip（写了剧本但后端接口未就绪，CI 不红）。

## step 级自动留痕（可选，默认不做）

`pytest_bdd_before_step` / `after_step` 里可挂 `allure.attach`（步骤名、耗时）。**团队默认不挂**：项目 APIClient 已自动 attach 每个请求/响应报文，BDD 层再 attach 是重复留痕；需要步骤时间线时再加。

## Cucumber JSON 报告（CI 集成）

```bash
pytest --cucumberjson=reports/cucumber.json     # 别名 --cucumber-json
```

- 输出 Cucumber 标准 JSON（Scenario Outline **按行展开**为多场景）。
- 对接 Jenkins cucumber 报告插件 / 其他吃 Cucumber JSON 的平台用；团队日常看 Allure，只在 CI 需要标准格式时开。

## Gherkin 终端输出

```bash
pytest -v --gherkin-terminal-reporter
```

终端按 feature/scenario 层级展示（`-v` 或 `-vv` 配合），比默认的 test 函数名可读——演示/排查「跑了哪些剧本」时用。

## conftest 放哪

- BDD 全域 hook/marker 逻辑 → `tests/bdd/conftest.py`（steps 收编 import、`scenario_context`、severity 映射都在这里；分工见 [structure-rules.md](../../pytest-api-autotest/references/structure-rules.md)「三」conftest 分层）。
- 只影响单个 feature 的 hook → 该 feature 子目录 conftest（按需）。
- api/ui 目录路径自动打标 hook → 项目根 conftest（跨 api/ui 轮全量生效）。
- 全局报告类（cucumberjson 配置在 CLI/ini）不受 conftest 影响。
- 注意仓库规则：session 级 fixture 只在根 conftest 定义，BDD 目录 conftest 只放 BDD 专属逻辑。
