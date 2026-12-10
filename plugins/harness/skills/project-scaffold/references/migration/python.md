# 迁移：Python

基线见 [standards/python.md](../standards/python.md)。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

- Python 3.12 → 3.13，三处配置同改：
  - `requires-python = ">=3.13"`。
  - `ruff target-version = "py313"`。
  - `mypy python_version = "3.13"`。
  - `.python-version` 写 `3.13`。
  - Dockerfile 两阶段 `python:3.13-slim`。
  - `uv lock` 重算。
- 工具链：ruff `0.17.4`（pre-commit rev 同步）、pre-commit-hooks `v6.0.0`、mypy `2.4.1`、uv `0.13.7`。
- 测试 / 依赖目标版本：pytest `9.2`、pytest-asyncio `1.4`、pytest-cov `7.1`、polyfactory `3.5`。
  - 另有 redis `8.1`、structlog `26.1`、gunicorn `26`。
  - 逐项改 `[dependency-groups] dev` / `[project.dependencies]` 后 `uv lock`。
- 注释门（必补）：ruff `D` 未开 → 按 [standards/python.md](../standards/python.md) 二.2 注释门补齐。
  - `select = ["D"]` + `convention = "google"` + 中文 ignore。
  - ignore 清单：`D400` / `D415` / `D105` / `D107` / `RUF001-003`。
  - `__init__.py` 豁免 `D104`。
  - 补齐后 `uv run ruff check .` 零错。
- 冒烟：`uv sync --frozen` → `ruff format --check .` → `ruff check .`。
  - `mypy src` → `pytest`。
