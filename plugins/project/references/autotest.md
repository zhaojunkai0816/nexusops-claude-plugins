---
name: autotest
description: pytest 自动化测试项目初始化标准：Python 3.12 + poetry 管包 + pytest 8 必配依赖清单（allure-pytest/pytest-bdd/DB 驱动/faker）、pytest.ini 模板（含 scenario marker）、AO 四层目录骨架、conftest 装配要点、pre-commit 提交门禁（black/isort/flake8 格式化三件套 + line-length 三处同值 120）。
---

# 自动化测试（autotest）初始化标准

> project:new 的 autotest 部件 reference。只定**必配清单与骨架**；AO 四层职责/两层断言/Allure 装饰纪律/BDD 落位查 `autotest:pytest-api-autotest`（方法论总纲）与 `autotest:pytest-api-autotest`（实操流程）。
> **必配清单是硬要求，只有标注「按需」的可省。**

## 一、包管理：poetry

- `pyproject.toml` 管依赖 + `poetry.lock` 进 git；`package-mode = false`（仅依赖管理不打包）。
- 必配依赖（`[tool.poetry.dependencies]`，测试项目的运行时就是测试本身，不拆 dev 组）：

```toml
[tool.poetry.dependencies]
python = "^3.12"
pytest = "^8.0"
allure-pytest = "^2.13"     # Allure 报告——从第一天生效，用例要打全分层标签
pytest-bdd = "^7.0"         # Gherkin 业务流程测试
pytest-check = "^1.0"       # 软断言（用例内多检查点）
requests = "^2.31"          # HTTP 客户端（需 HTTP/2 才换 httpx）
faker = "^20.0"             # 测试数据构造（Factory 层注入）
psycopg = {version = ">=3.2", extras = ["binary"]}   # DB 只读断言（PG；其他 DB 换驱动）
openpyxl = "^3.1"           # xlsx 导入导出断言（纯 JSON 项目可省，按需）
```

## 二、pytest.ini 模板

```ini
[pytest]
pythonpath = .
testpaths = tests
# 缺省不跑 e2e（命令行 -m e2e 显式覆盖）；allure 结果目录随跑随清
addopts = -ra --strict-markers -m "not e2e" --alluredir=allure-results --clean-alluredir
markers =
    smoke: 核心冒烟（服务连通 + 统一响应契约），本地/CI 第一时间跑
    regression: 业务回归用例集（story 落地后按 AC 扩充）
    scenario: 业务场景/流程用例（跨接口编排与 BDD 流程）
    e2e: 跨端端到端用例（依赖完整前端+后端栈，默认不跑，需显式 -m e2e）
```

## 三、目录骨架

```
autotest/
├── pyproject.toml
├── poetry.lock
├── pytest.ini
├── conftest.py               根装配：base_url（env 优先）+ 后端可达性探测（连不上 session 级 skip 全部，exit 0）+ api_client + 各 AO fixture
├── ao/                       一个 Controller 一个 AO（纯 HTTP）
├── services/                 业务编排：Factory 构造 → AO 发请求 → 硬断言
├── data/factories/           纯数据构建，注入 faker
├── models/                   Request/Response 类型契约（pydantic）
├── utils/                    api_client / assert_utils / allure 工具
├── constants/                endpoints 端点常量
└── tests/
    ├── conftest.py           业务级 fixtures（登录态/跨用例共享）
    ├── test_health.py        冒烟第一例（连通 + 统一响应契约）
    └── epic_<name>/
        └── feature_<name>/
            ├── api/              单接口用例（正/负/批量/边界）
            └── scenario/         业务流程用例（pytest 编排）；BDD 场景 features/ 与 step_defs/ 就近放这里
```

- epic/feature/story 目录名与需求文档（requirements）同名对齐；Allure 的 Epic/Feature/Story 标签取自同名中文（纪律查 `autotest:pytest-api-autotest` 的 allure-rules reference）。
- BDD 落位**就近原则**：feature 内流程放 `feature_*/scenario/features/*.feature` + `scenario/step_defs/*.py`，不集中放顶层 `tests/bdd/`（查 `autotest:pytest-bdd` 目录与命名约定）。

## 四、conftest 装配要点

- `base_url`：环境变量优先（如 `APP_API_BASE_URL`），缺省 `http://localhost:8080`（对齐后端 SERVER_PORT）。
- **后端可达性探测**（session 级 autouse）：TCP 连不上 `pytest.skip` 全部接口用例——后端没起 = SKIPPED（exit 0）不算失败；任何 HTTP 状态码（含 404）都算在跑。
- AO/api_client 全 session 级共享；登录态 fixture 注入客户端。
- DB 断言 fixture（`db_client`）：连后端同库，**只读**。

## 五、代码格式化与提交门禁：pre-commit + black/isort/flake8

> 提交即格式化，格式分歧不进 git。格式化工具链是**必配**，不是「按需」。

- 四件套放 `[tool.poetry.group.dev.dependencies]`（第一节运行时必配不拆组，工具链是纯开发侧，单独 dev 组）：

```toml
[tool.poetry.group.dev.dependencies]
pre-commit = "^4.6.0"          # Git 提交前检查框架
black = "^24.4.2"              # 代码格式化
isort = "^5.13.2"              # import 排序
flake8 = "^7.0.0"              # 代码风格检查
flake8-docstrings = "^1.7.0"   # docstring 检查（手动跑 flake8 与 pre-commit 行为一致）
```

- `.pre-commit-config.yaml` 模板（repo 用 gitee nexusops 镜像源，直连 GitHub 慢且不稳）：

```yaml
repos:
  # 通用钩子（基础检查）
  - repo: https://gitee.com/nexusops/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace    # 删除行尾空白字符
      - id: end-of-file-fixer      # 确保文件以空行结尾
      - id: check-yaml             # 检查 YAML 文件语法
      - id: check-json             # 检查 JSON 文件语法
      - id: check-merge-conflict   # 检查合并冲突标记
      - id: detect-private-key     # 检测私钥泄露
  # flake8 - Python 代码风格检查
  - repo: https://gitee.com/nexusops/flake8
    rev: 7.0.0
    hooks:
      - id: flake8
        additional_dependencies:
          - flake8-docstrings==1.7.0   # 检查 docstring 格式
          - flake8-bugbear==24.2.6     # 额外的 bug 检测规则
  # isort - 导入语句排序
  - repo: https://gitee.com/nexusops/isort
    rev: 5.13.2
    hooks:
      - id: isort
        args:
          - --profile=black   # 与 black 格式化工具兼容
          - --line-length=120 # 与 black / pyproject.toml 行宽一致，避免手动与 pre-commit 打架
  # black - Python 代码格式化
  - repo: https://gitee.com/nexusops/black
    rev: 24.4.2
    hooks:
      - id: black
        args:
          - --line-length=120   # 行长度限制为 120 字符
```

- pyproject 收尾两段配置（手动 `black .` / `isort .` 与 pre-commit 行为完全一致，避免格式化打架）：

```toml
[tool.black]
line-length = 120
target-version = ["py312"]

[tool.isort]
profile = "black"
line_length = 120
```

- `.flake8`（E501 行宽交给 black 管；ignore 与 black 冲突项 + 中文 docstring 误报放宽）：

```ini
[flake8]
# E501 行宽超限交给 black 管；W503/E203 与 black 冲突；D415/D200/D403 放宽 docstring（中文 docstring 误报）
ignore =
    E501,
    W503,
    E203,
    D415,
    D200,
    D403
max-line-length = 120
exclude =
    .git,
    __pycache__,
    *.pyc,
    *.pyo,
    *.egg-info,
    venv,
    .venv
select = E,W,F,D
docstring-convention = google
```

- `.editorconfig`（root 兜底：UTF-8 / LF / 末行换行 / 去行尾空白，`[*.py]` 4 空格缩进——与通用钩子的 trailing-whitespace/end-of-file-fixer 双保险）：

```ini
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true

[*.py]
indent_style = space
indent_size = 4
```

- **line-length 三处同值（120）是硬要求**：`.pre-commit-config.yaml`（black/isort args）+ pyproject（`[tool.black]`/`[tool.isort]`）+ `.flake8`（max-line-length）——改一处必同步其余，否则手动格式化与提交门禁互相打架。
- 启用：`poetry run pre-commit install`（新 clone 跑一次装钩子）；存量项目全量过一遍 `poetry run pre-commit run --all-files`。

## Checklist

- [ ] poetry 管理：pyproject.toml + poetry.lock 进 git。
- [ ] 必配依赖全绿：pytest / allure-pytest / pytest-bdd / pytest-check / requests / faker / psycopg——无「按需补」注释残留。
- [ ] pytest.ini 齐：testpaths / strict-markers / markers 四枚（smoke/regression/**scenario**/e2e）/ --alluredir。
- [ ] 目录骨架照抄：ao/services/data/factories/models/utils/constants/tests 全建。
- [ ] conftest：base_url env 优先 + 后端探测 skip + session fixtures。
- [ ] 格式化门禁齐：.pre-commit-config.yaml + .flake8 + .editorconfig 落盘；line-length 三处同值 120（yaml args / pyproject / flake8）。
- [ ] `poetry run pre-commit install` 已装钩子，`pre-commit run --all-files` 全绿。
- [ ] tests/ 已有 test_health.py 冒烟例；后端没起时跑 pytest = SKIPPED 全绿 exit 0。
