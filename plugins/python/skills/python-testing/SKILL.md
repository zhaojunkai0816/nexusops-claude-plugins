---
name: python-testing
description: "Python 后端测试规范（FastAPI + pytest）：fixture 分层、数据库每例事务回滚、respx 打桩、polyfactory/time-machine。当用户要「Python 测试怎么写、pytest fixture、FastAPI 测试、TestClient、mock 外部请求、测试数据库、异步测试、pytest-asyncio、覆盖率、契约测试」，或提到 Python 后端测试时使用。"
user-invocable: false
paths:
  - "**/tests/**/*.py"
  - "**/test_*.py"
  - "**/conftest.py"
---

# python-testing —— Python 后端测试

测试驱动纪律查 `tdd:tdd-method`，接口自动化框架（AO 四层、Allure、BDD）查 `autotest:pytest-api-autotest`。

## 一、测试分层

| 层 | 测什么 | 依赖 |
| --- | --- | --- |
| 单元 | 纯函数、领域规则、校验器 | 无 IO，全 mock/fake |
| 集成 | service + repository + 真实 DB、路由 + DB | 测试数据库 |
| 契约 | 响应结构与 OpenAPI 一致 | 应用实例（可无 DB） |
| 外部 | 第三方 HTTP 客户端适配 | respx 打桩 |

- 核心业务规则必须有单元测试，跨层行为用集成测试。
- 禁所有测试都起完整应用连真库。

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

- `scope="session"` 只给无状态、创建昂贵的资源（应用实例、连接池）。
- DB session 用 `function` scope + 事务回滚，保证测试隔离。
- fixture 依赖链 `client` → `app` → `settings`。
- 不在 fixture 里做业务断言。
- `httpx.ASGITransport` 不执行 FastAPI 的 `lifespan`。
- 依赖 lifespan 初始化资源的测试，切换策略查「隔离与资源 fallback」表。

## 三、数据库测试：每例事务回滚

```python
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.config import settings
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

- 每个测试跑在独立事务里，结束 rollback。
- 应用依赖用 `app.dependency_overrides[get_session] = lambda: db_session` 注入测试 session。
- 被测代码内部 commit 会提交外层事务，导致回滚失效。
- 测试库与开发库物理隔离，禁指向开发或生产库。

## 四、隔离与资源 fallback

| 场景 | 做法 |
| --- | --- |
| 需 commit 后才可见（唯一约束冲突等） | 嵌套事务 savepoint |
| 被测代码强制 commit | 改用 savepoint，或 truncate 策略集成测试 |
| 依赖 lifespan 初始化的资源 | `LifespanManager` 包住，或测试内显式建资源 |
| 跨库写入 | 各库独立事务测，不假设跨库回滚 |
| 测试库连到开发/生产库 | 物理隔离独立库名或实例 |

- 需验证跨库失败一致性时，用 truncate 集成测试注入第二库失败，断言补偿 / 对账逻辑。

## 五、接口测试

```python
async def test_create_user_returns_201(client: AsyncClient):
    resp = await client.post("/api/v1/users", json={"username": "alice", "email": "a@example.com", "password": "secret123"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["username"] == "alice"
    assert "password" not in body
```

- 断言响应契约（状态码、字段、错误 code），不只断言 200。
- 负向用例必写缺字段 422、未认证 401、无权限 403、不存在 404、冲突 409。
- 用 `dependency_overrides` 替换认证/DB 依赖，不 mock 整个路由。

## 六、外部依赖打桩

```python
import respx
from httpx import Response


@respx.mock
async def test_fetch_profile_handles_timeout(client):
    respx.get("https://upstream.example.com/profile/1").mock(return_value=Response(200, json={"id": 1}))
    ...
```

- HTTP 一律 `respx` 打桩，禁在测试里打真实外网。
- 打桩覆盖失败路径：超时、5xx、非法 JSON。
- 不 mock 被测代码自身的内部函数。
- mock 边界只限外部 HTTP、时钟、随机数。

## 七、时间与数据工厂

- 时间相关逻辑用 `time-machine` 冻结时间，不用 `sleep` 等真实时间。
- 测试数据用 `polyfactory` 的 `ModelFactory`，随机数/ID 用可注入 provider 固定。

## 八、异步测试

- `pytest-asyncio` 用 `asyncio_mode = "auto"`（配置见 `project:project-scaffold` 工程标准）。
- 不在测试里 `asyncio.run()` 套已有事件循环。
- `pytest-asyncio >= 0.24` 才支持 `loop_scope`。
- session 级 async fixture 必须显式声明 `loop_scope="session"`，否则拿到不同事件循环。
- 报事件循环冲突时先核对 fixture 的 `loop_scope` 与 pytest-asyncio 版本。
- 并发行为测试用 `asyncio.gather` 触发真实交错，配合锁/幂等断言。

## 九、覆盖率与断言质量

- `pytest --cov=src --cov-report=term-missing`，看未覆盖分支而不是只看百分比。
- 无断言、镜像断言（把实现又写一遍）、只断言不抛异常都算无效测试。
- 每个测试至少一个行为断言。
- 新增代码用 `diff-cover` 看增量覆盖率。
- 核心业务分支必须有覆盖。
- 变异测试（`mutator` 等）作为抽查手段，不要求全绿。

## 十、契约测试（可选）

- 启动应用导出 `openapi.json` 与基线 diff，字段删除/类型变更直接失败。
- 或用 `schemathesis` 按 OpenAPI 自动生成属性测试，覆盖参数边界。
- 契约测试放 CI，与集成测试分开跑，不依赖数据库。

## 十一、工具链

工具链基线 uv + ruff + pytest，配置以 `project:project-scaffold` 的 pyproject 模板为准。

```bash
uv run pytest                     # 全量
uv run pytest tests/unit          # 单元层
uv run pytest -m integration      # 集成层
uv run pytest --cov=src --cov-report=term-missing
```

- 测试依赖放 `[dependency-groups] dev`，清单以 pyproject 模板为准。
- 测试特有依赖：respx、polyfactory、time-machine、asgi-lifespan。
- uv 是强制基线，存量 poetry / pip 项目按 `project:project-scaffold` 迁移。
- 迁移完成前 `poetry run pytest` 列为阻塞项，不作终态。
- CI 与本地跑同一条命令：`uv sync --frozen && uv run pytest`。
- 测试目录开 `PT` 规则，配 per-file-ignores（片段见 `project:project-scaffold`）。
- `S105` / `S106` 的假密码、假 token 是固定装置，只做 per-file 豁免。
- 禁为测试全局 ignore `PT` / `S101`，生产代码的 `assert` 仍要拦。

## 十二、用例与需求追踪（ID 纪律）

- 测试模块与用例 docstring 首行写清完整需求 ID，如 `"""ORDER-003-AC5 未读不可删"""`。
- 一条用例覆盖多条 AC 时全部列出。
- ID 写全（域前缀），禁裸 `AC5` / `§4.1` / 过程语言（二轮 / 拍板 / 待确认），不写 URL / 链接。
- 需求 → 用例的追溯矩阵由 docstring 的 ID 汇总生成，不手维护第二份。
