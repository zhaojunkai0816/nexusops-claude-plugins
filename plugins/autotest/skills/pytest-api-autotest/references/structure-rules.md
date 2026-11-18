# 架构与目录规则（AO 四层 · Model 建模 · 测试目录组织）

> 接口自动化工程的结构性硬约束三合一：**一** AO 四层边界与跨层红线、**二** Model 建模规范、**三** tests/ 目录组织。本规则是「必须 / 禁止」；做法查 `autotest:pytest-api-autotest` skill 的 dev-workflow，审查清单查同 skill 的 architecture-review。

> **工程骨架**：可直接渲染模板库 `autotest` 条目（AO 基类 / conftest / 多环境配置 / 冒烟首例），本文件保留结构与建模规则。

> **基建类名约定**：下文 `BaseAO` / `BaseFactory` / `JavaBaseModel` / `TestContext` / `to_payload()` / `ApiResult` 等均为**项目基建示例名**——各项目按等价基建替换，agent 运行时 Grep 项目现有工程确认实际类名与路径，不假设项目有某个类。

## 一、AO 四层边界（硬约束）

一次请求的生命周期：`Test → Service → AO → APIClient → 项目响应包装类`，跨步骤状态走项目测试上下文（示例名 `TestContext`）。

| 层 | 目录 | 职责 | 一句话 |
| --- | --- | --- | --- |
| **AO** | `ao/<backend>/` | 纯 HTTP 通信 | 一个 Controller 一个 AO，只发请求 |
| **Service** | `services/` | 业务编排 | 从 context 取参 → Factory 构造 → AO 发请求 → 断言 → 写回 context |
| **Factory** | `data/factories/<backend>/` | 纯数据构建 | 注入 Fake，纯函数构造 Request，无副作用 |
| **Model** | `models/` | 类型契约 | 继承项目 Model 基类，Request/Response 分离（细则见「二」） |

> 多后端项目按后端分 `ao/<backend>/` 子目录，backend 名按项目实际（Grep 项目 `ao/` 目录现状确认）；每层文件同名便于 grep（如 `user_ao.py` / `user_service.py` / `user_factory.py` / `user.py`）。

### AO 层（纯通信）

- 继承项目 AO 基类（若有，如 `BaseAO`），一个 Controller 一个 AO。
- 只用基类 HTTP 方法（`_post` / `_get` / `_put` / `_delete`）发请求；序列化一律走项目 Model 序列化方法（若有，如 `to_payload()`）。
- **禁止** 裸 `model_dump()`（不带 alias / 不排除 None，后端收到脏字段）。
- **禁止** 业务逻辑（`if response.code == 0: ...` 属于 Service/Test，不属于 AO）。
- **禁止** 触碰测试上下文（AO 不知道业务上下文）。
- **禁止** 依赖 Service（依赖单向：Service → AO）。
- 端点经项目端点常量/基类方法取（若有，如 `self._get_endpoint(Endpoints.X)`），**禁**魔法字符串；端点全路径/统一前缀的约定**按项目实际**——有的项目端点配置已是全路径、有的基类统一加前缀，Grep 项目现状确认，勿凭经验假设。

### Service 层（业务编排）

- 构造注入 `AO` + `Factory`；**禁止**直接注入底层 HTTP 客户端（绕过 AO）。
- 业务参数从项目测试上下文取（示例 `test_context.get_or_raise(CtxKeys.X)`）。
- 成功后**硬断言**（项目断言工具，示例 `assert_api_result_success` / `require_success`，Fail-Fast），返回业务数据（dict / model），**禁止**把响应包装类整个抛给上层。
- 结果写回测试上下文供后续步骤用。
- **禁止**持有 Fake（`self._fake` 是反模式——数据构建是 Factory 的事）。
- **禁止**手搓 `XxxRequest(...)`——必须用 Factory 的 `build_*`。
- 跨步骤编排涉及多 Service 时，靠 fixture 装配，**禁止** Service 之间循环依赖。

### Factory 层（纯数据构建器）

- 继承项目 Factory 基类（若有，如 `BaseFactory`），构造注入项目 Fake 封装（若有，如 `utils/fake.py` 的 `Fake`）。
- **禁止** `from faker import Faker` 直接用——统一走项目 Fake 封装（唯一性 / 业务码生成）；项目还没有封装时先建封装，Factory 只消费。
- 纯函数：**无网络、无副作用、不接 `context` 参数**。
- 方法名 `build_*`，必填参数显式列出，可选参数走 `**overrides`。

### Model 层（类型契约，细则见「二」）

- 继承项目 Model 基类（若有，如 `JavaBaseModel`，统一 alias 转换 + `extra="ignore"`）。
- **禁止**裸 `pydantic.BaseModel`；项目未建基类时先补基类再写 Model。
- Request / Response 分离（`XxxRequest` / `XxxResponse` 后缀）；标量 `data` 直接用项目响应包装类泛型（若有，如 `ApiResult[T]`），**禁止**为标量造空 `XxxResponse`。

### 依赖方向（单向无循环）

```
Service → AO + Factory
AO      → AO 基类 + Endpoints + Model
Factory → Fake + Model
```

- **禁止**反向依赖（AO 依赖 Service、Factory 依赖 AO 等）。
- **禁止**循环依赖。跨 Service 需求 → 抽第三方 Service 或在 fixture 层装配。

### 跨层红线

| 红线 | 说明 |
| --- | --- |
| AO 触碰测试上下文 | AO 不知业务上下文 |
| AO 写业务逻辑 / 判 code | 判定属于 Service/Test |
| AO 用裸 `model_dump()` | 必须走项目 Model 序列化方法 |
| Factory 触碰网络 / context | Factory 是纯函数 |
| Factory 有副作用（改全局、发请求） | 纯构建，可重复调用 |
| Service 直接用底层 HTTP 客户端 | 必须经 AO |
| Service 持有 Fake | 数据构建归 Factory |
| Service 绕过 Factory 手搓 Request | 必须用 `build_*` |
| 依赖成环 | 单向无循环 |
| 端点魔法字符串 | 用项目端点常量 |
| 用 `status_code == 200` 判成功 | 用项目响应包装类 `is_success`（业务码非 HTTP 码） |

### Checklist（提交前）

- [ ] AO 只发请求，无业务逻辑、无 context、无裸 `model_dump`。
- [ ] Service 经 AO + Factory，不碰底层客户端、不持 Fake、不手搓 Request。
- [ ] Factory 纯函数，注入项目 Fake，方法名 `build_*`。
- [ ] Model 继承项目 Model 基类，Request/Response 分离。
- [ ] 依赖单向无环；端点走项目端点常量。
- [ ] 成功判定用项目响应包装类 `is_success`（业务码），不是 HTTP 200。

## 二、Model 层建模规范

### 核心原则：不顺着后端烂设计

- Model 是**接口契约**，不是后端实体表的镜像。只建模「后端校验链路真正会读取的字段」。
- 判断字段是否要建：grep 后端 Controller → Service → 校验链里的 `getXxx()` 读操作；`setXxx(null)` / 自动填充的字段**不建**。
- 宁可少建（靠基类 `extra="ignore"` 兜底多余响应字段），不要把整个实体搬进来。

### 文件组织约定

- `models/<name>.py`（业务模型）+ `models/common.py`（基类与响应包装类所在，示例布局，按项目实际）。
- 同一实体的 Request + Response 放**同一文件**，便于对照。
- 命名后缀：`XxxRequest` / `XxxResponse`；**禁止**用一个类既当请求又当响应。

### 规则一：干净的请求模型

- 只含后端**真正校验 / 读取**的入参字段。
- 必填 `Field(..., description=...)`，可选 `Field(None, ...)`。
- 字段名 `snake_case`，靠项目基类的 `alias_generator=to_camel` 自动转 camelCase——**禁止**手写 camelCase 字段名。

### 规则二：响应模型 extra=ignore 兜底

- 响应模型**依赖**项目基类的 `extra="ignore"` 兜底后端新增字段，不要过度裁剪。
- 唯一硬约束：**禁止**把 request 的入参字段混进 response 模型。

### 规则三：Request / Response 分离命名

- 即便后端 Java 用一个类复用（如某个 `QO` / `VO`），测试侧也要拆成 `XxxRequest` / `XxxResponse`。
- 标量 `data`（bool / int / str）→ 直接用项目响应包装类泛型（示例 `ApiResult[T]`），**禁止**为它造空 `XxxResponse`。

### 规则四：序列化只发干净字段

- AO 发请求一律走项目 Model 序列化方法（示例 `to_payload()` = `model_dump(by_alias=True, exclude_none=True)` + 枚举转值）。
- **禁止** AO 里用裸 `model_dump()`（不带 alias、不排除 None，后端收到脏字段）。
- **禁止**故意塞 `None` 字段再靠 `exclude_none` 过滤——不传就别建。

### 规则五：必填 / 可选 Field

- 必填：`Field(..., description="xxx")`（缺失即校验失败）。
- 可选：`Field(None, description="xxx")`。
- **禁止**裸 `x: str`（无默认值 = 必填但无 description，IDE / 报告不友好）。

### 规则六：校验分组（后端 jakarta.validation groups）

后端用 `@Valid` + groups 时，测试侧按组拆：

- 私有基类 `_XxxRequestBase`：所有字段设为可选（`Field(None)`），不在 `__all__`。
- 每个要测的分组建子类 `XxxRequestFor<Group>`：把该组必填字段重声明为 `Field(...)`。
- 只为**会测到的组**建子类，不要全建。

### 规则七：命名与注释

- 类 docstring 必须写明：「参照后端 `XxxController.yyy` 链路」，以及**有意省略了哪些字段、为什么**。
- 枚举字段用 `code + label` 双字段（项目已有枚举建模约定的，以项目现状为准），DB/JSON 用 code。

## 三、测试目录组织（tests/ 镜像 requirements + marker 体系）

> 目录组织 + 文件命名 + marker 体系的「必须 / 禁止」。**本节是目录结构与 marker 的唯一真相源**，BDD skill（`autotest:pytest-bdd`）只留 BDD 写法细节不另维护结构矩阵。关联：Allure 标签同名纪律见 [allure-rules.md](allure-rules.md) 规则一。

### 目录结构：story 级两轮（api/ui）+ BDD 唯一大本营（bdd/）

测试目录**镜像 requirements 的 epic-feature 结构**，不按后端（如 platform / test）分；story 级用例按轮次分 `api/` `ui/`，BDD 全部集中 `tests/bdd/` 单一大本营：

```text
tests/
├── epic_<english_snake>/            ← 第 1 层：对应 requirements 的 epic（kebab→snake）
│   └── feature_<english_snake>/     ← 第 2 层：对应 requirements 的 feature
│       ├── api/                     ← 接口轮用例（目录自动打 api 标）
│       │   └── test_<动作或场景>.py   ← 单接口 + 跨接口 pytest 编排（流程场景另手挂 scenario 标）
│       └── ui/                      ← UI 轮用例（目录自动打 ui 标，PO 模式）
│           └── test_<页面动作>.py
└── bdd/                             ← ★ BDD 唯一大本营（业务语言，形态无关）
    ├── conftest.py                  ← steps 收编 star-import + scenario_context（BDD 全域唯一）
    ├── features/                    ← 唯一 Gherkin 池（剧本按业务流程命名，不分 api/ui 形态）
    │   └── <域>_<流程>.feature
    ├── steps/                       ← 共享步骤库：层级 × 业务域
    │   ├── common/<数据,db>_steps.py
    │   ├── api/<域>_steps.py        ← 走 AO/Service（薄胶水）
    │   └── ui/<域>_steps.py         ← 走 pages/ PO
    ├── scenario/                    ← 接口驱动 runner（pytestmark = api + scenario）
    │   └── test_<流程>.py           ← scenarios("../features/<流程>.feature") 绑定
    └── e2e/                         ← 页面驱动 runner（pytestmark = ui + e2e，默认屏蔽）
        └── test_<流程>.py
```

- requirements 用 kebab（文档惯例），测试侧是其 **kebab→snake** 映射，二者 1:1 对应、仅分隔符不同。
- **story 级用例**（单接口正负边界、页面动作）进 epic/feature 的 `api/` `ui/`；**业务流程场景**（跨接口编排、有业务叙事）一律 Gherkin 化进 `bdd/features/` 由 runner 绑定执行——BDD 不散落 feature 内。存量 feature 内 `scenario/` 子目录迁移：讲得出业务故事的迁 `bdd/features/` Gherkin 化，讲不了的降 `api/` pytest 编排（历史项目整体布局遵循现状，新工程一律 bdd/ 大本营）。
- **同一流程两种形态的分工**：接口驱动流程 → `bdd/scenario/` runner；页面级真 e2e（从 UI 出发、依赖完整前后端栈）→ `bdd/e2e/` runner。两者共用同一 features 池与同一套 steps——形态只体现在 runner 与 steps（api 步走 AO/Service、ui 步走 pages/ PO），剧本是业务语言不分形态。

### 命名卡片

- **目录一律 snake_case，不用连字符**——Python 合法包名，可放 `__init__.py`、可建模块级 `conftest.py`。
- **epic 文件夹** `epic_<english_snake>`：对应 requirements 的 epic（如 requirements `epic-workspace-management` → tests `epic_workspace_management`）。一个 epic 一个顶层文件夹。
- **feature 文件夹** `feature_<english_snake>`：对应 requirements 的 feature。一个 feature 一个子文件夹，**不带序号**。
- **`__init__.py` + 模块级 `conftest.py`**：epic / feature / api / ui / bdd 各级目录放空 `__init__.py`（包化）；需要 feature 级 fixture / hook 时在该 feature 建子目录级 `conftest.py`。
- **api/**：接口轮。一个接口（或一组紧密动作）一个文件；跨接口 pytest 编排（越权矩阵 / 断言密集 / 数据驱动等不适用 BDD 的）也放这里，另手挂 `pytest.mark.scenario`。
- **ui/**：UI 轮。PO 模式页面用例；page object 归位按项目现状（agent Grep 确认），本规则不约束 pages/ 位置。
- **bdd/features/**：一个业务流程一个 `.feature`，业务语言命名（`<域>_<流程>.feature`），**不**按 api/ui 形态分目录。
- **bdd/steps/**：按「层级 × 业务域」两维组织——`common/`（数据 / DB 等形态无关）、`api/`（走 AO/Service）、`ui/`（走 pages/ PO）；域文件如 `auth_steps.py` / `user_steps.py`。
- **bdd/scenario/ 与 bdd/e2e/**：runner 目录，`test_<流程>.py` 与所绑定的 `features/<流程>.feature` 同名 1:1。

### marker 五件套（注册 + 打标）

| marker | 语义 | 打标方式 |
| --- | --- | --- |
| `smoke` | 核心冒烟（服务连通 + 统一响应契约），本地/CI 第一时间跑（`-m smoke`） | 手挂 / Gherkin `@smoke` tag 自动 |
| `scenario` | 业务场景/流程用例（跨接口编排与 BDD 流程） | Gherkin `@scenario` tag 自动 / pytest 编排手挂 |
| `e2e` | 跨端端到端（页面级真 e2e，从 UI 出发依赖完整前后端栈），**默认不跑**，显式 `-m e2e` | `bdd/e2e/` runner pytestmark |
| `api` | 接口轮用例（单接口 + BDD 场景） | 目录路径自动打标 |
| `ui` | UI 轮用例（PO 页面用例 + 页面级 e2e） | 目录路径自动打标 |

> `requires(name)` 是**能力门控标记**（不属于五类测试标记）：环境缺该能力时自动 skip，如 `@pytest.mark.requires("write_ops")`；机制见 [environment-config.md](environment-config.md)「七」。

打标三机制各司其职，禁混用：

- **路径自动打标**（api/ui）：根 conftest 按路径段打，轮次目录量大免手挂——

```python
# 根 conftest.py
def pytest_collection_modifyitems(config, items):
    for item in items:
        rel = str(item.fspath)
        if "/api/" in rel:
            item.add_marker(pytest.mark.api)
        if "/ui/" in rel:
            item.add_marker(pytest.mark.ui)
```

- **Gherkin tag 自动**（scenario / smoke）：feature 顶部 `@scenario` → 全场景挂 scenario 标，`@smoke` → smoke 标（机制见 `autotest:pytest-bdd` skill）。
- **runner pytestmark 自报形态**：`bdd/scenario/test_*.py` 挂 `pytestmark = [pytest.mark.api, pytest.mark.scenario, ...allure]`；`bdd/e2e/test_*.py` 挂 `pytestmark = [pytest.mark.ui, pytest.mark.e2e, ...allure]`（与 Gherkin tag 自动打的 scenario 标同件不冲突）。

pyproject 配置样板（五 marker 全注册 + e2e 默认屏蔽）：

```toml
[tool.pytest.ini_options]
markers = [
    "smoke: 核心冒烟(服务连通+统一响应契约),本地/CI 第一时间跑",
    "scenario: 业务场景/流程用例(跨接口编排与 BDD 流程)",
    "e2e: 跨端端到端(页面级真 e2e,默认不跑,显式 -m e2e)",
    "api: 接口轮用例(单接口 + BDD 场景,目录路径自动打标)",
    "ui: UI 轮用例(PO 页面用例 + 页面级 e2e,目录路径自动打标)",
    "requires(name): 当前环境必须具备的能力,缺失自动 skip(write_ops/db_assertions/e2e 等)",
]
addopts = "-m 'not e2e'"   # e2e 默认屏蔽；显式 -m e2e 才跑页面级真 e2e
```

- 跑法口径：本地/CI 第一时间 `-m smoke` 冒烟 → 默认全量（api + ui + scenario）→ 发版/联调窗口显式 `-m e2e`。

### AO 四层是跨 epic 共享基建，不搬进 epic

AO 四层（`ao/` / `services/` / `data/factories/` / `models/`）是**跨 epic 共享的测试基建**，留在测试仓根，**不**搬进 epic/feature；只有 `tests/` 按业务结构重组。

```
<测试仓>/
├── ao/<backend>/          ← 跨 epic 共享
├── services/              ← 跨 epic 共享
├── data/factories/<backend>/  ← 跨 epic 共享
├── models/                ← 跨 epic 共享
└── tests/epic_*/feature_*/      ← 按业务结构
```

### conftest 分层

| conftest 位置 | scope | 放什么 |
| --- | --- | --- |
| 项目根 conftest | session | 登录 fixture、测试上下文、APIClient、Endpoints 扁平化、环境解析（`utils/env_config.py` → `env_config` / `base_url`）、能力门控 autouse fixture、api/ui 路径自动打标 hook |
| `tests/bdd/conftest.py` | function | BDD 全域唯一：steps 收编 star-import、`scenario_context` fixture |
| feature 子目录 conftest（按需） | function/class | 该 feature 专用的 fixture / hook |

- session 级共享（登录令牌、客户端）放根 conftest；**禁止**在 epic/feature conftest 重复定义 session 级登录（污染共享令牌）。
- 多环境解析（`TEST_ENV` → `config/environments.yaml`）**唯一收口在 `utils/env_config.py`**，根 conftest 只装配 `env_config` / `base_url` fixture 与能力门控；epic/feature conftest 不重复解析环境，规则见 [environment-config.md](environment-config.md)。
- 多后端客户端由根 conftest 统一注入各 AO。
- **steps 收编**：step fixture 注册在定义模块 globals（`pytestbdd_stepdef_*` 名，源码机制见 `autotest:pytest-bdd` skill），runner 测试要看见就得进可见域。
  - `tests/bdd/conftest.py` 里 star-import 全部 steps 模块（`from steps.api.auth_steps import *`），注入名非下划线开头随 star-import 进 conftest globals，对 `bdd/` 子树全场景可见。
  - **新建 steps 模块必须同步加 import**，漏了即 `StepDefinitionNotFoundError`；steps 模块**禁**定义 `__all__`（截断 star-import）。
- **scenario_context 唯一收口**在 `tests/bdd/conftest.py`（项目 pytest 包已提供同名 plugin fixture 的以包为准，agent Grep 确认）——禁多处重复定义。

### 红线

- **禁止** 测试目录按后端分（`tests/platform/`、`tests/test/`）——按 requirements epic/feature 分。
- **禁止** 目录用连字符（Python 不合法包名）——一律 snake_case。
- **禁止** AO 四层搬进 epic/feature——它们是跨 epic 共享基建。
- **禁止** feature 文件夹带序号——feature 无序，按业务语义命名。
- **禁止** 重复定义 session 级登录 fixture——根 conftest 统一管。
- **禁止** 目录缺 `__init__.py`——不包化会导致 pytest 收集 / import 异常。
- **禁止** BDD 散落 feature 内 `scenario/` 子目录——唯一大本营 `tests/bdd/`（历史项目存量遵循现状，新工程一律 bdd/）。
- **禁止** e2e 默认参与常规跑——addopts 必须带 `-m 'not e2e'`，显式 `-m e2e` 才跑。
- **禁止** 同一步骤文本多处定义——steps 模块经 conftest star-import 收编后，跨模块同文本按 import 顺序静默覆盖；写同文本新语义前先查 `bdd/steps/` 既有定义。

### Checklist（搭目录 / 提交前）

- [ ] epic/feature 两层镜像 requirements（kebab→snake），story 级只分 api/ui 两轮。
- [ ] BDD 全在 tests/bdd/：features 唯一池 + steps 层级×域 + 双 runner；feature 内无 scenario/ 子目录。
- [ ] pyproject：五 marker 全注册 + addopts `-m 'not e2e'`。
- [ ] 根 conftest：`env_config` + `base_url` + 能力门控 autouse fixture；api/ui 路径自动打标 hook；bdd/conftest：steps star-import 收编 + scenario_context 唯一。
- [ ] runner 与 feature 1:1 同名绑定，pytestmark 自报形态（scenario=api+scenario，e2e=ui+e2e）。
- [ ] `pytest --collect-only -q` 场景全收集；`-m smoke` / `-m e2e` 过滤符合预期。
