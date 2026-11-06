---
name: autotest
description: pytest 自动化测试项目初始化标准：Python 3.13 + uv 管包（强制，poetry/pip 存量必须迁移）+ pytest 9 必配依赖清单（allure-pytest/pytest-bdd/DB 驱动/faker）、pytest.ini 模板（含 scenario marker）、AO 四层目录骨架、conftest 装配要点、pre-commit 提交门禁（ruff 格式化+lint，单一行宽配置）。工具链强制：Python 测试项目统一 uv + ruff + pytest，禁新项目 poetry/pip/black/isort/flake8，存量项目必须按 python:python-quality-gates 的迁移指引切到 uv + ruff。
---

# 自动化测试（autotest）初始化标准

> project:new 的 autotest 部件 reference。只定**必配清单与骨架**；AO 四层职责/两层断言/Allure 装饰纪律/BDD 落位查 `autotest:pytest-api-autotest`（方法论总纲）与 `autotest:pytest-api-autotest`（实操流程）。
> **版本基线必须经 AskUserQuestion 向用户确认后才开始编码/落盘**（推荐按本文件基线，备选记录偏离项）。
> **必配清单是硬要求，只有标注「按需」的可省。**
> **工具链强制**：Python 测试项目统一 **uv + ruff + pytest**。**禁**新项目用 poetry / pip / black / isort / flake8；存量项目必须按 `python:python-quality-gates` 的 `references/legacy-black-migration.md` 迁移到 uv + ruff（可分提交、分阶段，但不得作为终态长期保留）。

## 一、包管理：uv（强制）；poetry/pip 存量必须迁移

- 新项目统一 **uv**：`pyproject.toml` + `uv.lock` 进 git，CI/本地 `uv sync --frozen`；**禁**裸 `pip install` 后不落 pyproject。
- 必配依赖（测试项目的运行时就是测试本身，放 `[project.dependencies]`；工具链放 `[dependency-groups] dev`）：

```toml
[project]
requires-python = ">=3.13"
dependencies = [
    "pytest>=9.2,<10",
    "allure-pytest>=2.16,<3",     # Allure 报告——从第一天生效，用例要打全分层标签
    "pytest-bdd>=8.1,<9",         # Gherkin 业务流程测试
    "pytest-check>=2.10,<3",      # 软断言（用例内多检查点）
    "requests>=2.34,<3",          # HTTP 客户端（需 HTTP/2 才换 httpx）
    "faker>=40,<41",              # 测试数据构造（Factory 层注入）
    "psycopg[binary]>=3.2,<4",    # DB 只读断言（PG；其他 DB 换驱动）
    "openpyxl>=3.1,<4",           # xlsx 导入导出断言（纯 JSON 项目可省，按需）
]

[dependency-groups]
dev = [
    "ruff==0.17.4",               # 格式 + lint + import 排序，与 pre-commit rev 同版本
    "pre-commit>=4.0,<5",
]
```

- **poetry/pip 存量项目必须迁移**：迁移路径 `uv init` → 依赖搬进 `[project.dependencies]` / `[dependency-groups] dev` → `uv lock` → 删 `poetry.lock`/`requirements.txt`；迁移完成前可临时用 `poetry run pytest` / `pytest`，但列为阻塞项，不得作为终态。完整迁移与 pyproject 模板见 `python:python-quality-gates` 的 `references/pyproject-template.md`。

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
├── uv.lock                  # uv 管理（poetry 存量项目迁移前为 poetry.lock）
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

## 五、代码格式化与提交门禁：pre-commit + ruff

> 提交即格式化，格式分歧不进 git。格式化工具链是**必配**，不是「按需」。
> 统一 **ruff**（格式 + lint + import 排序），**禁** black + isort + flake8 并存；存量 black 项目必须按 `python:python-quality-gates` 的 `references/legacy-black-migration.md` 迁移。

- 工具链放 `[dependency-groups] dev`（与 `python:python-quality-gates` 的 pyproject 模板同源）：

```toml
[dependency-groups]
dev = [
    "ruff==0.17.4",               # 格式 + lint + import 排序，pre-commit rev 同版本
    "pre-commit>=4.0,<5",
]
```

- `.pre-commit-config.yaml` 模板（repo 用 gitee nexusops 镜像源，直连 GitHub 慢且不稳；无镜像用 `astral-sh/ruff-pre-commit`）：

```yaml
repos:
  # 通用钩子（基础检查）
  - repo: https://gitee.com/nexusops/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-merge-conflict
      - id: detect-private-key
  # ruff - 格式 + lint + import 排序
  - repo: https://gitee.com/nexusops/ruff-pre-commit
    rev: v0.17.4   # 必须与 dev 组 ruff 版本一致
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

- pyproject 配置（完整规则族见 `python:python-quality-gates`；autotest 至少含 `E/W/F/I/UP/B/S/PT/RUF/D`）：

```toml
[tool.ruff]
line-length = 120
target-version = "py313"

[tool.ruff.lint]
select = ["E", "W", "F", "I", "UP", "B", "S", "PT", "RUF", "D"]
# RUF001/002/003：中文文档与注释使用全角标点，属预期
# D415：中文 docstring 以「。」结尾，ASCII 标点规则不适用
# D105/D107：魔术方法与 __init__ 的说明写在类 docstring 里，不单独要求
ignore = ["E501", "RUF001", "RUF002", "RUF003", "D415", "D105", "D107"]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "S105", "S106"]
"__init__.py" = ["D104"]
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

- **行宽只在 `pyproject.toml` 的 `[tool.ruff] line-length` 定义一处**（ruff format 与 ruff check 共用），不再有 black/isort/flake8 三处同步问题。
- 启用：`uv run pre-commit install`（新 clone 跑一次装钩子）；存量项目全量过一遍 `uv run pre-commit run --all-files`。

## Checklist

- [ ] uv 管理：pyproject.toml + uv.lock 进 git（poetry/pip 存量项目已列迁移项，未固化旧形态）。
- [ ] 必配依赖全绿：pytest / allure-pytest / pytest-bdd / pytest-check / requests / faker / psycopg——无「按需补」注释残留。
- [ ] pytest.ini 齐：testpaths / strict-markers / markers 四枚（smoke/regression/**scenario**/e2e）/ --alluredir。
- [ ] 目录骨架照抄：ao/services/data/factories/models/utils/constants/tests 全建。
- [ ] conftest：base_url env 优先 + 后端探测 skip + session fixtures。
- [ ] 格式化门禁齐：.pre-commit-config.yaml + pyproject `[tool.ruff]` + .editorconfig 落盘；行宽只在 pyproject 定义一处（120）。
- [ ] 注释门齐：ruff `D` 已开（`convention = "google"` + 中文 ignore），模块 / 类 / 公开函数与方法 docstring 完整，`uv run ruff check .` 零错。
- [ ] `uv run pre-commit install` 已装钩子，`uv run pre-commit run --all-files` 全绿。
- [ ] tests/ 已有 test_health.py 冒烟例；后端没起时跑 pytest = SKIPPED 全绿 exit 0。
