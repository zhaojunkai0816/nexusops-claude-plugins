# 自动化测试（autotest）初始化标准

> harness:project-scaffold 的 autotest 部件 reference。只定必配清单与骨架；AO 四层职责/两层断言/Allure 装饰纪律查 `autotest:pytest-autotest`（方法论总纲），BDD 落位查 `autotest:pytest-autotest`（实操流程）。

> 必配清单是硬要求，只有标注「按需」的可省。

> 工具链强制：Python 测试项目统一 uv + ruff + pytest。禁新项目用 poetry / pip / black / isort / flake8；存量项目必须按 [legacy-black-migration.md](../python/legacy-black-migration.md) 迁移到 uv + ruff（可分提交、分阶段，但不得作为终态长期保留）。

## 一、包管理：uv（强制）；poetry/pip 存量必须迁移

- 新项目统一 uv：`pyproject.toml` + `uv.lock` 进 git，CI/本地 `uv sync --frozen`；禁裸 `pip install` 后不落 pyproject。
- 必配依赖（测试项目的运行时就是测试本身，放 `[project.dependencies]`；工具链放 `[dependency-groups] dev`）：

```toml
[project]
requires-python = ">=3.13"
dependencies = [
    "pytest>=9.2,<10",
    "allure-pytest>=2.16,<3",     # Allure 报告——从第一天生效，用例要打全分层标签
    "pytest-bdd>=9.0,<10",        # Gherkin 业务流程测试（9 线适配 pytest 9 私有 API）
    "pytest-check>=2.10,<3",      # 软断言（用例内多检查点）
    "requests>=2.34,<3",          # HTTP 客户端（需 HTTP/2 才换 httpx）
    "pydantic>=2.10,<3",          # Model 类型契约 + 多环境配置校验
    "pyyaml>=6,<7",               # config/environments.yaml 解析
    "faker>=40,<41",              # 测试数据构造（Factory 层注入）
    "psycopg[binary]>=3.2,<4",    # DB 只读断言（PG；其他 DB 换驱动）
    "openpyxl>=3.1,<4",           # xlsx 导入导出断言（纯 JSON 项目可省，按需）
]

[dependency-groups]
dev = [
    "ruff==0.17.4",               # 格式 + lint + import 排序，与 pre-commit rev 同版本
    "pre-commit>=4.0,<5",
]
```

- poetry/pip 存量项目必须迁移：迁移路径 `uv init` → 依赖搬进 `[project.dependencies]` / `[dependency-groups] dev` → `uv lock` → 删 `poetry.lock`/`requirements.txt`；迁移完成前可临时用 `poetry run pytest` / `pytest`，但列为阻塞项，不得作为终态。完整迁移与 pyproject 模板见 [pyproject-template.md](../python/pyproject-template.md)。

## 二、pytest.ini 模板

```ini
[pytest]
pythonpath = .
testpaths = tests
# 缺省不跑 e2e（命令行 -m e2e 显式覆盖）；allure 结果目录随跑随清
addopts = -ra --strict-markers -m "not e2e" --alluredir=allure-results --clean-alluredir
markers =
    smoke: 核心冒烟（服务连通 + 统一响应契约），本地/CI 第一时间跑
    regression: 业务回归用例集（story 落地后按 AC 扩充）
    scenario: 业务场景/流程用例（跨接口编排与 BDD 流程）
    e2e: 跨端端到端用例（依赖完整前端+后端栈，默认不跑，需显式 -m e2e）
    requires(name): 当前环境必须具备的能力，缺失自动 skip（write_ops / db_assertions / e2e 等）
```

## 三、目录骨架

```
autotest/
├── pyproject.toml
├── uv.lock                  # uv 管理（poetry 存量项目迁移前为 poetry.lock；模板项目首启 uv sync 生成）
├── pytest.ini
├── .env.example              # 凭据占位模板（进 git）；真实 .env* 进 .gitignore
├── .editorconfig             # root 兜底：UTF-8 / LF / 末行换行 / 去行尾空白 / py 4 空格
├── config/
│   ├── settings.yaml         # 环境无关：endpoints 路径树 / 默认请求头 / 业务常量（可选）
│   ├── environments.yaml     # 多环境差异：主机 / 账号引用 / 数据域 / DB / 能力开关（单环境可省）
│   └── environments.<env>.local.yaml  # 本机覆盖（gitignore）
├── conftest.py               根装配：env_config / base_url + 能力门控 + 后端可达性探测（连不上 session 级 skip 全部，exit 0）+ api_client + 各 AO fixture
├── ao/                       一个 Controller 一个 AO（纯 HTTP）；初始化只放 BaseAO，业务 AO 随需求添加
├── services/                 业务编排：Factory 构造 → AO 发请求 → 硬断言（初始为空）
├── data/factories/           纯数据构建：BaseFactory + Fake（初始只有基类）
├── models/                   Request/Response 类型契约（pydantic）；初始化只放通用基类、NullsKeptRequest 与统一信封
├── pages/                    UI PO 层：BasePage（子类按页面添加，UI 轮按需安装 playwright）
├── utils/                    api_client / api_reply / assert_utils / db_assert_utils / poll / allure_utils / env_config / fake
├── constants/                endpoints 端点常量（只登记 health）+ allure 分层标签
└── tests/
    ├── conftest.py           业务级 fixtures（cleanup / anon_client / new_client）
    ├── test_health.py        冒烟第一例（连通 + 健康检查）
    ├── epic_<name>/
    │   └── feature_<name>/
    │       ├── api/              单接口用例（正/负/批量/边界）
    │       ├── scenario/         业务流程用例（pytest 编排）
    │       └── ui/               UI 轮用例（PO 模式）
    ├── bdd/
        ├── features/         唯一 Gherkin 池（业务语言、形态无关）
        ├── scenario/         接口驱动 runner（api + scenario 标）
        ├── e2e/              页面驱动 runner（ui + e2e 标，默认不跑）
        └── steps/            步骤实现：common / api / ui + loader（注入 runner 命名空间）
    └── mutation/             AC 样例变异门（触发 story 必产）
        ├── examples/         样例数据（<specId>.json，版本化测试资产）
        └── runner/           test_ac_mutation.py（模板来自 autotest:test-design）
```

- epic/feature/story 目录名与需求文档（requirements）同名对齐，Allure 的 Epic/Feature/Story 标签取自同名常量（纪律查 `autotest:pytest-autotest` 的 allure-rules reference）。
- BDD 集中一家：`tests/bdd/features/` 是唯一 Gherkin 池，`scenario/` 与 `e2e/` 是两种 runner，同一 feature 可双驱动。步骤实现按 `steps/{common,api,ui}/` 分层，新增步骤模块在 runner 顶部经 `load_steps()` 注入（必须在 `@scenario` 之前）。
- 初始化边界：只落目录骨架、工具类（api_client / api_reply / assert_utils / db_assert_utils / poll / allure / env_config / fake）、conftest 装配、BaseAO/HealthAO、BaseFactory、BasePage、Model 基类、BDD loader 与健康冒烟。
  - `services/` 保持空目录（`.gitkeep`），业务 AO / Service / Model / 页面 / 用例不落。
  - `constants/endpoints` 只登记 health，`tests/epic_<name>/` 随需求开发期用例才建。

## 四、conftest 装配要点

- 根装配：`env_config` / `base_url` / `api_client` / `health_ao` / `fake` / `db_client` / `web_base_url` / `require_frontend` + 能力门控 + 路径自动打标（api/ui/e2e）+ 后端可达性探测（连不上 session 级 skip 全部，exit 0）。
- `tests/conftest.py` 提供 `cleanup`（逆序清理登记）/ `auth_token`（CI 注入免登录）/ `anon_client` / `new_client`。
- 环境配置：多环境项目由 `utils/env_config.py` 从 `config/environments.yaml` 解析（`TEST_ENV` 缺省 YAML `default`，再缺省 `local`；`--env` 可覆盖）。
  - `env_config` fixture 懒加载，`base_url` 从 `env_config.http.base_url` 派生。
  - 单环境项目无 `environments.yaml` 时回退 `APP_API_BASE_URL`（缺省 `http://localhost:8080`，对齐后端 SERVER_PORT）。
  - 完整纪律查 `autotest:pytest-autotest` 的 environment-config reference。
- 能力门控：`requires(name)` 标记 + autouse fixture，环境缺能力自动 skip（`write_ops` / `db_assertions` / `e2e` 等）；禁写 `if env == ...`。
- 受保护环境（如 prod）：缺 `ALLOW_PROTECTED_ENV=1` 启动即 exit 2；未知环境 / 缺密钥 / 缺 `base_url` 同样 fail fast，不静默回退。
- `.env.example` 进 git（占位值）、`.env*` 与 `config/environments.*.local.yaml` 进 `.gitignore`；缺必需密钥启动即报错，不用空值续跑。
- 后端可达性探测（session 级 autouse）：TCP 连不上 `pytest.skip` 全部接口用例，后端没起 = SKIPPED（exit 0）不算失败；任何 HTTP 状态码（含 404）都算在跑。
- AO/api_client 全 session 级共享；登录态 fixture 注入客户端，多角色账号走 `account("role")`。
- DB 断言 fixture（`db_client`）：连接从 `env_config.db.connections` 取（可多库），只读，用例挂 `requires("db_assertions")`。

## 五、代码格式化与提交门禁：pre-commit + ruff

> 提交即格式化，格式分歧不进 git。格式化工具链是必配，不是「按需」。
> 统一 ruff（格式 + lint + import 排序），禁 black + isort + flake8 并存；存量 black 项目必须按 [legacy-black-migration.md](../python/legacy-black-migration.md) 迁移。

- 工具链放 `[dependency-groups] dev`（与工具链模板 pyproject-template 同源）：

```toml
[dependency-groups]
dev = [
    "ruff==0.17.4",               # 格式 + lint + import 排序，pre-commit rev 同版本
    "pre-commit>=4.0,<5",
]
```

- `.pre-commit-config.yaml` 模板（repo 用 gitee nexusops 镜像源，直连 GitHub 慢且不稳；无镜像用 `astral-sh/ruff-pre-commit`）：

```yaml
repos:
  # 通用钩子（基础检查）
  - repo: https://gitee.com/nexusops/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-merge-conflict
      - id: detect-private-key
  # ruff - 格式 + lint + import 排序
  - repo: https://gitee.com/nexusops/ruff-pre-commit
    rev: v0.17.4   # 必须与 dev 组 ruff 版本一致
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  # rev-pin 同版本机检（漂移即拦提交）
  - repo: local
    hooks:
      - id: ruff-pin-sync
        name: ruff rev 与 pyproject ruff pin 同版本
        entry: uv run python scripts/check_ruff_pin.py
        language: system
        files: ^(pyproject\.toml|\.pre-commit-config\.yaml)$
        pass_filenames: false
```

- 机检脚本 `scripts/check_ruff_pin.py` 从 [pyproject-template.md](../python/pyproject-template.md) 配套段拷贝，本文件不复制副本。
- pyproject 配置（完整规则族见 [pyproject-template.md](../python/pyproject-template.md)；autotest 至少含 `E/W/F/I/UP/B/S/PT/RUF/D`）：

```toml
[tool.ruff]
line-length = 120
target-version = "py313"

[tool.ruff.lint]
select = ["E", "W", "F", "I", "UP", "B", "S", "PT", "RUF", "D"]
# RUF001/002/003：中文文档与注释使用全角标点，属预期
# D400/D415：只认 ASCII 句点，中文「。」结尾一律误报
# D105/D107：魔术方法与 __init__ 的说明写在类 docstring 里，不单独要求
ignore = ["E501", "RUF001", "RUF002", "RUF003", "D400", "D415", "D105", "D107"]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "S105", "S106"]
"__init__.py" = ["D104"]
```

- `.editorconfig`（root 兜底：UTF-8 / LF / 末行换行 / 去行尾空白，`[*.py]` 4 空格缩进，与通用钩子的 trailing-whitespace/end-of-file-fixer 双保险）：

```ini
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true

[*.py]
indent_style = space
indent_size = 4
```

- 行宽只在 `pyproject.toml` 的 `[tool.ruff] line-length` 定义一处（ruff format 与 ruff check 共用），不再有 black/isort/flake8 三处同步问题。
- 启用：`uv run pre-commit install`（新 clone 跑一次装钩子）；存量项目全量过一遍 `uv run pre-commit run --all-files`。

## 六、多环境配置（出现多套被测环境时）

- 三层载体：环境无关 → `config/settings.yaml`；环境差异 → `config/environments.yaml`；敏感值 → `.env.<env>` / CI 密钥；本机覆盖 → `config/environments.<env>.local.yaml`（gitignore）。
- 八段模型：`http` / `web` / `db` / `data` / `auth` / `external` / `capabilities` / `limits`，主机、超时、账号池、数据域、DB 连接、外部依赖模式、能力开关、并发限流全部进配置，不进代码。
- 加载机制：`utils/env_config.py` 做 `defaults` → 环境 → 本机覆盖深合并 + `${VAR}` 插值 + pydantic 校验；根 conftest 只装配 `env_config` / `base_url` / `account` fixture 与能力门控。
- 行为差异：用 `capabilities` + `@pytest.mark.requires("...")`，禁 `if env == ...`；写操作 / DB 断言 / E2E 必须挂标记。
- 隔离：每环境独立数据前缀 / 租户 / 账号池 / DB，测试库与开发 / 生产物理隔离；造数带前缀、清理只清本前缀。
- 受保护环境：只读 DB + `write_ops: false` + `e2e: false` + 专用只读账号；`ALLOW_PROTECTED_ENV=1` 才启动，CI 人工审批。
- 单环境项目不建 `environments.yaml`，继续走 `APP_API_BASE_URL` 回退。
- 完整规则（YAML 模板、`utils/env_config.py` 代码、conftest 装配、报告环境标识、CI 跑法、迁移与红线）查 `autotest:pytest-autotest` 的 environment-config reference。

## 七、AC 样例变异门（触发 story 必产）

- 触发条件：story 的 AC 可举出具体输入/期望样例，或测试需要结果锚点时，按 `autotest:test-design` 产 `ac-examples.json` 与 runner。
- 骨架初始化落 `tests/mutation/examples/`（`.gitkeep`）与 `tests/mutation/runner/test_ac_mutation.py`；runner 模板从 `autotest:test-design` 的 `assets/test_ac_mutation.py` 拷贝，不自行重写。
- 源码变异配置进 `project.yaml` 的 `nexusops.mutation.source.backend` / `source.web`；执行入口 `scripts/mutation.sh`，脚本从 `code-quality:mutation-testing` 的 `assets/` 拷贝，不自行重写；运行日志 `.claude/logs/mutation/`，豁免台账 `scripts/mutation-exemptions.env`。
- 执行：`nexusops-autotest ac-mutation`（runner 读 `AC_EXAMPLES_FILE` / `AC_MUTATION_CASE_ID`）。
- 合并门：两类变异全 killed 且无 error；survived 逐条补断言返工，不得合并。
- CI：配 required job，路径过滤 `tests/mutation/**` 与触发 story 的变更；命令与本地一致。
- 分层：本门管需求级断言；核心逻辑源码变异走 `code-quality:mutation-testing` 的框架路由（Java PIT / 前端 Stryker / Python mutmut 或 cosmic-ray；`mutator` 做跨栈统一快照）。

## 对账扫描面

- 读 `pyproject.toml`、`uv.lock`、`pytest.ini`、`.pre-commit-config.yaml`、ruff 配置与目录骨架。
- `poetry.lock`、`requirements.txt`、`.flake8`、black 配置都是必须迁移信号。
- 另读 `config/settings.yaml`、`config/environments.yaml`（多环境）、`utils/env_config.py` 与 `.env.example`。

## 冒烟验证

`uv sync`（首次生成并提交 `uv.lock`）→ `uv run ruff check .` → `uv run pytest --collect-only`（后端没起时 conftest 探测 skip、全绿 exit 0）→ `uv run pre-commit run --all-files` 全绿。

## 专属红线

- 固定 uv + ruff + pytest，禁 poetry / pip / black / isort / flake8；存量必须迁移。
- pytest 栈必须圈 lint 范围（`nexusops.rules.lint.scan_paths`），不圈则全仓 `.py` 进检查面。

## Checklist

- [ ] uv 管理：pyproject.toml + uv.lock 进 git（模板项目在渲染后首次 `uv sync` 生成 lock 并提交；poetry/pip 存量项目已列迁移项，未固化旧形态）。
- [ ] 必配依赖全绿：pytest / allure-pytest / pytest-bdd / pytest-check / requests / pydantic / pyyaml / faker / psycopg，无「按需补」注释残留。
- [ ] pytest.ini 齐：testpaths / strict-markers / markers 四枚（smoke/regression/scenario/e2e）+ `requires` 门控标记 / --alluredir。
- [ ] 目录骨架照抄：ao/services/data/factories/models/pages/utils/constants/tests(+bdd) 全建。
- [ ] 工具类与基类齐（api_reply / assert_utils / db_assert_utils / poll / allure / env_config / fake / BaseAO / BaseFactory / BasePage / Model 基类）。
- [ ] conftest：`env_config` / `base_url` 从 `utils/env_config.py` 派生（单环境走环境变量）+ 能力门控 + 后端探测 skip + session fixtures。
- [ ] 多环境项目：三层载体（settings.yaml / environments.yaml / .env.<env>）+ `TEST_ENV` 选择 + `utils/env_config.py` 校验 + `.env.example` 进 git。
- [ ] 受保护环境只读、需授权、默认只跑只读。
- [ ] 写操作 / DB 断言 / E2E 用例挂 `requires` 标记，无 `if env == ...` 环境分支。
- [ ] 格式化门禁齐：.pre-commit-config.yaml + pyproject `[tool.ruff]` + .editorconfig 落盘；行宽只在 pyproject 定义一处（120）。
- [ ] 注释门齐：ruff `D` 已开（`convention = "google"` + 中文 ignore），模块 / 类 / 公开函数与方法 docstring 完整，`uv run ruff check .` 零错。
- [ ] `uv run pre-commit install` 已装钩子，`uv run pre-commit run --all-files` 全绿。
- [ ] tests/ 已有 test_health.py 冒烟例；后端没起时跑 pytest = SKIPPED 全绿 exit 0。
- [ ] `tests/mutation/examples/` 与 `tests/mutation/runner/` 已建，runner 来自 `autotest:test-design` 模板；CI 配 `nexusops-autotest ac-mutation` required job（survived 不允许合并）。
- [ ] `scripts/mutation.sh` / `mutation_scope.py` / `mutation_gate.py` 已从 `code-quality:mutation-testing` 的 `assets/` 拷贝；`.claude/logs/mutation/` 与 `.ac-mutation/` 已 gitignore；豁免台账格式 `class#method|line|mutator|reason|reviewer|date`。
