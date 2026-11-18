# 多环境配置与切换（硬约束）

> 条件性规则：项目只有一套本地环境时可只保留 `APP_API_BASE_URL` 回退；出现两套以上被测环境时按本篇落地。

三层载体：

- **环境无关**进 `config/settings.yaml`（进 git）；
- **环境差异**进 `config/environments.yaml`（进 git，pyyaml 解析）；
- **敏感值**只进 `.env.<env>` / CI 密钥（不进 git，`.env.example` 占位模板进 git）。

不用 frontmatter，不用 bash sed/awk 解析 YAML。

> 关联：目录与 conftest 分层见 [structure-rules.md](structure-rules.md)「三」；报告标识见 [allure-rules.md](allure-rules.md)「规则七」。

## 一、先分清什么随环境变（配置分层）

| 载体 | 放什么 | 禁止 |
| --- | --- | --- |
| `config/settings.yaml`（进 git，环境无关） | 端点**路径树**、默认请求头、业务常量 | 主机名、账号、租户、DSN |
| `config/environments.yaml`（进 git，环境差异） | 各环境主机 / 超时 / 账号**引用** / 数据域 / DB 连接**引用** / 外部依赖模式 / 能力开关 / 限流 | 明文密钥 |
| `.env.<env>` 或 CI 密钥（gitignore） | 密码、token、DSN、API key | 非敏感配置 |
| `config/environments.<env>.local.yaml`（gitignore） | 本机端口 / 账号 / 调试覆盖 | 团队共享值 |

判据：**换环境必须变 → `environments.yaml`；不随环境变 → `settings.yaml`；敏感 → `.env`**。同一个值只在一个载体出现，禁三处各写一份。

## 二、环境模型与选择

- 环境身份用 **`TEST_ENV`**（缺省 YAML `default`，再缺省 `local`）。
- 选择优先级：`pytest --env <name>` > `TEST_ENV` > YAML `default` > `local`。
- 环境名小写、无别名（`test` 与 `testing` 并存即事故）；新增环境 = 加一个 YAML 键 + CI 加一个 job，不改代码。
- **禁**在用例 / Service / AO / page object 里散落读地址、账号、租户、DSN——统一从 `env_config` 取。

## 三、配置模型（八个 section）

| section | 关键字段 | 用途 |
| --- | --- | --- |
| `http` | `base_url` / `timeout_seconds` / `retry` / `verify_tls` / `proxy` / `headers` | API 端点与请求行为 |
| `web` | `base_url` / `timeout_ms` | 页面 E2E 入口 |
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

- `defaults` 与选中环境**深合并**（环境覆盖同名字段，未写的继承默认）。
- 本机覆盖：`config/environments.<env>.local.yaml` 最后深合并（gitignore），只影响当前环境；如 `config/environments.test.local.yaml`（`local` 环境为 `environments.local.local.yaml`）。
- 端点路径树等**环境无关**内容放 `config/settings.yaml`，不进本文件；`settings.yaml` 由项目现有配置加载（或代码常量）读取，**不参与 `TEST_ENV` 合并**，本机制只负责环境差异。
- `baseline` 存只读用例依赖的存量数据 ID（如项目/组织 ID），避免用例里写死；受保护环境尤其需要。
- `external` 消费：Service / Factory 按 `.mode` 选 mock / sandbox / real 实现，不在用例里分支。
- `limits` 消费：`max_parallel` 对齐 pytest-xdist `-n`（CI 读取配置或显式传）；`request_rate_per_second` 由 api_client 限流器读取。
- `data.cleanup` 消费：清理 fixture 按开关决定是否清理；受保护环境通常只读、无需清理。

```yaml
# config/settings.yaml（环境无关，可选）
endpoints:
  user:
    create: /api/users
    list: /api/users
default_headers:
  Accept: application/json
```

## 四、密钥与插值

- 值为 `${VAR}`：**必需**，缺失即失败；`${VAR:-default}`：可选，缺失取默认值（默认值不得是真实凭据）。
- 插值在加载时一次性完成；缺必需变量时**聚合报出全部缺失项**，不是遇到第一个就退出。
- `.env.example` 进 git（占位值 + 注释说明每个键），`.env*` 进 `.gitignore`；文档只写占位符。
- 按环境分凭据用后缀文件（`.env.test` / `.env.prod`），**一次只加载选中环境的一份**，禁止多份叠加、禁止自动回退到别的环境凭据。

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

加载方式二选一（不引入隐式全局加载）：`uv run --env-file .env.<env> pytest ...`（uv 原生）；或项目已用 `python-dotenv` 时在根 conftest 显式加载选中的那一份。

## 五、加载机制（`utils/env_config.py`）

模型用 pydantic（项目 Model 层已依赖），YAML 用 pyyaml。**加载、合并、插值、校验只在这一个模块**，conftest 只做调用。

完整加载器模板：[`assets/env_config.py`](../assets/env_config.py)（复制到项目 `utils/env_config.py`，按项目实际调整 `CONFIG_DIR`）。

- 合并顺序：`defaults` → 环境块 → `environments.<env>.local.yaml` → `${VAR}` 插值 → pydantic 校验。
- 单环境回退：无 `environments.yaml` 时用 `APP_API_BASE_URL` / `APP_DB_URL` / `APP_DATA_PREFIX`，旧项目零改动。
- 配置错误统一抛 `ConfigError`，conftest 转 `pytest.exit(returncode=2)`；**配置错是红，环境没起是 SKIPPED exit 0**。

## 六、conftest 装配与 fixtures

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

- **懒加载**：`env_config` 只在首个依赖它的用例（或 `requires` 标记用例）出现时加载——`pytest unit_tests/` 不碰多环境配置、不需要密钥。
- `base_url` 只从 `env_config.http.base_url` 派生；禁再裸读 `os.getenv(...)`（双真相源）。
- 项目已有 `pytest_collection_modifyitems` 路径打标 hook 时**保持两块职责分开**：能力门控走上面的 autouse fixture，不塞进收集 hook。
- 项目已用 `pytest-base-url` / `pytest-env` 等插件时按项目现状接入同一份 YAML，**不双写**两套环境来源。

## 七、能力门控（环境差异不写 `if env ==`）

环境间的行为差异（能不能写、有没有 DB、短信是否可用、是否跑 E2E）用 **capabilities** 声明，用例挂标记，缺能力自动 skip：

```python
@pytest.mark.requires("write_ops")
def test_create_order(service):
    ...


@pytest.mark.requires("db_assertions")
def test_soft_delete_audit_field(service, db):
    ...
```

- pytest.ini 注册（与核心五件套并列，属于**门控标记**不是测试类别）：

```ini
markers =
    requires(name): 当前环境必须具备的能力，缺失自动 skip（write_ops / db_assertions / e2e / sms 等）
```

- 受保护环境把 `write_ops` / `e2e` 设为 `false`，所有写操作 / 页面 E2E 用例自动跳过——**不靠人记得加 `if env == "prod"`**。
- 自定义能力放 `capabilities.custom`（如 `custom: {approval_flow: true}`），用例同样用 `requires("approval_flow")`。
- 能力名写错（未在 `custom` 声明）→ `KeyError` 直接报错，**不静默 skip**，防拼写错误让用例假装通过。

## 八、数据与账号隔离

- 数据域：每环境独立 `data.prefix` / `tenant_id` / `org_id`；造数统一带 `prefix`，清理只清本前缀。
- 账号池：`auth.accounts` 按角色（admin / member / readonly…）配置，登录 fixture 按 `auth.strategy` 实现并暴露 `account("role")`，**禁在用例里写死账号密码**。
- 基线数据：只读用例依赖的存量 ID 放 `data.baseline`（如 `project_id`），禁散落魔法值。
- 跨环境禁止共享数据库、租户、账号、登录态；`storageState` 按环境分文件。
- 沿用既有纪律：前置数据自建自清，不依赖库内存量（见 [case-design.md](case-design.md)）——前缀化是多环境下的额外保险，不是替代。

## 九、受保护环境安全护栏

- `protected` 列表里的环境（典型 `prod`）默认**拒跑**；`ALLOW_PROTECTED_ENV=1` 显式授权才启动。
- 授权后默认只跑只读 / 冒烟：`uv run pytest -m smoke`；写操作用例靠 `requires("write_ops")` 自动 skip。
- 受保护环境配置要求：DB 连接 `read_only: true`、`capabilities.write_ops: false`、`capabilities.e2e: false`、专用只读账号。
- CI：受保护环境 job 必须人工审批；普通 PR 只跑 test 环境。
- UI / E2E：受保护环境禁跑会写入真实业务数据的页面 E2E，只读冒烟可跑。

## 十、报告标识

- Allure 报告写 `environment.properties`：`TEST_ENV` / `API_BASE_URL` / `WEB_BASE_URL` / `CAPABILITIES` / `GIT_BRANCH` / `GIT_COMMIT`（写法见 [allure-rules.md](allure-rules.md) 规则七）。
- 一份报告对应一个环境；跨环境聚合按 `TEST_ENV` 分组 / 过滤，**禁止**把不同环境结果合成一个通过率。
- 覆盖率台账 `--label` 带环境名（如 `test-api-r12`），不同环境数据不混比。

## 十一、CI 跑法

- 一个环境一个 job，`TEST_ENV` 由 job 注入；密钥从 CI 密钥库注入（对应 `.env.<env>` 的键）。
- 普通 PR 只跑 test；合并后跑 test 全量；受保护环境人工触发 + 审批。
- CI 不放 `environments.<env>.local.yaml`（本机覆盖只服务本地）；`--env` 只用于显式切环境，CI 用 `TEST_ENV`。
- 跨环境结果**不合并判定**；失败按环境分别归因，禁止拿 test 绿推断 prod 可用。

## 十二、从单环境迁移

1. 建 `config/environments.yaml`：先把现有 `APP_API_BASE_URL`、账号、租户、DB 连接按环境填进对应块。
2. 把散落的 `os.getenv(...)` 换成 `env_config.<section>.<key>` / `base_url` fixture。
3. 把 `if env == "..."` 分支换成 `capabilities` + `requires` 标记。
4. 把写死账号 / 租户 / 存量 ID 换成 `account("role")` / `env_config.data.*`。
5. 单环境项目可不建文件，继续走 `APP_API_BASE_URL` 回退；迁移期间两者可并存，但同一值不能双写。

## 红线

- **禁**用例 / Service / AO / page object 里散落读地址、账号、租户、DSN——统一 `env_config` + 进程环境注入。
- **禁**把环境差异写成代码分支（`if env == "test"` 散落）——差异进 YAML，行为差异用 `capabilities` + `requires`。
- **禁**静默回退环境：未知环境、受保护未授权、缺密钥、缺必需字段一律 fail fast。
- **禁**凭据进 YAML / git；**禁** `.env*` 进 git。
- **禁**跨环境共享数据前缀 / 租户 / 数据库 / 账号 / 登录态。
- **禁**默认跑受保护环境；**禁**未挂 `requires("write_ops")` 的写操作用例进入受保护环境执行。
- **禁**能力名拼写错误静默跳过——未声明能力必须报错。

## Checklist（接入多环境时）

- [ ] `config/settings.yaml` 只放环境无关内容；`config/environments.yaml` 只放环境差异；无明文密钥、无环境专属业务名硬编码。
- [ ] `defaults` + 环境块 + `environments.<env>.local.yaml` 深合并；`--env` > `TEST_ENV` > `default` > `local`。
- [ ] 缺密钥 / 未知环境 / 受保护未授权 / 缺 `base_url` / 能力与配置矛盾（如 `db_assertions` 无连接）均 exit 2。
- [ ] `.env.example` 进 git（占位值），`.env*` 与 `config/environments.*.local.yaml` 进 `.gitignore`；一次只加载选中环境的一份。
- [ ] `utils/env_config.py` 单点加载，conftest 只做 fixture 装配；`base_url` / 账号 / 数据域 / DB 全部从 `env_config` 派生。
- [ ] 写操作用例挂 `requires("write_ops")`，DB 断言用例挂 `requires("db_assertions")`，页面 E2E 由 `capabilities.e2e` 门控；无散落环境分支。
- [ ] 造数带 `data.prefix`，清理只清本前缀；账号按角色取，存量 ID 走 `baseline`；跨环境不共享账号 / 登录态。
- [ ] 受保护环境：只读 DB、`write_ops: false`、`e2e: false`、`ALLOW_PROTECTED_ENV=1` 才启动、CI 人工审批。
- [ ] Allure 报告带环境标识（`TEST_ENV` / `API_BASE_URL` / `CAPABILITIES`），覆盖率 label 带环境名。
- [ ] `TEST_ENV=test uv run pytest -m smoke` 与 `--env test` 两条路径都能选对配置；未知环境确实 exit 2；`pytest unit_tests/` 不需要环境密钥。
