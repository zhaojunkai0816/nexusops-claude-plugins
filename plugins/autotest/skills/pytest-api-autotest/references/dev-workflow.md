# dev-workflow —— 接口测试开发全流程（开发形态）

接口测试开发的端到端实操：**搭四层基建 → 设计用例 → Allure 装饰出报告**。设计用例有两个入口——**需求侧**（跟 story 交付，AC 先行，正向交付常态）与**实现侧**（存量接口补测），两者在八步推导法合流。规则硬约束（四层边界 / 断言纪律 / Allure 规范 / 建模规范）在本 skill references/（总纲路由表见 [../SKILL.md](../SKILL.md)），本文件给流程与模板。

## 工作流总览

| 阶段 | 内容 | 章节 |
| --- | --- | --- |
| 一、搭四层基建 | 冒烟 → 读契约 → Model → Endpoints → AO+Factory → Service+Fixture | 下文「一」 |
| 二、设计用例 | AC 映射（需求侧）+ 八步推导法（正/负/批量/边界）+ 接口类型指引 | 下文「二」+ [case-design.md](case-design.md) |
| 三、装饰与验收 | Allure 装饰 → 本地冒烟 → 真机 → 报告 | 下文「三」 |

> 其他场景：审查测试代码 → 本 skill 审查形态（[architecture-review.md](architecture-review.md)）；BDD 流程测试 → `autotest:pytest-bdd`；utils 单测 → `autotest:pytest-unit-test`。

## 🚨 项目硬约定（搭之前必读，按项目实际确认）

1. **Model** 继承项目 Model 基类（若有，如 `JavaBaseModel`），序列化用项目方法（若有，如 `to_payload()`，**禁**裸 `model_dump()`）。
2. **Factory** 注入项目 Fake 工具（若有，如 `utils/fake.py` 的 `Fake`），**禁**裸 `from faker import Faker`。
3. **成功判定**用项目响应包装类（若有，如 `ApiResult.is_success` 即 `code == 0`，非 HTTP 200）；Service 层硬断言用项目断言工具（若有，如 `assert_api_result_success` / `require_success`）。
4. **跨步骤状态**走项目测试上下文（若有，如 `TestContext` + `CtxKeys`）。
5. **多后端**：按项目后端分 `ao/<backend>/` 目录（如 `platform`/`test`，按项目实际后端名替换）；端点按项目端点配置全路径约定，项目 AO 基类（若有）**不加前缀**。
6. 登录令牌由项目登录 fixture（若有，如 `session_auth`）注入共享客户端；加密/签名按项目实际约定。

> 搭之前先确认项目实际有哪些基类/工具/后端——有则用，无则按本 skill 通用模板落地。

## 一、搭四层基建

### 核心架构：四层

```
Test ──只调 Service、做断言──▶ Service ──context 取参─▶ Factory.build_* ──▶ AO ──▶ APIClient ──▶ 项目响应包装类
                                  ▲                                                              │
                                  └──────────── 写回 context ────────────────────────────────────┘
```

| 层 | 目录 | 基类 | 一句话 |
| --- | --- | --- | --- |
| Model | `models/<name>.py` | 项目 Model 基类（若有，如 JavaBaseModel） | Request/Response 类型契约 |
| AO | `ao/<backend>/<name>_ao.py` | 项目 AO 基类（若有，如 BaseAO） | 纯 HTTP，一 Controller 一 AO |
| Factory | `data/factories/<backend>/<name>_factory.py` | 项目 Factory 基类（若有，如 BaseFactory） | 纯数据构建，注入项目 Fake |
| Service | `services/<name>_service.py` | （无基类） | 编排 AO+Factory+context+断言 |

> 目录路径为通用示例，按项目实际目录结构替换。四层职责边界与跨层红线详见 [structure-rules.md](./structure-rules.md)「一」。

### 步骤 0：先定环境，再冒烟（确认接口能通）

- **先定环境**：多环境项目按 [environment-config.md](environment-config.md) 落 `config/environments.yaml`（环境差异：主机/账号引用/数据域/DB/能力开关）+ `utils/env_config.py`（加载与校验），用 `TEST_ENV`（缺省 `local`）或 `--env` 选环境；环境无关的端点路径树放 `config/settings.yaml`；单环境项目可简化为 `base_url` 环境变量回退。环境差异进 YAML、行为差异用 `capabilities`，不进代码分支。
- 确认项目登录 fixture（如有 `session_auth`）能登录（选中环境的 `base_url` 可达、对应 `.env.<env>` 配好账号凭据）；多角色场景走 `account("role")` 取账号池。
- 手写一条最小冒烟：直调 AO，项目断言工具硬断言成功（如有 `assert_api_result_success(response)`），确认成功 code（按项目约定，如 `code == 0`）。
- 需求侧交付且后端未就绪时，冒烟**顺延**到后端联调就绪——四层基建与用例可先行，不空等。

### 步骤 1：读契约，抽 4 项

契约来源按入口定：**实现侧**在后端仓库定位 Controller 抽（下文 1-4）；**需求侧**先从 story 的 tech spec / 接口文档抽，后端联调就绪后按实际实现校准——出入处**以实际契约为准修 Model**（spec 是意图，wire 上跑的是真相），并回写 spec 漂移。抽的 4 项（这也是「二、设计用例」八步法第 1 步的输入，一次抽好两处用）：

1. **端点**：`@PostMapping("/xxx")` 路径（填进项目端点配置，如有 `settings.yaml` 的 `endpoints` 树）。
2. **参数类型**：`@RequestBody XxxRequest` / `@RequestParam` / `@PathVariable` / `List<Entity>`（批量契约）。
3. **返回包裹**：项目响应包装类（如有 `ApiResult<T>`，成功 code 按项目约定）——参照项目全局异常处理器现状（Grep `@RestControllerAdvice` / `ApiResult`，按项目既有模式）。
4. **校验注解/切面**：`@Valid`、jakarta validation（如有 `@NotBlank`/`@Size`/`@Pattern`/groups）、`@PreAuthorize`（权限码）、自定义校验。

### 步骤 2：建 Model

建模硬约束（不照搬实体、Field 约定、分组）详见 [structure-rules.md](structure-rules.md)「二」。模板（`models/user.py` 节选，示例，按项目实际替换）：

```python
from typing import Optional
from pydantic import Field
from models.common import JavaBaseModel  # 示例：项目 Model 基类，按项目实际路径/类名替换


class UserCreateRequest(JavaBaseModel):
    """创建用户请求（参照后端 UserController.create 链路）。

    有意省略：id（后端生成）、createTime/updateTime（自动填充）。
    """

    username: str = Field(..., description="用户名")
    email: Optional[str] = Field(None, description="邮箱")
    phone: Optional[str] = Field(None, description="手机号")
    gender: Optional[int] = Field(1, description="性别 1男 2女")


class UserDetailResponse(JavaBaseModel):
    """用户详情响应（extra=ignore 兜底后端多余字段）。"""

    id: int = Field(..., description="用户ID")
    user_code: str = Field(..., description="用户编码")
    username: str = Field(..., description="用户名")
```

> snake_case 字段名 + 项目 Model 基类的 alias 转换（若有，如 `alias_generator=to_camel`）；项目序列化方法（若有，如 `to_payload()`）用 `by_alias`——所以后端收到 `userCode`，你写 `user_code`。

### 步骤 3：加 Endpoints 常量

- 项目端点配置（如有 `config/settings.yaml`）：在 `endpoints.<backend>.<module>` 下加路径（**全路径**，无前缀，按项目约定）。
- 项目端点常量（如有 `constants/endpoints.py`）：加 `Endpoints.XXX = "<backend>.<module>.<action>"` 点分 key。
- 端点 fixture（项目根 conftest，若有）会自动扁平化。

### 步骤 4：建 AO + Factory

AO（`ao/platform/user_ao.py`，示例，按项目实际替换）：

```python
from typing import Any
from ao.base_ao import BaseAO  # 示例：项目 AO 基类，按项目实际路径/类名替换
from constants.endpoints import Endpoints  # 示例：项目端点常量，按项目实际路径替换


class UserAO(BaseAO):
    """用户管理 AO（UserController /user）——纯 HTTP 通信。"""

    def create(self, request) -> Any:
        """创建用户。"""
        return self._post(Endpoints.PLATFORM_USER_CREATE, json_data=request.to_payload())

    def page(self, request) -> Any:
        return self._get(Endpoints.PLATFORM_USER_PAGE, params=request.to_payload())

    def delete(self, id_list: list[int]) -> Any:
        return self._delete(Endpoints.PLATFORM_USER_DELETE, params={"idList": id_list})
```

Factory（`data/factories/platform/user_factory.py`，示例，按项目实际替换）：

```python
from data.factories.base_factory import BaseFactory  # 示例：项目 Factory 基类，按项目实际路径/类名替换
from models.user import UserCreateRequest


class UserFactory(BaseFactory):
    """用户数据工厂——纯函数构造 Request，注入项目 Fake。"""

    def build_create_request(
        self, username=None, email=None, phone=None, gender=1
    ) -> UserCreateRequest:
        """构建创建用户请求；未传字段用项目 Fake 生成唯一值。"""
        return UserCreateRequest(
            username=username or f"u{self._fake.generate_prefixed_unique_code('', 6, 10)}",
            email=email or self._fake.unique.email(),
            phone=phone or self._fake.unique.phone_number(),
            gender=gender,
        )
```

> AO 禁业务逻辑/context/裸 `model_dump`；Factory 禁网络/副作用/context——完整红线见 [structure-rules.md](./structure-rules.md)「一」。

### 步骤 5：建 Service + Fixture 装配

Service（`services/user_service.py`，示例，按项目实际替换）：

```python
import logging
from ao.platform.user_ao import UserAO
from data.factories.platform.user_factory import UserFactory
from utils.assert_utils import assert_api_result_success  # 示例：项目断言工具，按项目实际路径/函数名替换

log = logging.getLogger(__name__)


class UserService:
    def __init__(self, user_ao: UserAO, user_factory: UserFactory):
        self.user_ao = user_ao
        self.user_factory = user_factory

    def create(self, username=None, email=None, phone=None, gender=1) -> dict:
        request = self.user_factory.build_create_request(
            username=username, email=email, phone=phone, gender=gender
        )
        log.info(f"创建用户 | username={request.username}")
        result = self.user_ao.create(request)
        assert_api_result_success(result)  # 项目断言工具硬断言（Fail-Fast，若有）
        data = result.safe_data  # 项目响应包装类取数方法，示例
        log.info(f"创建用户成功 | id={data.get('id')} | userCode={data.get('userCode')}")
        return data
```

> Service 注入 `AO`+`Factory`（禁直持 `api_client`、禁持 Fake、禁手搓 Request）；只用硬断言；返回业务数据不抛包装类——断言纪律详见 [assertion-rules.md](./assertion-rules.md)。

四件套建好后，在项目测试 conftest 加 session 级 fixture，用例才能注入：

```python
@pytest.fixture(scope="session")
def user_ao(platform_client, endpoints, session_auth):  # session_auth 为项目登录 fixture（若有）
    """用户 AO（绑定 platform_client，依赖会话登录）。"""
    return UserAO(platform_client, endpoints)


@pytest.fixture(scope="session")
def user_factory(fake):  # fake 为项目 Fake fixture（若有）
    return UserFactory(fake)


@pytest.fixture(scope="session")
def user_service(user_ao, user_factory):
    return UserService(user_ao, user_factory)
```

- AO 绑哪个客户端按项目实际后端（如 `platform` 模块 → `platform_client`）；多后端共享同一登录令牌（若项目约定）。
- **懒导入**（fixture 内 import）避免循环依赖。

### 会话令牌与前置数据

- 项目若无预置数据体系，用 `.env` 超管经项目登录 fixture（如有 `session_auth`）登录即可。
- 需要业务数据（如用户）→ 测试内 `xxx_service.create()` 建并 `finally` 清理（参照项目 canonical CRUD 用例，若有）。

## 二、设计用例：AC 映射 + 八步推导法

用例设计有两个入口，按交付场景选，最终在同一用例集合流。共同底线：**AC 是验收真相源**——每条正向用例都能回溯到 story 的某条 AC；八步推导法补的是 AC 覆盖不到的实现级负向/边界，不是替代 AC。

| 入口 | 何时用 | 走法 |
| --- | --- | --- |
| **需求侧（正向交付，常态）** | 跟 story 走的新功能开发，后端可能同链路进行中 | 先 AC→用例映射（下「需求侧入口」），再用八步推导法补全 |
| **实现侧（逆向补测）** | 存量接口补测试、覆盖率缺口驱动的补测 | 直接八步推导法（下「实现侧入口」），正向用例事后回填 AC 关联 |

### 需求侧入口：AC → 用例映射（先做）

1. 读 story 的 AC（Given-When-Then），逐条转业务场景用例：Given=前置数据（Service 建）、When=接口动作、Then=业务终态断言（断言纪律见 [assertion-rules.md](assertion-rules.md)）。
2. **字段校验对账（硬性，AC 映射完不是终点）**：凡 Request DTO 带 jakarta 校验注解的接口，必跑八步推导法第 1-2 步扫后端注解，产「注解 → 用例」对账矩阵（covered / n-a / skip 三态，模板见 [case-design.md](case-design.md)「四」对账矩阵节）——真相源是后端 DTO 注解，story 没提也照样扫，禁静默遗漏。AC 写不清的实现细节（错误码、校验分支、边界值、批量语义）→ 同样记**待补清单**，交第 2-4 步从后端实现确认。
3. 后端未就绪：四层基建照「一」先行（契约从 tech spec / 接口文档抽），用例可先写、按项目约定标注待联调（如 `skip` 标「待后端就绪」）；后端就绪后跑「步骤 0 冒烟」校准，出入回写 spec。
4. 测试发现 AC 之外的必要场景 → 别私造 AC：用例注释挂对应业务规则/需求条目号；确实无出处就如实标「超 AC 补强」，交需求侧裁决是否回写 story。

### 实现侧入口：八步推导法（从后端校验链路反推）

从**后端校验链路**反推该测哪些用例。步骤 1 已在「阶段一」完成则跳过。

### 1. 定位契约

见「一、步骤 1」抽的 4 项（端点/参数类型/返回包裹/校验注解）。

### 2. 扫校验注解（项目后端校验链，按项目实际）

- jakarta（若有）：`@NotBlank`/`@NotEmpty`/`@NotNull`/`@Size(min,max)`/`@Pattern(regexp)`/`@Email`/`@Min`/`@Max`/`@Valid`（级联）/groups（分组）。
- 权限：`@PreAuthorize` 的权限码 → 权限契约用例（无权限应失败，错误码按项目约定，如 `ACCESS_DENIED`(11005)——agent 运行时 Grep 项目全局异常处理器确认）。
- 这些注解在 Controller 入口 / Service 之前生效，先于业务校验。

### 3. 追 Service 校验链

Controller → Service → 抛业务异常（如有 `BizException(CommonResultCode.X)`，按项目实际）。grep Service 里的 `throw new BizException(...)` / `Assert.xxx`，收集所有校验点与对应 code + message。

### 4. 按确定性分类（决定能否硬断言）

| 类别 | 能否硬断言 message | 例子 |
| --- | --- | --- |
| **确定性** | ✅ 可硬等 / contains | 必填缺失、格式非法、长度越界 |
| **配置依赖** | ⚠️ 依赖字典/配置，跨环境不稳 | 枚举字典值、业务规则配置 |
| **状态依赖** | ⚠️ 依赖前置数据状态 | 已存在、已启用、被引用 |

确定性 → 硬断言或 `check_msg_contains`；配置/状态依赖 → 只断失败（`check_failed`），不硬等 message。

### 5. 设计用例集

- **正向**：走 Service（隐式信任硬断言），验业务终态。
- **字段格式参数化**：`@pytest.mark.parametrize` 覆盖 `@Pattern`/`@Size`/`@Email` 各分支。
- **重复/已存在**：建一条再建同名，期望失败。
- **契约**：`List<Entity>` 批量取首元素？`id` 不存在？——测后端的实际契约。

### 6. 负向用例绕过 Service 直调 AO

**正向走 Service，负向必须直调 AO**——Service 内部硬断言成功，负向若走 Service 会被它先挡掉；拿到失败响应后用 `check_failed` + `check_msg_contains`。完整断言纪律见 [assertion-rules.md](./assertion-rules.md) 规则四。

### 经验捷径表（信号 → 决策）

| 后端信号 | 测试决策 |
| --- | --- |
| Service 内硬断言成功（如 `assert_api_result_success`） | 负向**必须**绕过 Service 直调 AO |
| `@PreAuthorize("hasAuthority('x:add')")` | 权限契约用例：无权限期失败错误码（按项目约定） |
| 抛业务异常（如 `BizException(CommonResultCode.X)`） | 用对应 code 断言；message 用 `contains` 不精确等 |
| `List<Entity>` 入参 | 批量契约用例：取首元素 / 整批 / 空列表 |
| `id` / `ver` 字段 | 不存在 / 脏数据（乐观锁 `ver`）用例 |
| 后端**无校验**的字段 | `pytest.mark.skip(reason=...)`，别写脆弱失败用例 |
| 失败 message 带动态片段（ID/时间） | `check_msg_contains` / 正则，**禁精确等** |

### 项目错误响应分层（速查，按项目实际）

- **HTTP 200 + 成功 code**：业务成功（成功码按项目约定，如 `code==0`）。
- **HTTP 200 + 失败 code**：业务失败——负向用例的主战场。
- **HTTP 400**：参数校验（jakarta `@Valid`，若有）/ JSON 不可读。
- **HTTP 401**：令牌无效/过期/撤销。**HTTP 403**：权限不足。**HTTP 404**：接口不存在。
- **HTTP 500**：系统错误——通常是后端 bug，标 `xfail`。部分接口对异常输入返回 500 而非干净业务码，这类用 `xfail(strict=False)` 或只断失败 code。

### 按接口类型的细化指引

| 接口类型 | 指引 | 要点 |
| --- | --- | --- |
| 写操作（新增/修改/删除） | [case-design.md](case-design.md)「一」 | 字段参数化指向、重复/不存在、批量契约、乐观锁 |
| 状态切换（启用/禁用） | [case-design.md](case-design.md)「二」 | `selectByIds.get(0)` 陷阱、幂等、前置状态 |
| 查询（分页/列表/详情/标量） | [case-design.md](case-design.md)「三」 | 断**结构**不断 code、`total ≥1/==0`、分页边界、标量 `ApiResult[T]` |
| 字段校验（金额/日期/枚举/必填） | [case-design.md](case-design.md)「四」 | 基线+篡改+双向断言、注解→用例映射、无校验 skip |

## 三、Allure 装饰与报告

> 硬约束（分层禁混用、Title/Severity/id 必填、反模式）详见 [pytest-allure.md](./allure-rules.md)，本节只讲怎么做。

### 装饰器速查表

| 位置 | 装饰器 | 说明 |
| --- | --- | --- |
| 模块顶部（pytestmark） | `@allure.epic` + `@allure.feature` | API 测试的业务线 / 功能模块 |
| 模块顶部（pytestmark） | `@allure.tag("XxxController")` | 可选，按 Controller 筛选 |
| 类 | `@allure.story("...")` | 场景分组（API）；多 Feature 文件用 `@allure.feature` |
| 方法 | `@allure.title("...")` + `@allure.severity(...)` + `@allure.id(...)` | 必填（id 唯一稳定） |
| 方法（可选） | `@allure.issue(url, name)` / `@allure.link` | 关联缺陷 / 需求 |

> **单测**（项目单测目录）不用 Epic/Feature/Story，改用类级 `@allure.suite` + `@allure.sub_suite`（分层禁混用细则见 [pytest-allure.md](./allure-rules.md) 规则一）。

### 用模块级常量复用 Epic / Feature

```python
import allure
import pytest

# 项目 allure 常量（若有，如 constants/allure.py），按项目实际路径/常量名替换
from constants.allure import EPIC_XXX, FEATURE_XXX

pytestmark = [
    allure.epic(EPIC_XXX),
    allure.feature(FEATURE_XXX),
    allure.tag("UserController"),
]


@allure.story("查询")
@pytest.mark.platform  # 示例标记，按项目实际 marker 替换
class TestUserQuery:
    @allure.title("分页查询用户：默认分页返回 records 与 total")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.id(1001)
    def test_page_default(self, user_service): ...
```

多 Feature 文件（一个文件两个功能）：模块级只挂 `allure.epic`，每个类用 `@allure.feature(...)` 各自标。

### 参数化 title：占位符 vs ids

```python
# 方式一：{} 占位符（必须与参数名完全一致）
@pytest.mark.parametrize("status", [0, 1])
@allure.title("按状态 {status} 过滤用户")
def test_filter(status): ...

# 方式二：ids（优先级更高，覆盖占位符）
@pytest.mark.parametrize("status", [0, 1], ids=["禁用", "启用"])
@allure.title("按状态过滤用户")
def test_filter(status): ...
```

二选一（占位符 / ids 的禁令与细则见 [pytest-allure.md](./allure-rules.md) 规则二）。

### step 拆分

请求级 step 由 APIClient 基建自动产生（见下「attach 报文留痕」），用例无需为「报告有步骤」手写；本节约束**业务动作 step**——多请求 / 流程 / 循环请求用例按业务动作拆 `with allure.step("..."):`（每个动作至少一个，断言归入对应动作；单接口单断言用例无需）。粒度约定（≤5-7、嵌套 ≤2、命名业务化）见 [pytest-allure.md](./allure-rules.md) 规则四：

```python
def test_user_crud_lifecycle(self, user_service):
    with allure.step("创建用户"):
        created = user_service.create()
    with allure.step("禁用并校验状态"):
        user_service.update_status([created["id"]], 0)
        check_field_equals(user_service.get_by_id(created["id"]), "status", 0)  # 软断言走项目 check_*
```

### attach 报文留痕（请求级 step 收口）

不手写 `allure.attach(json.dumps(...))`，走项目 allure 工具（若有；**签名按项目工具实际**，参数顺序/默认 name 各项目不同）。项目 APIClient **自动留痕每次请求/响应且收口为请求级 step**——attach 挂 step 内、禁裸挂测试级：

```python
# APIClient 统一请求出口内（示例，按项目实际工具替换）
with allure.step(f"{method} {path} → {raw.status_code}"):
    attach_json(request_meta, name="request")
    attach_response(result)
```

收口后任何用例（含最简单单接口）报告都自动有请求步骤结构——细则（禁裸挂测试级、禁重复 attach 同一报文）见 [pytest-allure.md](./allure-rules.md) 规则五。

### 本地冒烟 → 真机 → 报告

```bash
# 语法 + 收集检查（无需后端）
poetry run python -m py_compile ao/<backend>/<name>_ao.py services/<name>_service.py
poetry run pytest --collect-only -q

# 真机跑（需对应后端起）
poetry run pytest tests/epic_xxx/feature_xxx/api/test_<name>.py -v   # 路径示例，按项目实际

# 看报告（需 allure CLI：brew install allure）
allure serve allure-results
allure generate allure-results -o pytest-allure-report --clean && open pytest-allure-report/index.html
```

## Checklist

- [ ] 正向用例可回溯 story AC（需求侧入口）；AC 覆盖不到的负向/边界由八步推导法补齐。
- [ ] Controller 4 契约已抽（端点 / 参数类型 / 返回包裹 / 校验注解）；需求侧先按 spec 抽、联调后按实际校准。
- [ ] Model 继承项目 Model 基类（若有），Request/Response 分离；序列化走项目方法（无裸 `model_dump`）。
- [ ] AO 继承项目 AO 基类（若有），纯 HTTP 无逻辑；Factory 注入项目 Fake、`build_*` 纯函数。
- [ ] Service 注入 AO+Factory、硬断言后返回业务数据；项目测试 conftest 加了 3 个 session fixture（懒导入）。
- [ ] 用例按八步法覆盖正/负/批量/边界；负向直调 AO；无校验字段 skip 不硬凑。
- [ ] 校验注解对账矩阵齐（带 jakarta 注解的接口必带）：每条注解 covered / n-a 有着落、无注解字段进 skip 记录，无静默遗漏（见 [case-design.md](case-design.md)「四」）。
- [ ] Allure：API 用 Epic/Feature/Story（模块级常量）+ Title + Severity + id；参数化 title 无 `{...}` 字面量；多请求用例按业务动作拆 step；APIClient 留痕收口请求级 step。
- [ ] `py_compile` + `--collect-only` 通过；真机跑通；报告分层正确。
