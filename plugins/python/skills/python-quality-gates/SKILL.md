---
name: python-quality-gates
description: Python 工程质量门禁方法论：pyproject 单一真相源、ruff 规则族（格式+lint+import 排序+docstring 门一把梭）、mypy strict、pre-commit 与 CI 同构、coverage ratchet、import-linter 分层契约、pip-audit/deptry 依赖门禁、Gate1-4 命令与排障、存量 black 四件套迁移。当用户要「Python 工程质量、配置 ruff、docstring 门、ruff D 规则、docstring 规范、配置 mypy、配置 pre-commit、配置 CI、类型检查、coverage 门禁、依赖审计、import-linter、black 迁移 ruff、Python Gate 怎么跑」，或提到 Python 代码质量、Python 工程规范时使用。不要用于：具体业务编码方法论（查 python:python-coding-method）、pytest 用例设计（查 autotest:pytest-api-autotest 或 python:python-testing）、Java/前端等非 Python 工程、依赖选型决策本身（查 project:update 与团队 Python 基线）。
user-invocable: false
paths:
  - "**/pyproject.toml"
  - "**/*.py"
  - "**/.pre-commit-config.yaml"
---

# python-quality-gates —— Python 工程质量门禁

Python 没有编译期，质量靠**四道可执行的闸**兜底：类型（mypy）→ 边界（pydantic）→ 机械规范（ruff）→ 行为（pytest + coverage）。本 skill 管这些闸的配置纪律与 Gate 命令；具体业务写法归 `python:python-coding-method` 与各专项 skill。

> 核心原则：**每个闸只有一个真相源，且本地与 CI 跑同一条命令**。配置散落、本地绿 CI 红、工具互相打架，是 Python 项目质量失控的头号原因。

## 一、闸门总表

| 闸 | 工具 | 管什么 | 不通过意味着 |
| --- | --- | --- | --- |
| 格式 + lint | **ruff**（`ruff format` + `ruff check`） | 机械规范：风格、import 顺序、常见 bug、安全、async、日志、时区 | 有确定性缺陷或风格漂移，不进入评审 |
| 类型 | **mypy --strict**（+ pydantic 插件） | None 漏判、参数错位、返回类型漂移、边界 `Any` | 运行时才炸的问题被提前拦截 |
| 行为 | **pytest + coverage** | 业务行为、回归、契约 | 改动没有证据 |
| 结构 | **import-linter** | 分层依赖方向（router → service → repository 单向） | Python 无包可见性，分层靠工具强制 |
| 依赖 | **uv lock --check + pip-audit + deptry** | 环境可复现、CVE、幽灵/缺失依赖 | 环境漂移与供应链风险 |

## 二、pyproject 单一真相源

所有工具配置只放 `pyproject.toml`，**禁止**再散落 `setup.cfg` / `.flake8` / `.isort.cfg` / `mypy.ini`（存量项目迁移时一次性收口）。完整可复制模板见 [`references/pyproject-template.md`](references/pyproject-template.md)——初始化项目 / 配置上述任一工具时必读，仅跑 Gate 或查纪律不加载。

关键纪律：

1. **行宽只在一处定义**：`[tool.ruff] line-length = 120`。ruff format 与 ruff check 共用，不再有「black 与 isort 各配一个行宽」的打架问题。
2. **Python 版本只在一处定义**：`[project] requires-python` + `[tool.ruff] target-version = "py313"` + `[tool.mypy] python_version = "3.13"` 三处同值。升级版本时三处一起改。
3. **依赖声明只在 `[project.dependencies]`**（或 `dependency-groups`），`uv.lock` 锁死；禁止手改 lock、禁 `pip install` 改环境后不落 pyproject。
4. **测试/开发依赖用 dependency-groups**，不进生产依赖。
5. 工具配置全部 pin 在 `[dependency-groups] dev` 里，CI 与本地装同一份。

## 三、ruff 规则族

新项目统一 **ruff** 管格式 + lint + import 排序（**强制**，禁 black + isort + flake8 并存）。规则按「能稳定抓真问题」选，不追求数量：

| 规则族 | 抓什么 | 为什么必须开 |
| --- | --- | --- |
| `E` / `W` / `F` | pycodestyle + pyflakes | 未定义名、未用 import/变量这类确定性错误 |
| `I` | import 排序 | 替代 isort，三段分组一致 |
| `UP` | pyupgrade | 阻止写出过时写法（`Optional[X]` → `X \| None` 等） |
| `B` | bugbear | 可变默认参数、循环变量闭包、`assert False` 等经典坑 |
| `SIM` / `C4` / `PERF` | 简化与性能 | 冗余逻辑、可推导式、循环内低效写法 |
| `S` | bandit 安全 | 硬编码密码、`eval`、`shell=True`、弱随机 |
| `ASYNC` | async 误用 | async 函数里同步阻塞/无 await |
| `BLE` | blind except | `except Exception:` 吞异常 |
| `DTZ` | 时区 | naive datetime |
| `T20` | print | 服务端代码禁止 print |
| `G` | logging 格式 | 日志用 f-string / `%` 拼接而非惰性占位符 |
| `TRY` | 异常设计 | 过宽捕获、异常信息丢失 |
| `N` | 命名 | 与 PEP 8 一致 |
| `RUF` | ruff 自身规则 | 未用 noqa、隐式字符串拼接等 |
| `PLW` | pylint 警告子集 | 只开警告类，避免风格噪音 |
| `PLR0913`（配 `pylint.max-args = 4`） | 参数上限 | 函数/方法形参 >4 即报，收拢成参数对象——补丁式加参是参数膨胀主因；测试 fixture 组合参数多，per-file-ignores 豁免（见模板） |
| `PT` | pytest 风格 | 测试文件内的 pytest 误用 |
| `D` | docstring | 模块 / 类 / 公开函数与方法缺 docstring、首行不成句 |

必须配的 per-file-ignores（否则会误报，反而逼人全局关规则）：

- 测试目录：`S101`（pytest 用 assert）、`PLR2004`（断言里的魔法值）。
- 测试模块（`test_*.py`）：`D102` / `D103`——测试函数/方法名即规格，不逼 docstring（与 Java 注释门测试分级豁免同口径）；`D100` / `D101` 保留（模块/类一行说明），`conftest.py` 与测试 helper 模块不豁免（fixture/builder 仍要 docstring）。
- FastAPI 依赖注入文件：`B008`（`Depends()` 默认参数是框架用法，不是 bug）。
- 迁移目录（`migrations/`）：`E501`、`N999`、`S608` 等生成代码规则。
- 包标记 `__init__.py`：`D104`（仅作目录标记，不要求包级 docstring）。

**`D`（docstring）必开（注释门，全员必配，不设保留偏离）**：模块 / 类 / 公开函数与方法必须有 docstring；团队要求**每个项目必须有该配置**——存量项目缺失按 `project:update` 强制补齐，未补齐即不合规。

中文项目配 `[tool.ruff.lint.pydocstyle] convention = "google"`，并 ignore `D400` / `D415`（二者只认 ASCII 句点，中文「。」结尾一律误报）+ `D105` / `D107`（魔术方法与 `__init__` 说明并入类 docstring）+ `RUF001/002/003`（全角标点属预期），`__init__.py` 豁免 `D104`；测试模块（`test_*.py`）豁免 `D102` / `D103`（测试函数名即规格）。**`ANN`（全量注解）不默认开**：mypy strict 已覆盖类型，ANN 噪音大。

## 四、mypy strict

```toml
[tool.mypy]
python_version = "3.13"
strict = true
plugins = ["pydantic.mypy"]
warn_unused_ignores = true
warn_redundant_casts = true
disallow_any_unimported = true
exclude = ["migrations/"]
```

纪律：

- **边界必须有类型**：函数签名、公开类属性、返回类型。内部局部变量允许推断。
- **禁无理由 `# type: ignore`**：必须带错误码（`# type: ignore[arg-type]`）与一行原因；`warn_unused_ignores` 会在失效时报警。
- **禁在边界用 `Any`**：外部数据（JSON、第三方库返回值）先用 pydantic 模型收口，再进业务层。
- **测试也进类型检查**：`mypy src tests`，测试里的类型错同样是维护债；确因 fixture 动态性难标注的，用 `pytest` 插件类型或局部 ignore。
- 第三方库缺类型时优先找 `types-*` 包，其次 `ignore_missing_imports` 只对该模块开，不开全局。

## 五、pre-commit 与 CI 同构

`.pre-commit-config.yaml` 只做「快」的检查：ruff format/check、trailing-whitespace、end-of-file-fixer、check-yaml/json/toml、detect-private-key。mypy 与 pytest 放 CI（慢，pre-commit 里跑会让人绕钩子）。

**同构硬约束**：pre-commit 的 ruff 版本与 `[dependency-groups] dev` 的 ruff 版本**同一个 pin**（用 `ruff-pre-commit` 的 `rev` 对齐），否则本地与 CI 输出不同，出现「本地绿、CI 红」。

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.4   # 与依赖 pin 同版本
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-toml
      - id: check-merge-conflict
      - id: detect-private-key
```

CI 跑**全量**（不能只查改动）：`uv sync --frozen` → `ruff format --check .` → `ruff check .` → `mypy src` → `pytest`。CI 是全量基线；本地内环 Gate3 只跑受影响集（见第九节），交付前再按全量触发条件跑一次——不必逐字复刻 CI 全量。

## 六、coverage ratchet

- 只统计业务代码：`--cov=src --cov-report=term-missing`，排除 `migrations/`、`tests/`、启动胶水。
- **ratchet 不下降**：CI 里与基线比，低于基线即失败；基线随每次提升只增不减。不要追「100%」——追「关键路径分支覆盖 + 不下降」。
- 覆盖率是下限不是目标：没有断言的执行也计入 coverage，必须配合 mutation/断言质量检查（见 `python:python-testing`）。
- 新增代码单独看覆盖率（`diff-cover`）比全局数字更有约束力。

## 七、import-linter 分层契约

Python 没有包可见性，分层靠契约文件强制。在 `pyproject.toml` 声明：

```toml
[tool.importlinter]
root_packages = ["app"]

[[tool.importlinter.contracts]]
name = "分层依赖单向"
type = "layers"
layers = ["app.api", "app.service", "app.repository", "app.models"]
```

- 方向只能上层依赖下层，反向 import（repository 引 service）即失败。
- `models` 作为最底层，谁都能引；`api` 不被任何层引。
- 新项目第一天就加；存量项目按现状先声明、再逐步收紧，不要一次性声明理想态把 CI 卡死。
- 运行：`uv run lint-imports`。

## 八、依赖门禁

| 检查 | 命令 | 何时跑 |
| --- | --- | --- |
| lock 一致 | `uv lock --check` | 每次 CI；改了 `pyproject.toml` 必跑 |
| 冻结安装 | `uv sync --frozen` | CI / 镜像构建（禁止现场解析版本） |
| 漏洞 | `uv run pip-audit` | CI + 新增/升级依赖时 |
| 幽灵/缺失依赖 | `uv run deptry .` | CI（抓「import 了但没声明」「声明了但没用」） |
| 依赖准入 | 对照 [`references/dependency-baseline.md`](references/dependency-baseline.md) 的准入清单 | 新增任何第三方包时必读（其余场景不加载），评审逐条过 |

**禁**：`pip install` 后直接开工不落 pyproject；禁 `>=` 无上限的宽版本（库项目除外）；禁为一个小工具引入大依赖（标准库能替代就替代）。

## 九、Gate 命令

| Gate | 命令 | 通过标准 |
| --- | --- | --- |
| **Gate1 静态** | `uv run ruff format --check . && uv run ruff check . && uv run mypy src` | 零 diff / 零 error |
| **Gate2 风险** | CRG `detect_changes`（由调用方投喂 diff）或人工审 diff | 高风险改动已识别并重点审 |
| **Gate3 单测** | 受影响集（默认）：`uv run pytest <受影响测试路径> -q`；返工收敛 `--lf`；全量（例外）：`uv run pytest -q` | 受影响测试全绿；核心逻辑有红-绿证据；全量须写触发条件 |
| **Gate4 集成** | 项目 `.claude/rules/verification-gates.md` 的真实命令（起服务 + 受影响用例/marker） | 全绿；全量回归须写触发条件 |
| 条件·迁移 | `uv run alembic check` / `alembic upgrade head` | 模型与迁移零漂移 |
| 条件·依赖 | `uv lock --check && uv run pip-audit && uv run deptry .` | 全绿 |
| 条件·分层 | `uv run lint-imports` | 契约零违反 |

> **测试作用域**：Gate3/Gate4 默认按受影响集跑（改动对应测试 + 被改符号的调用方测试）；全量只在交付基线/公共契约/影响面不可判/CI 时跑，证据写触发条件。返工只重跑失败 + 受影响用例。`uv run pytest` 全量不在每批内环跑。

修复顺序：先 `ruff format . && ruff check --fix .` 自动修，剩下的按 error code 手动修；**不要手改 ruff format 管的格式**。mypy 报错优先补类型/收窄 `Any`，最后才考虑带原因的 ignore。

## 十、常见坑

1. **本地与 CI 工具版本不一致**——ruff/mypy 版本漂移，本地绿 CI 红。锁在一个 pin，pre-commit rev 与依赖版本对齐。
2. **规则全开**——`D`/`ANN`/`PL` 全量打开，误报刷屏后团队整体 ignore，等于没开。按上表选规则，per-file-ignores 精确到目录。
3. **`# type: ignore` 无码无因**——悄悄掩盖真实类型错。必须带错误码，`warn_unused_ignores` 兜底。
4. **coverage 只追数字**——无断言的代码也计入。覆盖率配断言质量检查一起看。
5. **mypy 只查 src 不查 tests**——测试里的类型错拖垮重构信心。
6. **依赖不锁**——`uv.lock` 不进 git 或镜像里现场解析，环境不可复现。
7. **分层只写在文档里**——没有 import-linter，半年后 repository 反过来 import service，谁也没发现。
8. **把 mypy / pytest 塞进 pre-commit**——提交变慢，开发者开始 `--no-verify`，闸门失效。慢检查放 CI。

## 十一、存量项目迁移

存量 black + isort + flake8 项目**必须迁移到 ruff**，但可分提交、分阶段：先让 ruff 以兼容模式接管格式（`ruff format` 与 black 输出基本一致），lint 规则分批开，确认零 diff 后删旧配置。**迁移是强制终态，不得长期停在旧三件套**；完整迁移步骤与回退见 [`references/legacy-black-migration.md`](references/legacy-black-migration.md)——仅执行存量迁移时必读，日常不加载。
