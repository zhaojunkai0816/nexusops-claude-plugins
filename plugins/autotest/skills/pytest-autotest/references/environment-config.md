# 多环境配置与切换（硬约束）

> 条件性规则：项目只有一套本地环境时可只保留 `APP_API_BASE_URL` 回退，出现两套以上被测环境时按本篇落地。

不用 frontmatter，不用 bash sed/awk 解析 YAML。

> 关联：目录与 conftest 分层见 [architecture.md](architecture.md) 的「conftest 分层」节，报告标识见 [allure-rules.md](allure-rules.md) 规则七。

## 先分清什么随环境变（配置分层）

| 载体 | 放什么 | 禁止 |
| --- | --- | --- |
| `config/settings.yaml`（进 git，环境无关） | 端点路径树、默认请求头、业务常量 | 主机名、账号、租户、DSN |
| `config/environments.yaml`（进 git，环境差异） | 各环境主机 / 超时 / 账号引用 / 数据域 / DB 连接引用 / 外部依赖模式 / 能力开关 / 限流 | 明文密钥 |
| `.env.<env>` 或 CI 密钥（gitignore） | 密码、token、DSN、API key | 非敏感配置 |
| `config/environments.<env>.local.yaml`（gitignore） | 本机端口 / 账号 / 调试覆盖 | 团队共享值 |

判据：换环境必须变 → `environments.yaml`，不随环境变 → `settings.yaml`，敏感 → `.env`。同一个值只在一个载体出现，禁三处各写一份。

## 环境模型与选择

- 环境身份用 `TEST_ENV`（缺省 YAML `default`，再缺省 `local`）。
- 选择优先级：`pytest --env <name>` > `TEST_ENV` > YAML `default` > `local`。
- 未知环境、缺密钥、受保护未授权一律 fail fast，禁静默回退到缺省。
- 环境名小写、无别名（`test` 与 `testing` 并存即事故）。
- 新增环境 = 加一个 YAML 键 + CI 加一个 job，不改代码。
- 禁在用例 / Service / AO / page object 里散落读地址、账号、租户、DSN，统一从 `env_config` 取。

## 配置模型（八个 section）

| section | 关键字段 | 用途 |
| --- | --- | --- |
| `http` | `base_url` / `timeout_seconds` / `retry` / `verify_tls` / `proxy` / `headers` | API 端点与请求行为 |
| `web` | `base_url` / `timeout_ms` / `api_base_url` / `accounts` / `storage_state` / `capabilities` / `limits` / `protected` | 页面 E2E 入口与登录态（见「UI / E2E 环境差异」） |
| `db` | `connections.<name>.dsn` / `read_only` / `timeout_seconds` | DB 只读断言（可多库） |
| `data` | `prefix` / `tenant_id` / `org_id` / `baseline` / `cleanup` | 数据域与基线数据 |
| `auth` | `strategy` / `default_account` / `accounts.<role>` | 账号池（按角色登录） |
| `external` | `<service>.base_url` / `mode` / `options` | 第三方 / 中间件 / mock 服务 |
| `capabilities` | `db_assertions` / `write_ops` / `e2e` / `sms` / `captcha_bypass` / `file_upload` / `custom` | 环境能力开关（测试门控） |
| `limits` | `max_parallel` / `request_rate_per_second` | 并发与限流 |

```yaml
# config/environments.yaml
default: local
protected: [prod]

defaults:
  http:
    timeout_seconds: 10
    retry: 2
    verify_tls: true
  web:
    timeout_ms: 15000
  data:
    prefix: "at_"
    cleanup: true
  auth:
    strategy: password
  capabilities:
    db_assertions: false
    write_ops: true
    e2e: false
    sms: true
    captcha_bypass: true
    file_upload: true
  limits:
    max_parallel: 4
    request_rate_per_second: 0

environments:
  local:
    http:
      base_url: "http://localhost:8080"
      verify_tls: false
    web:
      base_url: "http://localhost:5173"
    data:
      prefix: "local_"
    auth:
      default_account: admin
      accounts:
        admin: {username: "${LOCAL_ADMIN_USER}", password: "${LOCAL_ADMIN_PASS}"}
  test:
    http:
      base_url: "https://test-api.example.com"
      timeout_seconds: 15
    web:
      base_url: "https://test.example.com"
    db:
      connections:
        main: {dsn: "${TEST_DB_URL}", read_only: true}
        audit: {dsn: "${TEST_AUDIT_DB_URL}", read_only: true}
    data:
      prefix: "test_"
      tenant_id: "${TEST_TENANT_ID}"
      org_id: "${TEST_ORG_ID}"
      baseline:
        project_id: "${TEST_BASELINE_PROJECT_ID}"
    auth:
      default_account: admin
      accounts:
        admin: {username: "${TEST_ADMIN_USER}", password: "${TEST_ADMIN_PASS}"}
        member: {username: "${TEST_MEMBER_USER}", password: "${TEST_MEMBER_PASS}"}
    external:
      sms:
        mode: mock
        base_url: "http://sms-mock.test:8080"
    capabilities:
      db_assertions: true
      write_ops: true
      sms: false
  prod:
    http:
      base_url: "https://api.example.com"
      timeout_seconds: 20
    web:
      base_url: "https://example.com"
    db:
      connections:
        main: {dsn: "${PROD_DB_RO_URL}", read_only: true}
    data:
      prefix: "prod_ro_"
      tenant_id: "${PROD_TENANT_ID}"
    auth:
      default_account: readonly
      accounts:
        readonly: {username: "${PROD_RO_USER}", password: "${PROD_RO_PASS}"}
    capabilities:
      db_assertions: true
      write_ops: false
      e2e: false
```

- `defaults` 与选中环境深合并（环境覆盖同名字段，未写的继承默认）。
- 本机覆盖：`config/environments.<env>.local.yaml` 最后深合并（gitignore），只影响当前环境，如 `config/environments.test.local.yaml`（`local` 环境为 `environments.local.local.yaml`）。
- 端点路径树等环境无关内容放 `config/settings.yaml`，不进本文件：`settings.yaml` 由项目现有配置加载（或代码常量）读取，不参与 `TEST_ENV` 合并，本机制只负责环境差异。
- `baseline` 存只读用例依赖的存量数据 ID（如项目/组织 ID），避免用例里写死，受保护环境尤其需要。
- `external` 消费：Service / Factory 按 `.mode` 选 mock / sandbox / real 实现，不在用例里分支。
- `limits.max_parallel` 对齐 pytest-xdist `-n`（CI 读取配置或显式传）。
- `limits.request_rate_per_second` 由 api_client 限流器读取。
- `data.cleanup` 消费：清理 fixture 按开关决定是否清理，受保护环境通常只读、无需清理。

```yaml
# config/settings.yaml（环境无关，可选）
endpoints:
  user:
    create: /api/users
    list: /api/users
default_headers:
  Accept: application/json
```

## 密钥与插值

- `${VAR}`：必需，缺失即失败。
- `${VAR:-default}`：可选，缺失取默认值（默认值不得是真实凭据）。
- 插值在加载时一次性完成，缺必需变量时聚合报出全部缺失项，不是遇到第一个就退出。
- `.env.example` 进 git（占位值 + 注释说明每个键），`.env*` 进 `.gitignore`，文档只写占位符。
- 按环境分凭据用后缀文件（`.env.test` / `.env.prod`），一次只加载选中环境的一份，禁止多份叠加、禁止自动回退到别的环境凭据。

```dotenv
# .env.example —— 复制为 .env.<env> 并填真实值（不进 git）
LOCAL_ADMIN_USER=
LOCAL_ADMIN_PASS=
TEST_ADMIN_USER=
TEST_ADMIN_PASS=
TEST_MEMBER_USER=
TEST_MEMBER_PASS=
TEST_DB_URL=
TEST_AUDIT_DB_URL=
TEST_TENANT_ID=
TEST_ORG_ID=
TEST_BASELINE_PROJECT_ID=
PROD_RO_USER=
PROD_RO_PASS=
PROD_DB_RO_URL=
PROD_TENANT_ID=
```

加载方式二选一（不引入隐式全局加载）：`uv run --env-file .env.<env> pytest ...`（uv 原生），或项目已用 `python-dotenv` 时在根 conftest 显式加载选中的那一份。

## 加载机制（`utils/env_config.py`）

模型用 pydantic（项目 Model 层已依赖），YAML 用 pyyaml。加载、合并、插值、校验只在这一个模块，conftest 只做调用。

完整加载器模板：[`assets/env_config.py`](../assets/env_config.py)（复制到项目 `utils/env_config.py`，按项目实际调整 `CONFIG_DIR`）。

- 合并顺序：`defaults` → 环境块 → `environments.<env>.local.yaml` → `${VAR}` 插值 → pydantic 校验。
- 单环境回退：无 `environments.yaml` 时用 `APP_API_BASE_URL` / `APP_DB_URL` / `APP_DATA_PREFIX`，旧项目零改动。
- 配置错误统一抛 `ConfigError`，conftest 转 `pytest.exit(returncode=2)`。配置错是红，环境没起是 SKIPPED exit 0。

## conftest 装配与 fixtures

```python
# conftest.py（项目根）
import os

import pytest

from utils.env_config import ConfigError, EnvConfig, load_env_config
from utils.allure_utils import write_allure_environment


def pytest_addoption(parser):
    """注册 --env 选项（覆盖 TEST_ENV）。"""
    parser.addoption("--env", action="store", default=None, help="被测环境名（覆盖 TEST_ENV）")


def pytest_configure(config):
    """记录环境选择；实际加载延后到 env_config fixture。"""
    config._env_name = config.getoption("--env") or os.getenv("TEST_ENV")


@pytest.fixture(scope="session")
def env_config(pytestconfig) -> EnvConfig:
    """加载并缓存当前环境配置；配置错误直接 exit 2。"""
    try:
        env = load_env_config(pytestconfig._env_name)
    except ConfigError as exc:
        pytest.exit(str(exc), returncode=2)
    write_allure_environment(env, pytestconfig)  # 实现见 allure-rules 规则七
    return env


@pytest.fixture(scope="session")
def base_url(env_config) -> str:
    """当前环境的 API 根地址。"""
    return env_config.http.base_url


@pytest.fixture(scope="session")
def account(env_config):
    """按角色取账号：account() 取默认角色，account("admin") 指定角色。"""

    def _get(role: str | None = None):
        role = role or env_config.auth.default_account
        if not role or role not in env_config.auth.accounts:
            raise pytest.UsageError(f"环境 {env_config.name!r} 没有账号角色 {role!r}")
        return env_config.auth.accounts[role]

    return _get


@pytest.fixture(autouse=True)
def _gate_by_capabilities(request):
    """只对挂了 requires 标记的用例加载环境配置并做能力门控。"""
    marks = list(request.node.iter_markers("requires"))
    if not marks:
        return
    env = request.getfixturevalue("env_config")
    missing = sorted(
        {str(name) for mark in marks for name in mark.args if not env.capabilities.has(str(name))}
    )
    if missing:
        pytest.skip(f"[{env.name}] 当前环境不具备能力: {', '.join(missing)}")
```

- 懒加载：`env_config` 只在首个依赖它的用例（或 `requires` 标记用例）出现时加载，`pytest unit_tests/` 不碰多环境配置、不需要密钥。
- `base_url` 只从 `env_config.http.base_url` 派生，禁再裸读 `os.getenv(...)`（双真相源）。
- 项目已有 `pytest_collection_modifyitems` 路径打标 hook 时保持两块职责分开：能力门控走上面的 autouse fixture，不塞进收集 hook。
- 项目已用 `pytest-base-url` / `pytest-env` 等插件时按项目现状接入同一份 YAML，不双写两套环境来源。

## 能力门控（环境差异不写 `if env ==`）

环境间的行为差异（能不能写、有没有 DB、短信是否可用、是否跑 E2E）用 `capabilities` 声明，用例挂标记，缺能力自动 skip：

```python
@pytest.mark.requires("write_ops")
def test_create_order(service):
    ...


@pytest.mark.requires("db_assertions")
def test_soft_delete_audit_field(service, db):
    ...
```

- pytest.ini 注册（与核心五件套并列，属于门控标记不是测试类别）：

```ini
markers =
    requires(name): 当前环境必须具备的能力，缺失自动 skip（write_ops / db_assertions / e2e / sms 等）
```

- 受保护环境把 `write_ops` / `e2e` 设为 `false`，所有写操作 / 页面 E2E 用例自动跳过，不靠人记得加 `if env == "prod"`。
- 自定义能力放 `capabilities.custom`（如 `custom: {approval_flow: true}`），用例同样用 `requires("approval_flow")`。
- 能力名写错（未在 `custom` 声明）→ `KeyError` 直接报错，不静默 skip，防拼写错误让用例假装通过。

## 数据与账号隔离

- 数据域：每环境独立 `data.prefix` / `tenant_id` / `org_id`，造数统一带 `prefix`、清理只清本前缀。
- 账号池：`auth.accounts` 按角色（admin / member / readonly…）配置，登录 fixture 按 `auth.strategy` 实现并暴露 `account("role")`，禁在用例里写死账号密码。
- 状态型用例（锁定 / 限流 / 多会话 / 审批流）必须使用独立账号与独立数据前缀；在共享 admin 上跑状态型用例 = 禁止。
- 无隔离账号池或数据域时，设计阶段标 `gap`，不用 skip 冒充覆盖；skip 用例单列，不计入覆盖。
- 基线数据：只读用例依赖的存量 ID 放 `data.baseline`（如 `project_id`），禁散落魔法值。
- 跨环境禁止共享数据库、租户、账号、登录态，`storageState` 按环境分文件。
- 沿用既有纪律：前置数据自建自清，不依赖库内存量（见 [case-design/api.md](case-design/api.md)）。前缀化是多环境下的额外保险，不是替代。

## 受保护环境安全护栏

- `protected` 列表里的环境（典型 `prod`）默认拒跑，`ALLOW_PROTECTED_ENV=1` 显式授权才启动。
- 授权后默认只跑只读 / 冒烟（`uv run pytest -m smoke`），写操作用例靠 `requires("write_ops")` 自动 skip。
- 受保护环境配置要求：DB 连接 `read_only: true`、`capabilities.write_ops: false`、`capabilities.e2e: false`、专用只读账号。
- CI：受保护环境 job 必须人工审批，普通 PR 只跑 test 环境。
- UI / E2E：受保护环境禁跑会写入真实业务数据的页面 E2E，只读冒烟可跑。

## 报告标识

- Allure 报告写 `environment.properties`：`TEST_ENV` / `API_BASE_URL` / `WEB_BASE_URL` / `CAPABILITIES` / `GIT_BRANCH` / `GIT_COMMIT`（写法见 [allure-rules.md](allure-rules.md) 规则七）。
- 一份报告对应一个环境，跨环境聚合按 `TEST_ENV` 分组 / 过滤，禁把不同环境结果合成一个通过率。
- 覆盖率台账 `--label` 带环境名（如 `test-api-r12`），不同环境数据不混比。

## CI 跑法

- 一个环境一个 job，`TEST_ENV` 由 job 注入，密钥从 CI 密钥库注入（对应 `.env.<env>` 的键）。
- 普通 PR 只跑 test，合并后跑 test 全量。
- 受保护环境人工触发 + 审批。
- CI 不放 `environments.<env>.local.yaml`（本机覆盖只服务本地）。
- `--env` 只用于显式切环境，CI 用 `TEST_ENV`。
- 跨环境结果不合并判定，失败按环境分别归因，禁拿 test 绿推断 prod 可用。

## 从单环境迁移

1. 建 `config/environments.yaml`：先把现有 `APP_API_BASE_URL`、账号、租户、DB 连接按环境填进对应块。
2. 把散落的 `os.getenv(...)` 换成 `env_config.<section>.<key>` / `base_url` fixture。
3. 把 `if env == "..."` 分支换成 `capabilities` + `requires` 标记。
4. 把写死账号 / 租户 / 存量 ID 换成 `account("role")` / `env_config.data.*`。
5. 单环境项目可不建文件，继续走 `APP_API_BASE_URL` 回退，迁移期间两者可并存，但同一值不能双写。

## UI / E2E 环境差异

pytest-playwright 与 JS Playwright 共用本节的语义，差异集中在 `web` 段与登录态。

### web 段键

| 键 | 含义 | 说明 |
| --- | --- | --- |
| `web.base_url` | 被测前端地址 | 用例相对路径的根 |
| `web.api_base_url` | 数据准备的接口地址 | 可能同域或独立网关 |
| `web.accounts.<role>` | 各角色账号 | 管理员 / 普通用户 / 只读用户；从 `project.local.yaml` 或 `.env.<env>` 取 |
| `web.storage_state.<role>` | 登录态文件路径 | 按环境分目录，不跨环境复用 |
| `web.capabilities` | `e2e` / `write_ops` / `visual` | 能力缺失自动 skip，不硬跑 |
| `web.limits` | `actionTimeout` / `navigationTimeout` | 按环境调，不写死在用例 |
| `web.protected` | 受保护环境标志 | 只读/禁写 E2E |

- 地址一律环境注入：`page.goto('/orders')` 相对路径，禁在用例/PO/配置默认值里写域名或 IP。
- 环境差异不写 `if env == 'prod'`，用 `capabilities` 门控（`@pytest.mark.requires("e2e")` / `@requires:e2e` tag）。

### 账号池与登录态

- 账号按角色分：用例只声明需要什么角色，账号从环境配置取，不在用例里写账号密码。
- 凭据只放项目私有载体：项目根 `project.local.yaml`（gitignore）或 `.env.<env>`（gitignore），文档与仓库一律占位符。
- storageState 按环境 + 角色分文件：`tests/e2e/.auth/<env>/<role>.json`，gitignore，切换环境重新 setup。
- 不跨环境复用：token 域不同，复用会 401 或串数据。
- 登录 setup 幂等：`auth.setup.ts` 每次运行重建登录态，失效检测失败时给出明确错误，不静默降级成匿名。

### 受保护环境补充

- `web.protected: true` 的环境（生产/准生产）只读冒烟允许，禁跑写真实业务数据的 E2E，能力门控 `write_ops` 缺失即 skip。
- 读操作验证用专用只读账号，禁用管理员账号跑写流程「跑完再删」，删除失败就是生产脏数据。
- 视觉回归在受保护环境只跑稳定只读页，且截图产物不落业务数据。

### 报告与产物按环境隔离

- 报告/trace/screenshot 路径带环境维度（`reports/<env>/`），避免本地调试产物与 CI 环境产物混放。
- CI 按环境独立 job / 独立 artifact，不把预发产物当生产证据。
- 受保护环境的报告上传前检查是否含账号、token、用户数据截图。

### 运行命令（形态按项目现状）

```bash
# JS Playwright：环境经 env 文件注入
E2E_ENV=staging pnpm exec playwright test
# pytest-playwright：复用后端 TEST_ENV 解析
TEST_ENV=staging uv run pytest tests/ -m ui --base-url "$(web.base_url)"
```

- 命令形态与项目特化以项目真实 Gate 记录为准（未定义按通用形态执行）。
- 多环境切换只换环境变量/配置文件，不改用例代码。

### UI Checklist

- [ ] baseURL / api_base_url 来自环境配置，用例无写死域名。
- [ ] 账号按角色池化，凭据在 `project.local.yaml` / `.env.<env>`，仓库无明文。
- [ ] storageState 按环境 + 角色分文件，不跨环境复用，setup 幂等。
- [ ] 能力门控 `e2e` / `write_ops` / `visual` 生效，缺失自动 skip。
- [ ] 受保护环境只读/禁写，报告产物按环境隔离且不含敏感数据。

## Checklist（接入多环境时）

- [ ] 载体分工干净：`config/settings.yaml` 只放环境无关、`config/environments.yaml` 只放环境差异、`.env.example` 占位值进 git、`.env*` 与 `config/environments.*.local.yaml` 进 `.gitignore`，无明文密钥落盘。
- [ ] `defaults` + 环境块 + `environments.<env>.local.yaml` 深合并，选择优先级 `--env` > `TEST_ENV` > `default` > `local`。
- [ ] 缺密钥、未知环境、受保护未授权、缺 `base_url`、能力与配置矛盾（如 `db_assertions` 无连接）均 exit 2。
- [ ] `utils/env_config.py` 单点加载、conftest 只做 fixture 装配，`base_url` / 账号 / 数据域 / DB 全部从 `env_config` 派生。
- [ ] 写操作挂 `requires("write_ops")`，DB 断言挂 `requires("db_assertions")`，页面 E2E 由 `capabilities.e2e` 门控，无散落环境分支。
- [ ] 造数带 `data.prefix` 且清理只清本前缀，账号按角色取、存量 ID 走 `baseline`，跨环境不共享账号 / 登录态。
- [ ] 受保护环境只读 DB、`write_ops: false`、`e2e: false`、`ALLOW_PROTECTED_ENV=1` 才启动、CI 人工审批。
- [ ] Allure 报告带环境标识（`TEST_ENV` / `API_BASE_URL` / `CAPABILITIES`），覆盖率 label 带环境名。
- [ ] `TEST_ENV=test uv run pytest -m smoke` 与 `--env test` 都选对配置，未知环境确实 exit 2，`pytest unit_tests/` 不需要环境密钥。
