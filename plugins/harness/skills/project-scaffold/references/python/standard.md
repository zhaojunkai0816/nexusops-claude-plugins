# Python + FastAPI 工程标准

> 仅覆盖 FastAPI 后端栈。管「初始化用什么、钉什么版本、必配什么、工具链纪律」；编码方法论（How）归 `python:` 插件，本文件单向引用不复制。完整 pyproject 模板查 [pyproject-template.md](pyproject-template.md)。

> 工具链强制：Python 项目统一 uv + ruff + pytest。禁新项目用 poetry / pip / black / isort / flake8；存量项目必须按 [legacy-black-migration.md](legacy-black-migration.md) 迁移到 uv + ruff（可分阶段，但不得作为终态长期保留）。

## 一、版本基线

| 类别 | 组件 | 版本基线 |
| --- | --- | --- |
| 运行时 | Python | 3.13 |
| 包管理 | uv | 最新稳定版，`uv.lock` 进 git |
| Web | FastAPI | `>=0.115,<1` |
| ASGI server | uvicorn | `>=0.34,<1` |
| 生产 server | gunicorn（UvicornWorker） | `>=26,<27` |
| 校验/配置 | pydantic / pydantic-settings | `>=2.10,<3` / `>=2.7,<3` |
| ORM | SQLAlchemy | `>=2.0.36,<3`（typed） |
| 迁移 | Alembic | `>=1.14,<2` |
| DB 驱动 | asyncpg（异步）/ psycopg 3（同步） | `>=0.30,<1` / `>=3.2,<4` |
| HTTP 客户端 | httpx | `>=0.28,<1` |
| 重试 | tenacity | `>=9,<10` |
| 日志 | structlog | `>=26.1,<27` |
| 缓存 | redis | `>=8.1,<9` |
| 认证 | PyJWT + argon2-cffi | JWT `>=2.10,<3` / argon2 `>=23,<25` |
| Lint/格式 | ruff | 单一 pin（与 pre-commit rev 同版本） |
| 类型 | mypy | `>=2.4,<3`，strict |
| 测试 | pytest / pytest-asyncio / pytest-cov | `>=9.2,<10` / `>=1.4,<2` / `>=7.1,<8` |
| 测试增强 | respx / polyfactory / time-machine | `>=0.22,<1` / `>=3.5,<4` / `>=2.16,<3` |
| 结构/依赖门禁 | import-linter / pip-audit / deptry | `>=2.2,<3` / `>=2.7,<3` / `>=0.22,<1` |
| 提交钩子 | pre-commit | `>=4,<5` |

选型理由与「必须用/禁」全表查 [dependency-baseline.md](dependency-baseline.md)；新增任何第三方包先过该准入清单。

## 二、必配清单（硬要求）

以下七项为硬要求，逐项对表落盘：

### 二.1 包管理与项目元数据

- `pyproject.toml`：`[project]` 声明 `requires-python = ">=3.13"` 与依赖；`[dependency-groups] dev` 放开发依赖。
- `uv.lock` 进 git，CI 与镜像用 `uv sync --frozen`。
- `.python-version` 写 `3.13`（uv/pyenv 识别）。
- 禁 `requirements.txt` 与 `pyproject.toml` 双份依赖，禁 poetry/pip 作为新项目包管理。存量 poetry/pip 项目必须迁移到 uv（迁移完成前列为阻塞项，不得作为终态）。

### 二.2 工具配置（全部在 pyproject）

- 单一真相源纪律：
  - 行宽只在 `[tool.ruff] line-length` 一处定义（format 与 check 共用）。
  - Python 版本三处同值（`[project] requires-python`、`[tool.ruff] target-version`、`[tool.mypy] python_version`），升级版本时三处一起改。
  - 依赖声明只在 `[project.dependencies]` / `[dependency-groups]`，由 `uv.lock` 锁死，禁手改 lock、禁 `pip install` 改环境后不落 pyproject。
  - 测试 / 开发依赖用 dependency-groups 不进生产依赖，工具配置全部 pin 在 `[dependency-groups] dev`（CI 与本地装同一份）。
- `[tool.ruff]`：`line-length = 120`、`target-version = "py313"`；完整规则清单、per-file-ignores 与中文项目豁免以 [pyproject-template.md](pyproject-template.md) 为准，规则按「能稳定抓真问题」选，不追求数量。
  - 注释门（必配）：ruff `D`（`[tool.ruff.lint.pydocstyle] convention = "google"`）随 `ruff check` 强制，模块 / 类 / 公开函数与方法必须有 docstring，不设保留偏离；存量缺失按 `/harness:harness-update` 强制补齐，未补齐即不合规。
    - 中文兼容 ignore `["E501", "RUF001", "RUF002", "RUF003", "D400", "D415", "D105", "D107"]`，`__init__.py` 豁免 `D104`。
    - 测试模块 `test_*.py` 豁免 `D102`/`D103`（测试函数名即规格），`conftest.py` 与 helper 模块不豁免。
  - ANN（全量注解）不默认开：mypy strict 已覆盖类型，ANN 噪音大。
- `[tool.mypy]`：`strict = true`、`plugins = ["pydantic.mypy"]`。纪律：
  - 边界必须有类型：函数签名、公开类属性、返回类型；内部局部变量允许推断。
  - `# type: ignore` 必须带错误码（如 `# type: ignore[arg-type]`）与一行原因，禁无理由 ignore；`warn_unused_ignores` 在 ignore 失效时报警兜底。
  - 边界禁 `Any`：外部数据（JSON、第三方返回值）先用 pydantic 模型收口再进业务层。
  - 测试也进类型检查（`mypy src tests`）；确因 fixture 动态性难标注的用 pytest 插件类型或局部 ignore。
  - 第三方库缺类型优先找 `types-*` 包；`ignore_missing_imports` 只对该模块开，不开全局。
- `[tool.pytest.ini_options]`：`asyncio_mode = "auto"`、markers（unit/integration/contract）、coverage 参数。
- `[tool.importlinter]`：分层契约 `app.api → app.service → app.repository → app.models`；`models` 作为最底层谁都能引，`api` 不被任何层引。新项目第一天就加，存量项目按现状先声明再逐步收紧，不一次性声明理想态把 CI 卡死。
- `[tool.coverage.*]`：source=src，排除 migrations / tests / 启动胶水；ratchet 不下降（CI 与基线比，低于即失败，基线只增不减），追「关键路径分支覆盖 + 不下降」不追 100%；无断言的执行也计入，断言质量配合变异测试（`code-quality:quality-metrics`）；新增代码用 `diff-cover` 单独看比全局数字更有约束力。
- 禁 `setup.cfg` / `.flake8` / `mypy.ini` 散落配置，禁 black + isort + flake8 与 ruff 并存。存量 black 项目必须迁移到 ruff（迁移路径见 [legacy-black-migration.md](legacy-black-migration.md)）。

### 二.3 目录骨架

```text
project/
├── pyproject.toml
├── uv.lock
├── .python-version
├── .env.example
├── .pre-commit-config.yaml
├── scripts/
│   └── check_ruff_pin.py    # rev-pin 同版本机检（pre-commit local hook 配套）
├── alembic.ini
├── Dockerfile
├── src/app/
│   ├── main.py              # create_app + lifespan + middleware
│   ├── config.py            # pydantic-settings
│   ├── api/
│   │   ├── deps.py
│   │   └── v1/
│   │       ├── __init__.py  # 汇总 router
│   │       └── health.py    # 健康检查（初始化唯一接口，无业务）
│   ├── service/
│   ├── repository/
│   ├── models/
│   │   ├── base.py          # Base + mixin
│   │   └── schemas.py       # pydantic 边界基类（业务模型由需求开发加）
│   ├── core/
│   │   ├── errors.py
│   │   └── logging.py
│   ├── clients/             # 外部 HTTP/缓存/消息适配器
│   └── db/
│       └── session.py       # engine + session factory
├── migrations/              # alembic（env.py 用 async 模板）
└── tests/
    ├── conftest.py
    ├── unit/
    └── integration/
```

初始化只落上述骨架、基础组件与 `health.py`；`service/`、`repository/`、业务模型与业务用例保持空目录（`.gitkeep`），不落 `users`/`todo` 之类示例业务代码。

### 二.4 配置与凭据

- `.env.example` 进 git（占位符），`.env` 进 `.gitignore`。
- 配置统一 `pydantic-settings` 的 `Settings`，字段带类型；密钥用 `SecretStr`。
- 生产配置从环境变量/密钥管理读，不读 `.env`。
- 禁真实凭据进 git。

### 二.5 pre-commit 与 CI

- `.pre-commit-config.yaml` 只做「快」的检查（ruff、文件卫生与 rev-pin 机检钩子，清单见 [pyproject-template.md](pyproject-template.md) 配套段）；mypy 与 pytest 放 CI，慢检查进 pre-commit 会让人绕钩子，闸门失效。
- 同构硬约束：pre-commit 的 ruff `rev` 与 `[dependency-groups] dev` 的 ruff 同一个 pin，漂移则本地绿 CI 红；`ruff-pin-sync` local hook 机检兜底，漂移即拦提交。
- 配套段原样拷贝：`.pre-commit-config.yaml` 与 `scripts/check_ruff_pin.py` 从 [pyproject-template.md](pyproject-template.md) 配套段原样拷贝（块注释与镜像 URL 不剥不改），升级 ruff 时 pin 与 rev 同一提交一起改。
- CI 是全量基线（不能只查改动），命令与本地全量逐字一致；本地内环只跑受影响集，交付前按全量触发条件再跑，不必逐字复刻 CI 全量：
  `uv sync --frozen && uv run ruff format --check . && uv run ruff check . && uv run mypy src tests && uv run lint-imports && uv run pytest && uv run deptry . && uv run pip-audit`
- 依赖门禁跑点：`uv lock --check` 每次 CI、改 pyproject 必跑；`uv sync --frozen` 用于 CI / 镜像构建（禁现场解析版本）；`pip-audit` CI + 新增 / 升级依赖时；`deptry` CI（抓「import 了但没声明」「声明了但没用」）。

### 二.6 Dockerfile 基线

```dockerfile
FROM python:3.13-slim AS builder
ARG UV_VERSION=0.13.7   # 随团队基线升级，禁 latest
COPY --from=ghcr.io/astral-sh/uv:${UV_VERSION} /uv /uvx /bin/
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY . .
RUN uv sync --frozen --no-dev

FROM python:3.13-slim
WORKDIR /app
RUN useradd --create-home --uid 1001 app
COPY --from=builder --chown=app:app /app /app
USER app
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000
CMD ["gunicorn", "app.main:app", "-k", "uvicorn.workers.UvicornWorker", "-w", "4", "-b", "0.0.0.0:8000"]
```

- 只 COPY 构建产物，多阶段；非 root；`uv sync --frozen` 保证可复现。
- 镜像源按团队环境配置（已在 `devops:docker` 统一规范），本文件不重复镜像清单。

### 二.7 测试基线

- `tests/conftest.py`：app / client / db_session fixture（见 `python:python-testing`「fixture 分层」节）。
- 测试库与开发/生产物理隔离，URL 走测试专用环境变量。
- 必配 `pytest-asyncio`（auto 模式）、`pytest-cov`；HTTP 打桩 `respx`；数据工厂 `polyfactory`；时间 `time-machine`。

## 三、按需清单（不强制）

- 缓存：redis（团队已有 Redis 时配）。
- 任务队列：arq / celery（确需异步重任务时）。
- 可观测：OpenTelemetry instrumentation + prometheus instrumentator（服务上线监控阶段）。
- 契约测试：schemathesis（API 契约要求严格时）。

## 对账扫描面

- 读 `pyproject.toml`、`uv.lock`、`alembic.ini`、ruff / mypy / pytest 配置与 `src/app` 目录骨架。
- 核对注释门：ruff `D` 是否已开。
- 出现 `poetry.lock`、`requirements.txt`、`setup.cfg`、`.flake8`、black 配置都是必须迁移信号。

## 冒烟验证

```bash
uv sync
uv run ruff format --check . && uv run ruff check .
uv run mypy src
uv run pytest --collect-only
uv run uvicorn app.main:app --port 8000 &
curl -fsS http://127.0.0.1:8000/health
uv run alembic upgrade head
```

通过标准：依赖安装成功、静态检查零错、测试可收集、健康接口 200、迁移可从零跑到 head。

## 专属红线

- 固定 uv + ruff，禁 poetry / pip / black / isort / flake8；存量必须迁移，不设保留偏离。
- 注释门 ruff `D` 必开，违规即 Gate2 红。
- 迁移按 [legacy-black-migration.md](legacy-black-migration.md)，配置以 [pyproject-template.md](pyproject-template.md) 为唯一真相源。

## Checklist

- [ ] Python 3.13 + uv + `uv.lock` 进 git（禁 poetry/pip 新项目，存量必须迁移）。
- [ ] pyproject 单一真相源，无散落 setup.cfg/.flake8/mypy.ini；无 black/isort/flake8 并存。
- [ ] ruff / mypy strict / pytest / import-linter / coverage 配置齐。
- [ ] 注释门齐：ruff `D` 已开（`convention = "google"` + 中文 ignore），模块 / 类 / 公开函数与方法 docstring 完整（测试模块 `test_*.py` 函数/方法豁免），`uv run ruff check .` 零错。
- [ ] 目录骨架按 api/service/repository/models/clients 落位。
- [ ] pydantic-settings 配置入口 + `.env.example` 占位符。
- [ ] pre-commit 配套段与 `check_ruff_pin.py` 原样拷贝（注释与镜像 URL 完整），rev 与 ruff pin 同版本且 `ruff-pin-sync` 在钩子清单内；CI 命令与本地 Gate 逐字一致。
- [ ] Dockerfile 多阶段、非 root、`uv sync --frozen`。
- [ ] 测试 fixture 基线齐（app/client/db_session）。
- [ ] 冒烟六项通过。
