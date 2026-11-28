---
name: python-quality-gates
description: "Python 工程质量门禁方法论：pyproject 单一真相源与 ruff/mypy/pytest/coverage/import-linter/依赖门禁的配置纪律、Gate 命令、存量 black 迁移。当用户要「配置 ruff、docstring 门、ruff D 规则、配置 mypy、pre-commit、coverage 门禁、依赖审计、import-linter、black 迁移 ruff、Python Gate 怎么跑」，或提到 Python 代码质量、Python 工程规范时使用。"
user-invocable: false
paths:
  - "**/pyproject.toml"
  - "**/*.py"
  - "**/.pre-commit-config.yaml"
---

# python-quality-gates —— Python 工程质量门禁

Python 没有编译期，质量靠四道可执行的闸兜底：类型（mypy）→ 边界（pydantic）→ 机械规范（ruff）→ 行为（pytest + coverage）。

> 核心原则：每个闸只有一个真相源，且本地与 CI 跑同一条命令。

具体业务写法归 `python:python-coding-method` 与各专项 skill。

## 一、闸门总表

| 闸 | 工具 | 管什么 |
| --- | --- | --- |
| 格式 + lint | ruff（`ruff format` + `ruff check`） | 机械规范：风格、import 顺序、常见 bug、安全、async、日志、时区 |
| 类型 | mypy --strict（+ pydantic 插件） | None 漏判、参数错位、返回类型漂移、边界 `Any` |
| 行为 | pytest + coverage | 业务行为、回归、契约 |
| 结构 | import-linter | 分层依赖方向（router → service → repository 单向） |
| 依赖 | uv lock --check + pip-audit + deptry | 环境可复现、CVE、幽灵/缺失依赖 |

## 二、pyproject 单一真相源

所有工具配置只放 `pyproject.toml`，禁止再散落 `setup.cfg` / `.flake8` / `.isort.cfg` / `mypy.ini`（存量项目迁移时一次性收口）。完整可复制模板见 [`references/pyproject-template.md`](references/pyproject-template.md)：初始化项目或配置上述任一工具时必读，仅跑 Gate 或查纪律不加载。

关键纪律：

1. 行宽只在一处定义：`[tool.ruff] line-length = 120`，ruff format 与 ruff check 共用同一行宽。
2. Python 版本三处同值：`[project] requires-python`、`[tool.ruff] target-version`、`[tool.mypy] python_version`，升级版本时三处一起改。
3. 依赖声明只在 `[project.dependencies]`（或 `dependency-groups`），由 `uv.lock` 锁死。
4. 禁手改 lock，禁 `pip install` 改环境后不落 pyproject。
5. 测试/开发依赖用 dependency-groups，不进生产依赖。
6. 工具配置全部 pin 在 `[dependency-groups] dev` 里，CI 与本地装同一份。

## 三、ruff 规则族

新项目统一 ruff 管格式 + lint + import 排序（强制，禁 black + isort + flake8 并存）。规则按「能稳定抓真问题」选，不追求数量：完整规则清单、per-file-ignores 与中文项目豁免以 [`references/pyproject-template.md`](references/pyproject-template.md) 为准，本节只记清单之外的纪律。

- D（docstring）注释门必开，全员必配，不设保留偏离。存量项目缺失按 `/ainmm:update` 强制补齐，未补齐即不合规。
- ANN（全量注解）不默认开：mypy strict 已覆盖类型，ANN 噪音大。

## 四、mypy strict

strict 配置（pydantic 插件、tests overrides）以 pyproject 模板为准，本节记纪律：

- 边界必须有类型：函数签名、公开类属性、返回类型，内部局部变量允许推断。
- `# type: ignore` 必须带错误码（如 `# type: ignore[arg-type]`）与一行原因，禁无理由 ignore。
- `warn_unused_ignores` 会在 ignore 失效时报警兜底。
- 边界禁用 `Any`：外部数据（JSON、第三方库返回值）先用 pydantic 模型收口，再进业务层。
- 测试也进类型检查：`mypy src tests`，测试里的类型错同样是维护债。确因 fixture 动态性难标注的，用 pytest 插件类型或局部 ignore。
- 第三方库缺类型时优先找 `types-*` 包，`ignore_missing_imports` 只对该模块开，不开全局。

## 五、pre-commit 与 CI 同构

- `.pre-commit-config.yaml` 只做「快」的检查（ruff 与文件卫生类 hooks，完整清单见 pyproject 模板配套段）。
- mypy 与 pytest 放 CI：慢检查进 pre-commit 会让人绕钩子，闸门失效。
- 同构硬约束：pre-commit 的 ruff 版本与 `[dependency-groups] dev` 的 ruff 同一个 pin。
- pin 用 `ruff-pre-commit` 的 `rev` 对齐，漂移则本地与 CI 输出不同，出现「本地绿、CI 红」。
- CI 跑全量（不能只查改动），命令与本地 Gate 逐字一致，见 pyproject 模板配套 CI 段。
- CI 是全量基线，本地内环 Gate3 只跑受影响集（测试作用域见「Gate 命令」节），交付前再按全量触发条件跑一次，不必逐字复刻 CI 全量。

## 六、coverage ratchet

- 只统计业务代码：`--cov=src --cov-report=term-missing`，排除 `migrations/`、`tests/`、启动胶水。
- ratchet 不下降：CI 里与基线比，低于基线即失败，基线随每次提升只增不减。
- 追「关键路径分支覆盖 + 不下降」，不追 100%。
- 覆盖率是下限不是目标：没有断言的执行也计入 coverage，必须配合 mutation/断言质量检查（见 `python:python-testing`）。
- 新增代码单独看覆盖率（`diff-cover`）比全局数字更有约束力。

## 七、import-linter 分层契约

分层契约写进 `pyproject.toml`（layers 定义见模板），方向只能上层依赖下层，反向 import（repository 引 service）即失败。

- `models` 作为最底层谁都能引，`api` 不被任何层引。
- 新项目第一天就加，存量项目按现状先声明、再逐步收紧，不要一次性声明理想态把 CI 卡死。

## 八、依赖门禁

| 检查 | 命令 | 何时跑 |
| --- | --- | --- |
| lock 一致 | `uv lock --check` | 每次 CI；改了 `pyproject.toml` 必跑 |
| 冻结安装 | `uv sync --frozen` | CI / 镜像构建（禁止现场解析版本） |
| 漏洞 | `uv run pip-audit` | CI + 新增/升级依赖时 |
| 幽灵/缺失依赖 | `uv run deptry .` | CI（抓「import 了但没声明」「声明了但没用」） |
| 依赖准入 | 对照 [依赖基线准入清单](references/dependency-baseline.md) | 新增任何第三方包时必读，其余场景不加载 |

评审时对新增依赖逐条过准入清单（依赖基线文件），禁项与版本写法以其为准。

## 九、Gate 命令

| Gate | 命令 | 通过标准 |
| --- | --- | --- |
| Gate1 静态 | `uv run ruff format --check . && uv run ruff check . && uv run mypy src tests` | 零 diff / 零 error |
| Gate2 风险 | CRG `detect_changes`（由调用方投喂 diff）或人工审 diff | 高风险改动已识别并重点审 |
| Gate3 单测 | 受影响集（默认）：`uv run pytest <受影响测试路径> -q`；返工收敛 `--lf`；全量（例外）：`uv run pytest -q` | 受影响测试全绿；核心逻辑有红-绿证据；全量须写触发条件 |
| Gate4 集成 | 项目 `.claude/rules/verification-gates.md` 的真实命令（起服务 + 受影响用例/marker） | 全绿；全量回归须写触发条件 |
| 条件·迁移 | `uv run alembic check` / `alembic upgrade head` | 模型与迁移零漂移 |
| 条件·依赖 | `uv lock --check && uv run pip-audit && uv run deptry .` | 全绿 |
| 条件·分层 | `uv run lint-imports` | 契约零违反 |

> 测试作用域：Gate3/Gate4 默认按受影响集跑（改动对应测试 + 被改符号的调用方测试），全量只在交付基线/公共契约/影响面不可判/CI 时跑，证据写触发条件。返工只重跑失败 + 受影响用例，`uv run pytest` 全量不在每批内环跑。

修复顺序：先 `ruff format . && ruff check --fix .` 自动修，剩下的按 error code 手动修，不要手改 ruff format 管的格式。mypy 报错优先补类型/收窄 `Any`，最后才考虑带原因的 ignore。

## 十、存量项目迁移

存量 black + isort + flake8 项目必须迁移到 ruff，迁移是强制终态，不得长期停在旧三件套，但可分提交、分阶段：先让 ruff 以兼容模式接管格式（`ruff format` 与 black 输出基本一致），lint 规则分批开，确认零 diff 后删旧配置。完整迁移步骤与回退见 [`references/legacy-black-migration.md`](references/legacy-black-migration.md)：仅执行存量迁移时必读，日常不加载。
