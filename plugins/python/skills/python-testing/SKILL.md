---
name: python-testing
description: Python 后端测试规范（FastAPI + pytest）：fixture 分层、TestClient/httpx、dependency_overrides、数据库每例事务回滚、respx 打桩、polyfactory、time-machine、单元/集成/契约边界、coverage 与断言质量。当用户要「Python 测试怎么写、pytest fixture、FastAPI 测试、TestClient、httpx 测试、mock 外部请求、respx、测试数据库、异步测试、pytest-asyncio、覆盖率、契约测试」，或提到 Python 后端测试时使用。不要用于：pytest 自动化框架/AO 四层/Allure 用例体系（查 autotest:pytest-api-autotest）、TDD 方法论本身（查 tdd:tdd-method）、UI 测试（查 autotest:playwright-ui-autotest）、Java 单测（查 java:junit）。
user-invocable: false
paths:
  - "**/tests/**/*.py"
  - "**/test_*.py"
  - "**/conftest.py"
---

# python-testing —— Python 后端测试

本 skill 管 **FastAPI 服务端测试的写法与边界**（单元 / 集成 / 契约）；测试驱动纪律归 `tdd:tdd-method`，接口自动化框架（AO 四层、Allure、BDD）归 `autotest:pytest-api-autotest`，两者不重复。

## 一、测试分层

| 层 | 测什么 | 依赖 | 速度 |
| --- | --- | --- | --- |
| **单元** | 纯函数、领域规则、校验器 | 无 IO，全部 mock/fake | 毫秒级 |
| **集成** | service + repository + 真实 DB、路由 + DB | 测试数据库 | 百毫秒~秒级 |
| **契约** | 响应结构与 OpenAPI 一致 | 应用实例（可无 DB） | 秒级 |
| **外部** | 第三方 HTTP 客户端适配 | respx 打桩 | 毫秒级 |

- 核心业务规则必须有单元测试；跨层行为用集成测试；不要所有测试都起完整应用连真库。
- 一个测试只验证一个行为；测试名写清「场景 + 期望」。
- 测试数据用 factory，不手写一大坨字典。

## 二、fixture 分层

```python
# tests/conftest.py
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import create_app


@pytest.fixture(scope="session")
def app():
    return create_app()


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
```

- `scope="session"` 只给真正无状态、创建昂贵的资源（应用实例、连接池）。
- DB session 用 `function` scope + 事务回滚，保证测试隔离。
- fixture 依赖链清晰：`client` → `app` → `settings`；不要在 fixture 里做业务断言。
- **lifespan 注意**：`httpx.ASGITransport` 不会自动执行 FastAPI 的 `lifespan`；测试依赖 lifespan 初始化的资源（连接池/client）时，用 `asgi-lifespan` 的 `LifespanManager` 包住，或在测试里显式建立所需资源。

## 三、数据库测试：每例事务回滚

```python
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models.base import Base


@pytest.fixture(scope="session", loop_scope="session")
async def engine():
    engine = create_async_engine(settings.test_database_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(engine):
    async with engine.connect() as conn:
        trans = await conn.begin()
        session = AsyncSession(bind=conn, expire_on_commit=False)
        try:
            yield session
        finally:
            await session.close()
            await trans.rollback()
```

- 每个测试跑在独立事务里，结束 rollback——比 drop/create 快一个数量级。
- 应用依赖用 `app.dependency_overrides[get_session] = lambda: db_session` 注入测试 session。
- `pytest-asyncio >= 0.24` 才支持 `loop_scope`；session 级 async fixture 必须显式声明 `loop_scope="session"`，否则会拿到不同事件循环报错。
- 测试库与开发库物理隔离（独立库名/独立实例），**禁止**指向开发或生产库。
- 需要 commit 才可见的逻辑（如唯一约束冲突）在测试里用嵌套事务/savepoint，或单独用 truncate 策略的集成测试。

## 四、接口测试

```python
async def test_create_user_returns_201(client: AsyncClient):
    resp = await client.post("/api/v1/users", json={"username": "alice", "email": "a@example.com", "password": "secret123"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["username"] == "alice"
    assert "password" not in body
```

- 断言**响应契约**（状态码、字段、错误 code），不只断言 200。
- 负向用例必写：缺字段 422、未认证 401、无权限 403、不存在 404、冲突 409。
- 不依赖测试执行顺序；每个用例自备数据。
- 用 `dependency_overrides` 替换认证/DB 依赖，不 mock 整个路由。

## 五、外部依赖打桩

```python
import respx
from httpx import Response


@respx.mock
async def test_fetch_profile_handles_timeout(client):
    respx.get("https://upstream.example.com/profile/1").mock(return_value=Response(200, json={"id": 1}))
    ...
```

- HTTP 一律 `respx` 打桩，**禁止**测试里打真实外网。
- 打桩要覆盖失败路径：超时、5xx、非法 JSON。
- 不要 mock 被测代码自身的内部函数（测了个寂寞）；mock 边界（外部 HTTP、时钟、随机数）。

## 六、时间与数据工厂

- 时间相关逻辑用 `time-machine` 冻结时间，不用 `sleep` 等真实时间。
- 测试数据用 `polyfactory` 的 `ModelFactory`，字段按需覆盖；避免手写大字典漂移。
- 随机数/ID 生成用可注入的 provider，测试里固定。

## 七、异步测试

- `pytest-asyncio` 的 `asyncio_mode = "auto"`（见 `python:python-quality-gates` 模板），async 测试直接写 `async def`。
- 不要在测试里 `asyncio.run()` 套已有事件循环。
- 并发行为测试用 `asyncio.gather` 触发真实交错，配合锁/幂等断言。

## 八、覆盖率与断言质量

- `pytest --cov=src --cov-report=term-missing`，看未覆盖分支而不是只看百分比。
- **覆盖率不等于测试有效**：无断言、镜像断言（把实现又写一遍）、只断言不抛异常，都算无效测试。每个测试至少一个「行为断言」。
- 新增代码用 `diff-cover` 看增量覆盖率；核心业务分支必须有覆盖。
- 变异测试（`mutator` 等）作为抽查手段，不要求全绿。

## 九、契约测试（可选）

- 启动应用导出 `openapi.json`，与基线 diff；字段删除/类型变更直接失败。
- 或用 `schemathesis` 按 OpenAPI 自动生成属性测试，覆盖参数边界。
- 契约测试放 CI，与集成测试分开跑（不依赖数据库）。

## 十、测试的工具链

工具链基线是 **uv + ruff + pytest**，完整配置以 `python:python-quality-gates` 的 [`references/pyproject-template.md`](../python-quality-gates/references/pyproject-template.md) 为唯一真相源，本节只写测试场景的接线，不重复配置全文。

### 1. 执行命令

```bash
uv run pytest                     # 全量
uv run pytest tests/unit          # 单元层
uv run pytest -m integration      # 集成层
uv run pytest --cov=src --cov-report=term-missing
```

- 测试依赖放 `[dependency-groups] dev`：`pytest` / `pytest-asyncio` / `pytest-cov` / `respx` / `polyfactory` / `time-machine` / `asgi-lifespan` / `ruff` / `mypy`。
- **强制 uv 作为团队基线**。存量 poetry / pip 项目必须迁移：按 `python:python-quality-gates` 的迁移说明切到 uv（`uv init` → `uv add --dev ...` → `uv lock`）；迁移完成前可临时用 `poetry run pytest` / `pytest` 执行，但列为阻塞项，不得作为终态。
- CI 与本地跑同一条命令（`uv sync --frozen && uv run pytest`），避免「本地绿 CI 红」。

### 2. ruff 测试规则

- `PT`（pytest 风格）规则在测试目录**必须开**，抓 `assert` 误用、fixture 写法、参数化写法等。
- 测试目录**必须**配 per-file-ignores（完整片段见 quality-gates 模板）：

```toml
[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "S105", "S106", "PLR2004"]
"unit_tests/**" = ["S101", "S105", "S106", "PLR2004"]
```

| 忽略 | 理由 |
| --- | --- |
| `S101` | `assert` 是 pytest 的断言本体，不是「生产代码用 assert」 |
| `S105` / `S106` | 测试里的假密码/假 token 是固定装置，不是真实凭据 |
| `PLR2004` | 断言里的魔法值可读性更好（仅 `PLR` 规则族启用时生效） |

- **禁**为测试全局 ignore `PT` / `S101`——per-file 精确到测试目录；生产代码的 `assert` 仍要被拦。
- 测试代码同样过 `mypy`（`uv run mypy src tests`）；fixture 动态类型确难标注时局部 ignore 并写原因。

## 十一、自查

- [ ] 核心业务规则有单元测试，跨层行为有集成测试，分层不过度。
- [ ] fixture scope 合理，DB 测试每例隔离（事务回滚或 truncate）。
- [ ] 接口测试覆盖正向 + 负向（422/401/403/404/409）。
- [ ] 外部 HTTP 全部 respx 打桩，含失败路径。
- [ ] 无真实 sleep，时间用 time-machine 冻结。
- [ ] 每个测试有行为断言，无镜像断言/空断言。
- [ ] 测试库与开发/生产库物理隔离。
- [ ] 测试用 `uv run pytest` 执行（存量 poetry/pip 项目已列迁移项，未长期固化旧方式）。
- [ ] 用例 docstring 带完整需求 ID（无裸 `AC5` / `§4.1` / 过程语言）。

## 十二、用例与需求追踪（ID 纪律）

- 测试模块 / 用例 docstring 首行写清对应的完整需求 ID（如 `"""ORDER-003-AC5 未读不可删"""`）；一条用例覆盖多条 AC 时全部列出。
- ID 写全（域前缀），禁裸 `AC5` / `§4.1` / 过程语言（二轮 / 拍板 / 待确认），不写 URL / 链接。
- 需求 → 用例的追溯矩阵由 docstring 的 ID 汇总生成，不手维护第二份。
- [ ] 测试目录 per-file-ignores 已配置（`S101/S105/S106/PLR2004`），未全局 ignore `PT`/`S101`。
