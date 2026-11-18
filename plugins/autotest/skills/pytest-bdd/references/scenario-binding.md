# 场景绑定与收集机制

> 蒸馏自 pytest-bdd 源码（scenario.py / generation.py / scripts.py）。回答三件事：场景怎么绑定成测试、feature 文件去哪找、缺的代码怎么生成。

## 两种绑定方式

| 方式 | 写法 | 何时用 |
| --- | --- | --- |
| `@scenario` 手动 | `@scenario("x.feature", "场景名")` 装饰 test 函数 | 要自定义测试函数名/加文档/单独 skip 的少数场景 |
| `scenarios()` 批量 | 模块顶部 `scenarios("../features/x.feature")` | **团队默认**——一个 runner 模块绑一个 feature 文件 |

- `scenarios()` 把找到的每个场景注入**调用模块**，生成 `test_<场景名转合法标识>` 函数——调用模块即 runner（`tests/bdd/scenario|e2e/test_*.py`），天然被 pytest 收集。
- 参数可以是文件或**目录**（递归绑定目录下全部 feature）——团队不用目录绑定（命名铁律要求 1:1，可追溯），但读别人代码会遇到。
- **手动优先**：先写 `@scenario` 再调 `scenarios()`，已手动绑定的场景不会被批量重复绑定。
- 手动绑定**不要**与 pytest `parametrize` 组合做参数化——参数化场景走 Scenario Outline（官方已拒绝 outline+parametrize 组合的写法）。

## 收集前提（runner 默认收集，steps 经 conftest 收编）

- 新结构 runner 即测试模块（`tests/bdd/scenario/`、`tests/bdd/e2e/` 下 `test_*.py`），pytest 默认收集，**无需** `python_files` 扩展。
- `steps/` 模块无 test 函数、**不收集**——step fixture 注册在定义模块 globals，必须经 `tests/bdd/conftest.py` **star-import** 进 conftest globals 才对 `bdd/` 子树全场景可见。
  - 机制：`@given` 等装饰器把 fixture 以 `pytestbdd_stepdef_*` 名注入定义模块，源码 `steps.py` `step()`：`caller_locals[fixture_step_name] = pytest.fixture(...)`。
  - **新建 steps 模块必须同步在 conftest 加 import**（`from steps.api.auth_steps import *`），漏了场景报 `StepDefinitionNotFoundError`。
- star-import 能收编的前提：注入名非下划线开头且 steps 模块**不定义 `__all__`**（定义了会截断 star-import，注入名导不出去）。
- 历史 step_defs 免前缀模式（step_defs 含绑定 + 定义一体，pytest 不默认收集）配 `python_files = ["test_*.py", "*/step_defs/*.py"]`——pattern 含分隔符按全路径匹配（pytest `fnmatch_ex` 语义）；维护存量项目时保留，新工程不用。
- 各目录放 `__init__.py`（包化，同 [structure-rules.md](../../pytest-api-autotest/references/structure-rules.md)「三」）：防同层级目录同名模块冲突 + steps 作为包被 import。
- 自查：`pytest --collect-only -q` 应列出场景名；没列出 = 绑定/收集断了（见文末排障）。

## feature 文件路径解析（三层，就近覆盖）

1. **默认**：相对 runner 模块所在目录——`scenarios("../features/x.feature")`（团队默认写法，`scenario/` 与 `e2e/` 两层 runner 都指向同一 `bdd/features/` 池）。
2. **ini 全局**：`bdd_features_base_dir = tests/bdd/features`（相对 pytest rootdir）——bdd/ 单一 features 根，runner 里可写 `scenarios("x.feature")` 免 `../`。团队默认仍用相对路径（不依赖 rootdir 位置，runner 目录挪动不破）。
3. **单场景覆盖**：`@scenario("x.feature", "名", features_base_dir="./local-features/")`——个别场景的 feature 放特殊位置时。

省重复路径的惯用法（手动绑定多场景时）：`scenario = partial(pytest_bdd.scenario, "/path/to/x.feature")`，之后每个绑定只写场景名。

## 代码生成（三件工具）

- **`pytest-bdd generate <feature 文件...> > tests/bdd/scenario/test_<流程>.py`**：从 feature 文件生成全套骨架（场景绑定 + 全部 step 空定义）打印到 stdout，重定向落盘。新写一个 feature 后先跑它：绑定留在 runner，生成的 step 空定义按「层级 × 业务域」挪进 `steps/` 对应模块再填实现（generate 产物是绑定+步骤一体的旧形态，人工分拣一次即可）——比手敲 step 文本快且不会打错字（步骤文本 byte 一致性的坑直接消掉）。
- **`pytest --generate-missing --feature <目录> <测试目录>`**：**增量**生成——只列「没绑定到测试的场景」和「没定义的 step」并给出可直接粘贴的代码；顺带校验 feature 语法与步骤顺序错误（Given/When/Then 排错会报）。存量 feature 加了新场景后跑它补齐。
- **`pytest-bdd migrate <path>`**：老写法迁移到新写法（历史项目从 4.x/5.x 升上来时用；团队新项目不需要）。

## 排障：场景没被执行

按顺序查：

1. `pytest --collect-only -q` 里有没有场景名？没有 →
   - runner 文件不在收集范围（`test_*.py` 前缀掉了；历史 step_defs 项目查 `*/step_defs/*.py` 配置）；
   - `scenarios()` 的相对路径不对（相对 runner 文件算，`../features/` 是不是指错了层）；
   - 场景名与 feature 里 `Scenario:` 后的文本不一致（手动绑定时）。
2. 收集到了但报 `StepDefinitionNotFoundError` → 步骤文本与 step 定义不一致（string parser 是 `==` 全等，标点/空格/引号逐字对）；或定义它的 steps 模块没进 `bdd/conftest.py` star-import（新工程最常见）；或同文本步骤在别的 steps 模块重复定义、收编时被覆盖。
3. 收集报 import error → 同层级目录同名模块冲突（补 `__init__.py`）。
