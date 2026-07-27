---
name: pytest-ao-scaffold
description: 搭建接口自动化的四层脚手架（AO/Service/Factory/Model）。当用户要「新建测试模块/加接口/搭分层骨架/写 AO/写 Service/写 Factory/写 Model」，或提到 AO 四层架构时使用。遵循项目硬约定：项目 Model 基类（若有，如 JavaBaseModel）+ 项目 Model 序列化方法（如 to_payload）、项目 Fake 工具（若有）、项目断言工具（若有，如 assert_api_result_success/require_success）、项目测试上下文机制（若有，如 TestContext+CtxKeys）、项目各后端按 ao/<backend>/ 目录分、项目 AO 基类（若有）不加端点前缀。用例设计查 pytest-api-test-case-design，建模约束看项目本地 .claude/rules/pytest-model.md（若有），接入全流程查 pytest-onboard-new-api，Allure 看 pytest-allure-report，审查看 pytest-ao-architecture-reviewer。
---

# pytest-ao-scaffold —— 四层脚手架

## 这个 skill 解决什么

把一个后端 Controller 接口接入测试，按 **AO / Service / Factory / Model** 四层搭好骨架（不含用例设计）。四层边界硬约束见项目本地 `.claude/rules/pytest-ao-layer.md`（若有，先确认存在再读，缺失跳过）；本 skill 给模板。

## 🚨 项目硬约定（搭之前必读，按项目实际确认）

1. **Model** 继承项目 Model 基类（若有，如 `JavaBaseModel`，位于项目 models 模块），序列化用项目 Model 序列化方法（若有，如 `to_payload()`，**禁**裸 `model_dump()`）。
2. **Factory** 注入项目 Fake 工具（若有，如项目 `utils/fake.py` 的 `Fake`），**禁**裸 `from faker import Faker`。
3. **成功判定**用项目响应包装类（若有，如 `ApiResult`）的 `is_success`（如 `code == 0`）；Service 层硬断言用项目断言工具（若有，如 `assert_api_result_success` 或 `require_success`）。
4. **跨步骤状态**走项目测试上下文机制（若有，如 `TestContext` + `CtxKeys`，位于项目 constants）。
5. **多后端**：按项目实际后端分 `ao/<backend>/` 目录（如 `platform`/`test`，按项目实际后端名替换）；端点路径按项目 `settings.yaml` 全路径约定，项目 AO 基类（若有，如 `BaseAO`）**不加前缀**。
6. 登录令牌由项目登录 fixture（若有，如 `session_auth`）注入共享客户端；加密 / 签名按项目实际（若有，按项目约定）。

> 以上均为项目约定，**搭之前先确认项目实际有哪些基类 / 工具 / 后端**，有则用，无则按本 skill 通用模板落地。

## 核心架构：四层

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

> 目录路径为通用示例，按项目实际目录结构替换。

## 各层骨架模板

### Model（`models/user.py` 节选，示例，按项目实际替换）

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

> snake_case 字段名 + 项目 Model 基类的 alias 转换（若有，如 `alias_generator=to_camel` 自动转 camelCase）；项目 Model 序列化方法（若有，如 `to_payload()`）用 `by_alias`。所以后端收到的是 `userCode`，你写 `user_code`。

### AO（`ao/platform/user_ao.py`，示例，按项目实际替换）

```python
from typing import Any
from ao.base_ao import BaseAO  # 示例：项目 AO 基类，按项目实际路径/类名替换
from constants.endpoints import Endpoints  # 示例：项目端点常量，按项目实际路径替换


class UserAO(BaseAO):
    """用户管理 AO（UserController /user）——纯 HTTP 通信。"""

    def create(self, request) -> Any:
        """创建用户。"""
        return self._post(Endpoints.PLATFORM_USER_CREATE, json_data=request.to_payload())  # to_payload 为项目 Model 序列化方法（示例）

    def page(self, request) -> Any:
        return self._get(Endpoints.PLATFORM_USER_PAGE, params=request.to_payload())

    def delete(self, id_list: list[int]) -> Any:
        return self._delete(Endpoints.PLATFORM_USER_DELETE, params={"idList": id_list})
```

- **禁** `if response.code == 0`；**禁** 触碰项目测试上下文（如 TestContext）；**禁**裸 `model_dump()`（用项目 Model 序列化方法，若有）。

### Factory（`data/factories/platform/user_factory.py`，示例，按项目实际替换）

```python
from data.factories.base_factory import BaseFactory  # 示例：项目 Factory 基类，按项目实际路径替换
from models.user import UserCreateRequest


class UserFactory(BaseFactory):
    """用户数据工厂——纯函数构造 Request，注入项目 Fake。"""

    def build_create_request(
        self, username=None, email=None, phone=None, gender=1
    ) -> UserCreateRequest:
        """构建创建用户请求；未传字段用项目 Fake 生成唯一值。"""
        return UserCreateRequest(
            username=username or f"u{self._fake.generate_prefixed_unique_code('', 6, 10)}",  # 项目 Fake 方法，示例
            email=email or self._fake.unique.email(),
            phone=phone or self._fake.unique.phone_number(),
            gender=gender,
        )
```

- **禁** 网络 / 副作用 / 接 context；方法名 `build_*`。

### Service（`services/user_service.py`，示例，按项目实际替换）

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

- 注入 `AO` + `Factory`（**禁**直接持 `api_client`）；**禁** 持项目 Fake、手搓 Request；成功后硬断言、返回业务数据。

## Fixture 装配（`tests/conftest.py`，示例，按项目实际替换）

四件套建好后，在项目测试 conftest 加 session 级 fixture，**用例才能注入**：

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

- session 级；AO 依赖项目登录 fixture（如 `session_auth`，若有）；Factory 依赖项目 Fake fixture（如 `fake`，若有）。
- **懒导入**（在 fixture 内 import），避免循环依赖。

## 正向 vs 负向用例的分层选择

- **正向用例** → 走 Service（Service 内部已硬断言成功）。
- **负向用例** → **直调 AO**（绕过 Service，否则 Service 的硬断言会先抛）。见项目本地 `.claude/rules/pytest-assertion.md`（若有）规则四。

## ❌ 反模式

- AO 里 `if response.code == 0` / 触碰 context / 裸 `model_dump()`。
- Service 持项目 Fake / 手搓 Request / 直连 `api_client`。
- Factory 发网络 / 接 context / 有副作用。
- Model 照搬后端实体表所有字段。
- 建了四件套却忘了在项目测试 conftest 加 fixture（用例注入不到）。

## Checklist

- [ ] Model 继承项目 Model 基类（若有），Request/Response 分离，项目 Model 序列化方法（若有）序列化。
- [ ] AO 继承项目 AO 基类（若有），纯 HTTP，无逻辑/context/裸 `model_dump`。
- [ ] Factory 继承项目 Factory 基类（若有），注入项目 Fake，`build_*` 纯函数。
- [ ] Service 注入 AO+Factory，硬断言后返回业务数据，不持项目 Fake。
- [ ] 项目测试 conftest 已加 ao/factory/service 三个 session fixture。
- [ ] AO 依赖项目登录 fixture（若有），Factory 依赖项目 Fake fixture（若有）。

## 与其它 skill / 规则的分工

- **用例怎么设计**（正/负/批量/边界）→ `pytest-api-test-case-design` skill（同插件内）。
- **接入全流程**（Controller → 四件套 → 用例 → 报告）→ `pytest-onboard-new-api` skill（同插件内）。
- **建模约束**（不照搬实体、Field 约定、分组）→ 项目本地 `.claude/rules/pytest-model.md`（若有，先确认存在再读，缺失跳过）。
- **断言纪律**（require/check 两层）→ 项目本地 `.claude/rules/pytest-assertion.md`（若有，先确认存在再读，缺失跳过）。
- **报告装饰** → `pytest-allure-report` skill（同插件内） / 项目本地 `.claude/rules/pytest-allure.md`（若有）。
