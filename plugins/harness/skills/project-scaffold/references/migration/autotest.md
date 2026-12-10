# 迁移：autotest

基线见 [standards/autotest.md](../standards/autotest.md)。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

- pytest `9.2`、pytest-bdd `9.0`、pytest-check `2.10`、allure-pytest `2.16`。
- faker `40`、requests `2.34`、ruff `0.17.4`、pre-commit `4.x`。
- Python 版本与工具链同 Python 迁移（3.13）。
- 冒烟：`uv sync --frozen` → `ruff check .` → `pytest --collect-only` → 后端未起时 SKIPPED 全绿。
