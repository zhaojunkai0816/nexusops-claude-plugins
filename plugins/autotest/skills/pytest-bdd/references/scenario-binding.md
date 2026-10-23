---
name: scenario-binding
description: 场景绑定与收集——@scenario 手动 / scenarios() 批量、python_files 收集前提、feature 路径三层解析、代码生成（pytest-bdd generate / --generate-missing / migrate）。pytest-bdd skill 的 reference。
---

# 场景绑定与收集机制

> 蒸馏自 pytest-bdd 源码（scenario.py / generation.py / scripts.py）。回答三件事：场景怎么绑定成测试、feature 文件去哪找、缺的代码怎么生成。

## 两种绑定方式

| 方式 | 写法 | 何时用 |
| --- | --- | --- |
| `@scenario` 手动 | `@scenario("x.feature", "场景名")` 装饰 test 函数 | 要自定义测试函数名/加文档/单独 skip 的少数场景 |
| `scenarios()` 批量 | 模块顶部 `scenarios("../features/x.feature")` | **团队默认**——一个 step_def 模块绑一个 feature 文件 |

- `scenarios()` 把找到的每个场景注入**调用模块**，生成 `test_<场景名转合法标识>` 函数——所以 step_def 模块本身必须被 pytest 收集。
- 参数可以是文件或**目录**（递归绑定目录下全部 feature）——团队不用目录绑定（命名铁律要求 1:1，可追溯），但读别人代码会遇到。
- **手动优先**：先写 `@scenario` 再调 `scenarios()`，已手动绑定的场景不会被批量重复绑定。
- 手动绑定**不要**与 pytest `parametrize` 组合做参数化——参数化场景走 Scenario Outline（官方已拒绝 outline+parametrize 组合的写法）。

## 收集前提（免 test_ 前缀的代价）

- pytest 默认只收集 `test_*.py`；step_defs 免前缀必须配：
  ```toml
  python_files = ["test_*.py", "*/step_defs/*.py"]
  ```
- pattern **不含分隔符匹配文件名、含分隔符匹配全路径**（pytest `fnmatch_ex` 语义）——`*/step_defs/*.py` 覆盖任意位置的 step_defs 目录。
- 各 step_defs 目录放 `__init__.py`：两处落点（feature 内 + `tests/scenario/`）出现同名 `<name>.py` 时不冲突。
- 自查：`pytest --collect-only -q` 应列出场景名；没列出 = 绑定/收集断了（见文末排障）。

## feature 文件路径解析（三层，就近覆盖）

1. **默认**：相对 step_def 模块所在目录——`scenarios("../features/x.feature")`（团队默认写法，两处落点都成立）。
2. **ini 全局**：`bdd_features_base_dir = tests/scenario/features`（相对 pytest rootdir）——单一 features 根的项目可写 `scenarios("x.feature")` 免 `../`。团队两处落点**不用**（feature 内的 scenario/ 目录不在这个根下）。
3. **单场景覆盖**：`@scenario("x.feature", "名", features_base_dir="./local-features/")`——个别场景的 feature 放特殊位置时。

省重复路径的惯用法（手动绑定多场景时）：`scenario = partial(pytest_bdd.scenario, "/path/to/x.feature")`，之后每个绑定只写场景名。

## 代码生成（三件工具）

- **`pytest-bdd generate <feature 文件...> > step_defs/<name>.py`**：从 feature 文件生成全套骨架（场景绑定 + 全部 step 空定义）打印到 stdout，重定向落盘。新写一个 feature 后先跑它，再往空壳里填 service 调用——比手敲 step 文本快且不会打错字（步骤文本 byte 一致性的坑直接消掉）。
- **`pytest --generate-missing --feature <目录> <测试目录>`**：**增量**生成——只列「没绑定到测试的场景」和「没定义的 step」并给出可直接粘贴的代码；顺带校验 feature 语法与步骤顺序错误（Given/When/Then 排错会报）。存量 feature 加了新场景后跑它补齐。
- **`pytest-bdd migrate <path>`**：老写法迁移到新写法（历史项目从 4.x/5.x 升上来时用；团队新项目不需要）。

## 排障：场景没被执行

按顺序查：

1. `pytest --collect-only -q` 里有没有场景名？没有 →
   - step_def 文件名/目录不在 `python_files` 匹配范围（`*/step_defs/*.py` 配了吗）；
   - `scenarios()` 的相对路径不对（相对 step_def 文件算，`../features/` 是不是指错了层）；
   - 场景名与 feature 里 `Scenario:` 后的文本不一致（手动绑定时）。
2. 收集到了但报 `StepDefinitionNotFoundError` → 步骤文本与 step 定义不一致（string parser 是 `==` 全等，标点/空格/引号逐字对）或 step 定义在不可见的模块里（conftest 层级不对）。
3. 收集报 import error → 同名 step_def 模块冲突（补 `__init__.py`）。
