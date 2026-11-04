# Python 依赖基线（must-use / 可选 / 禁）

新增任何第三方包前对照本表；评审时逐条过「准入清单」。目标是**少而稳**：每个领域一个主选，避免同类工具并存。

## 一、按领域选型

| 领域 | 必须用 | 质量保证点 | 禁 / 替代 |
| --- | --- | --- | --- |
| 包与项目管理 | **uv** | `uv.lock` 可复现、`uv sync --frozen`、解析快 | 新项目禁 poetry / pip / 无锁 requirements；存量 poetry/pip **必须迁移到 uv**（迁移期可临时保留，不得作为终态） |
| Lint/格式化 | **ruff** | 格式 + lint + import 排序一个工具，规则族精确可配 | 新项目禁 black+isort+flake8 三件套并存 |
| 类型检查 | **mypy**（strict） | CI 门禁；pydantic 插件理解模型 | 禁 pyright + mypy 混用（选一个，mypy 与 pydantic 生态更顺） |
| Web 框架 | **FastAPI** | 类型驱动 OpenAPI，Depends 注入，边界模型即契约 | 禁 Flask / Django / Litestar（团队 Python 服务端统一 FastAPI） |
| 校验/配置 | **pydantic v2 + pydantic-settings** | 入口/出口/配置统一模型，缺项启动即失败 | 禁裸 dict 跨层、禁散读 os.environ |
| ORM/迁移 | **SQLAlchemy 2.0 typed + Alembic** | `Mapped[]` 类型化、`alembic check` 查漂移 | 禁裸 SQL 拼接、禁其他 ORM |
| DB 驱动 | **psycopg 3**（同步）/ **asyncpg**（异步） | 官方维护、类型友好 | 新项目禁 psycopg2-binary |
| HTTP 客户端 | **httpx** | sync/async 同一套 API，强制 timeout | async 路径禁 requests；禁 aiohttp/httpx 混用 |
| 重试 | **tenacity** | 声明式 backoff/jitter，避免手写 while | 禁手写重试循环 |
| 日志 | **stdlib logging + structlog** | 统一门面、结构化、contextvars 带 trace_id | 禁 print；禁 f-string 当日志模板；二者选一为主，不混用 |
| 缓存 | **redis**（含 asyncio 客户端） | 官方客户端，async 原生 | 禁 pickle 做缓存序列化（RCE 面） |
| 认证/密码 | **PyJWT** + **argon2-cffi** | 维护活跃、无历史包袱 | 禁 python-jose / passlib（维护停滞）、禁 pycrypto |
| 加密 | **cryptography** | 维护活跃、算法齐全 | 禁自实现加密、禁 ECB |
| 测试 | **pytest + pytest-asyncio + pytest-cov** | 事实标准组合 | 禁 unittest 为主干 |
| 测试增强 | **respx**（HTTP mock）/ **polyfactory**（工厂）/ **time-machine**（时间冻结） | 各领域标准件，避免手写 mock/工厂 | 禁 unittest.mock 满天飞、禁手写对象工厂 |
| 契约测试 | **schemathesis**（可选） | 按 OpenAPI 自动生成属性测试，契约不破 | — |
| 结构 | **import-linter** | 分层写成契约，CI 强制 | — |
| 依赖审计 | **pip-audit + deptry** | CVE + 幽灵/缺失依赖 | — |
| 可观测 | **opentelemetry-instrumentation-\\*** + **prometheus-fastapi-instrumentator**（可选） | 标准埋点，不自造 | — |
| 运行时 | **uvicorn**（开发）/ **gunicorn + UvicornWorker**（生产） | 官方推荐组合 | 禁开发服务器直接上生产 |
| 任务队列 | **arq / celery**（按需） | 明确的重任务边界 | 禁「后台线程 + 内存队列」当生产队列 |

## 二、新依赖准入清单（逐条过，任一不过就问用户）

1. **标准库能替代吗**？能就不引（`asyncio` / `contextvars` / `dataclasses` / `zoneinfo` 常被忽略）。
2. **近 12 个月有发布吗**？无维护的包是负债。
3. **License 兼容吗**？服务端避开 GPL/AGPL（团队分发场景），MIT/Apache/BSD 优先。
4. **带 `py.typed` 吗**？没有类型标记的包会让 mypy 整段退化成 `Any`。
5. **async 路径支持吗**？async 服务里引同步库，等于每个请求阻塞一个线程。
6. **`pip-audit` 干净吗**？有未修 CVE 的包不引。
7. **传递依赖多吗**？为一个小功能拖进十几个包，升级与审计成本都转移给你。
8. **有明确退出路径吗**？封装在项目自己的 adapter 后面，未来能换。

## 三、版本写法

- 应用/服务：`>=x.y,<next-major`，锁在 `uv.lock`。
- 库：`>=x.y` 放宽，让下游解析。
- **禁**无上限宽版本进服务（`>=x` 单独用），大版本破坏性升级会静默进来。
- **禁** `*` / `latest` / 直接引用 git 分支（除非临时排查并在 PR 里标 TODO 与回退）。

## 四、审查信号

- 新增依赖未见 `uv.lock` 变更 → 环境不可复现。
- `pyproject.toml` 有依赖但代码未 import、或 import 了未声明 → `deptry` 会抓，评审也看。
- 同一领域出现两个同类包（requests + httpx、black + ruff、python-jose + PyJWT）→ 要求收敛为一个。
- 依赖直接 import 散落各处，没有 adapter 隔离 → 换库时改不动。
