# pyproject 全文模板（新项目）

Python 3.13 + uv + ruff + mypy + pytest + import-linter。按项目实际改 `name` / `description` / 依赖，其余照抄。所有工具配置只此一处，禁止再建 `setup.cfg` / `.flake8` / `mypy.ini`。

完整文件：[`assets/python/pyproject.toml`](../../assets/python/pyproject.toml)。

## 配套 `.pre-commit-config.yaml` 与机检脚本

配套段原样拷贝（块注释与镜像 URL 不剥不改），`scripts/check_ruff_pin.py` 随配套段落 `scripts/`。

完整文件：[`assets/python/.pre-commit-config.yaml`](../../assets/python/.pre-commit-config.yaml)。

`scripts/check_ruff_pin.py`（`ruff-pin-sync` 的机检实现，只依赖标准库）：

完整文件：[`assets/python/check_ruff_pin.py`](../../assets/python/check_ruff_pin.py)。

脚本受项目自身 ruff 门约束（无 print 走 `sys.exit`、模块与函数带 docstring），升级 ruff 时 pin 与 rev 同一提交一起改，机检拦漏改。

## 配套 CI 命令（与本地 Gate 逐字一致）

```bash
uv sync --frozen
uv run ruff format --check .
uv run ruff check .
uv run mypy src tests
uv run lint-imports
uv run pytest
uv run deptry .
uv run pip-audit
```

## 调整说明

- 同步 FastAPI：去掉 `sqlalchemy[asyncio]` / `asyncpg`，换 `psycopg[binary]`；`asyncio_mode` 不设。
- 库项目：`[project]` 加 `readme` / `license` / `classifiers`，`requires-python` 可放宽；依赖版本用兼容范围。
- ruff 版本升级：`dependency-groups` 与 pre-commit `rev` 同一提交一起改（`ruff-pin-sync` 机检拦漏改），跑全量确认零 diff。
