# 存量项目迁移：black + isort + flake8 → ruff

> **本迁移是强制终态**：存量 black / isort / flake8 项目必须迁到 ruff；可分提交、分阶段，但不得长期停在旧工具链。迁移期间旧命令只作临时过渡，列为阻塞项。

适用：已有 `black` / `isort` / `flake8` 配置的存量 Python 项目。目标是把三套配置收口到 ruff，且**不改业务代码、不制造大 diff**。

## 一、迁移前检查

```bash
ruff --version
black --version
# 确认 ruff format 与 black 在项目配置下输出一致（先只读，不改文件）
ruff format --check . | tail -5
black --check . | tail -5
```

先记录当前基线：`git status` 干净、CI 全绿。迁移单独一个 `chore(tooling)` 提交，不与业务改动混在一起，方便回退。

## 二、四步迁移

### 1. 对齐格式（不换行为）

在 `pyproject.toml` 加：

```toml
[tool.ruff]
line-length = 120          # 与现有 black line-length 相同
target-version = "py313"   # 与现有 target-version 相同

[tool.ruff.format]
quote-style = "double"     # 与 black 默认一致
```

先只启用格式：`ruff format --check .`。若与 black 输出有差异（少数边界），按 ruff 输出统一一次，单独提交。

### 2. 接管 isort

```toml
[tool.ruff.lint]
select = ["I"]
```

`ruff check --select I --fix .` 应零 diff；isort 的 `profile=black` 本来就与 ruff 的 I 规则一致。确认后删 `[tool.isort]`。

### 3. 分批开 lint 规则

不要一次全开。按 SKILL.md 的规则族顺序，每批一个提交：

1. `E,W,F`（先修未定义名/未用 import）→ `ruff check --fix .`
2. `UP,I,B,SIM,C4,PERF` → 自动修 + 人工确认
3. `S,ASYNC,BLE,DTZ,T20,G,TRY,N,RUF,PLW,PT` → 这批会有真实告警，逐条判断是修还是精确 ignore

每批：`ruff check .` 全绿后再进下一批。**禁**为了让规则通过而全局 `ignore`；只能 per-file-ignores 或单行 `noqa: <code>` 并写原因。

### 4. 替换工具链

- `dependency-groups` 删 black/isort/flake8/flake8-docstrings，加 `ruff==<pin>`。
- `.pre-commit-config.yaml` 删 black/isort/flake8 钩子，换 `ruff` + `ruff-format`，`rev` 与依赖 pin 同版本。
- CI 命令换 `ruff format --check . && ruff check .`。
- 删 `.flake8` / `setup.cfg` 里的 flake8/isort 段 / `mypy.ini`（mypy 配置并入 pyproject）。
- README / AGENTS.md 的工具说明同步改。

## 三、中文 docstring 的 D 规则

`D`（docstring）默认开：模块 / 类 / 公开函数与方法必须有 docstring。中文项目按下列配置——中文句号与全角标点单独放宽，不改规则本体：

```toml
[tool.ruff.lint]
select = ["D"]
ignore = ["D415", "D105", "D107"]   # 中文句号 / 魔术方法说明并入类 docstring

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.per-file-ignores]
"__init__.py" = ["D104"]
```

全角标点项目另 ignore `RUF001/002/003`（与 D 无关，但同属中文误报源）。不要为了绕开误报把 `D` 全关——收紧 ignore 到具体规则，保留「缺 docstring」信号。

## 四、验证

```bash
uv sync
uv run ruff format --check .
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run pre-commit run --all-files
```

全部与迁移前行为一致（测试结果不变、无业务 diff），只剩工具配置与必要的格式统一改动。

## 五、回退

迁移提交是独立的 `chore(tooling)`，回退即 `git revert <sha>`。若已删旧配置，revert 会一并恢复；若旧配置在其他提交里删的，按提交顺序 revert。**不要**在迁移提交里夹带业务修改，否则无法干净回退。
