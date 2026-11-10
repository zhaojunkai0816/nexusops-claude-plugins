---
name: pytest-unit-test
description: 写基础设施单测（utils/infra 纯逻辑）+ pytest-cov 覆盖率集成。当用户要「给 utils 写单测/测纯逻辑工具/加覆盖率/配 pytest-cov/看覆盖率」，或提到 unit_tests/pytest-cov/coverage/--cov/suite/sub_suite 时使用。工具链强制 uv + ruff（`uv run pytest`）。API 接口测试开发查 `autotest:pytest-api-autotest`，方法论总纲查 `autotest:pytest-api-autotest`。单测放顶层 unit_tests/（不触发 session 级 fixture/后端），用 suite/sub_suite 分层。 不要用于：接口测试（查 autotest:pytest-api-autotest）、BDD 场景测试（查 autotest:pytest-bdd）、Java 单测（查 java:junit）。
paths:
  - "**/*.py"
---

# pytest-unit-test —— 基础设施单测 + 覆盖率

## 这个 skill 解决什么

指导在 `unit_tests/`（**顶层目录、与 `tests/` 平级**）写**纯逻辑**单测，以及 pytest-cov 覆盖率集成。

## 范围：unit_tests 测什么 / 不测什么

| 测 | 不测 |
| --- | --- |
| `utils/`（或等价基础设施包）纯逻辑：断言辅助 / fake 数据 / 文件工具 / 重试 / 异常类 / 上下文 / 模板渲染 | API 接口测试（→ `autotest:pytest-api-autotest`） |
| API 客户端的纯函数：结果解析 / 是否重试 / token 刷新 / 脱敏辅助 | 业务流程测试（`tests/bdd/`，查 `autotest:pytest-bdd`） |
| 通用 model 的语义（如结果对象的字段语义） | 需要真后端的链路（AO/Service 联网） |

**判定标准**：能在进程内 import + 调用、不依赖真后端 → 单测。需要 HTTP / 后端 → API 测试。

> `unit_tests/` 在 `tests/` 之外，**不触发** `tests/conftest.py` 的 session 级 fixture（如登录鉴权，无需后端），可独立快速跑（如 `pytest unit_tests/`）。
> 根 `conftest.py` 的 `env_config` 是**懒加载**：单测不请求它、也不挂 `requires` 时不会读取 `config/environments.yaml` / 环境密钥，`pytest unit_tests/` 保持零环境依赖。

## 写法约定

- 文件 `test_<module>.py` 镜像被测模块：`test_assertions.py` ↔ `assert_utils.py`、`test_fake.py` ↔ `fake.py`。
- **无独立 conftest**——用根 `conftest.py` 的 session fixtures（fake/faker 等）；多数单测自建对象即可，不依赖 fixture。
- 纯逻辑 `assert`；异常路径 `pytest.raises(..., match=...)`。
- Allure 分层用 **`@allure.suite` + `@allure.sub_suite`**（**禁** Epic/Feature/Story——那是 API 测试的分层）；`@allure.title` 中文必填（lint P01 对 `unit_tests/` 只校验 title，id/severity 是 API 测试要求）。
- **禁** `@pytest.mark.api/flow`；可挂 `@pytest.mark.unit`。
- **永不联网**：需要 HTTP 响应时**构造假的**（如 `httpx.Response(200, json={...})`），不发真请求。

## 三类范式模板

### 范式一：简单纯函数（函数式，无类）

```python
def test_resolve_path_dict():
    from utils.assert_utils import _resolve_path
    data = {"user": {"code": "U1"}}
    assert _resolve_path(data, "user.code") == "U1"
```

### 范式二：异常路径（pytest.raises + match）

```python
def test_get_or_raise_missing():
    ctx = SomeContext()
    with pytest.raises(SomeException) as exc:
        ctx.get_or_raise("ghost")
    assert exc.value.error_code == "CTX_001"
```

### 范式三：契约回归（**核心**——独立计算期望值）

> 测一侧独立算出期望值，**禁复用被测模块的私有实现**（否则是「代码验证自己」，永远 pass，掩盖 bug）。

```python
def test_unique_int_code_length():
    fake = FakeBuilder()
    code = fake.generate_unique_int_code(int_length=8)
    # 期望值由本测试独立计算（len + isdigit），不复用 Fake 内部逻辑
    assert isinstance(code, str) and len(code) == 8 and code.isdigit()
```

## 与 api / flow 测试差异

| 维度 | unit_tests | tests/（API） |
| --- | --- | --- |
| 依赖后端 | ❌ | ✅（session 级 fixture 登录） |
| 触发 session fixture | ❌（在 tests/ 外） | ✅ |
| Allure 分层 | suite/sub_suite | Epic/Feature/Story |
| marker | unit | api/flow 等 |
| 覆盖率意义 | ✅ 进程内，真实 | ❌ 打外进程后端，无意义 |

## 测试工具链（强制 uv + ruff）

团队统一 **uv + ruff + pytest**：

- 测试命令一律 `uv run pytest unit_tests/`；测试依赖放 `[dependency-groups] dev`（pytest / pytest-cov / ruff / mypy）。
- **禁**新项目用 poetry / pip / black / isort / flake8；存量项目必须迁移到 uv + ruff（配置与迁移步骤见 `python:python-quality-gates` 的 `references/pyproject-template.md` 与 `references/legacy-black-migration.md`）。迁移完成前可临时 `poetry run pytest` / `pytest`，但列为阻塞项，不得作为终态。

## pytest-cov 覆盖率集成

**核心洞察：只对 `unit_tests/` 开 `--cov`。** API/flow 测试打的是**外进程后端**，coverage.py 测不到，数字会误导。

在 `pyproject.toml` 配 `[tool.coverage.*]`：`source` 指向要测的纯逻辑包、`branch = true`、`omit` 掉 tests/ 与 conftest。

```bash
# 基本用法：跑 unit_tests 并出覆盖率
uv run pytest unit_tests/ --cov --cov-report=term-missing

# HTML 报告
uv run pytest unit_tests/ --cov --cov-report=html
open htmlcov/index.html

# 设阈值门禁（按模块类型定）
uv run pytest unit_tests/ --cov --cov-fail-under=80
```

阈值参考（`fail_under`）：
- 纯逻辑工具（断言辅助/上下文/文件工具）：≥90%。
- 基础设施（API 客户端/重试）：≥80%（重试分支难全覆盖）。
- 业务 ao/models：不强制（靠 API 测试覆盖，单测只测基类逻辑）。

> `--cov` **不要**加进 `addopts` 常驻——只在需要覆盖率时显式传，避免每次跑都拖慢。

## Checklist

- [ ] 文件 `test_<module>.py` 镜像被测模块，放 `unit_tests/`。
- [ ] 纯逻辑、不联网、不触发 session 级 fixture。
- [ ] 异常路径用 `pytest.raises(match=...)`；契约回归独立算期望值。
- [ ] Allure 用 suite/sub_suite + 中文 title；无 api/flow marker。
- [ ] 覆盖率只在 `unit_tests/` 开 `--cov`。

## 落地方式

项目特化（被测模块清单、既有 `unit_tests/` 的组织与范式）由 agent 运行时 Grep 项目现状——已有单测目录则镜像其组织，没有则按本 skill 三范式从零起。
