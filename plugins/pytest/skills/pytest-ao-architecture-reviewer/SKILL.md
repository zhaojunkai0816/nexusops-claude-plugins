---
name: pytest-ao-architecture-reviewer
description: 审查测试代码是否符合 AO 四层架构（AO/Service/Factory/Model）。当用户要「审查测试代码架构/检查 service/ao/factory 写得对不对/看分层边界/审查这段测试代码」时使用。给可逐项勾选的审查清单（每项一行），不重复模板——模板查 pytest-ao-scaffold，Model 规则详见 api-test-method 的 references/pytest-model.md，Allure 规则详见 api-test-method 的 references/pytest-allure.md，断言详见 api-test-method 的 references/pytest-assertion.md。
---

# pytest-ao-architecture-reviewer —— 架构合规审查

## 这个 skill 解决什么

审查代码是否符合 AO 四层架构。只给**可勾选的清单**（signal → 验证 → 失败症状），不重复模板。

## 审查流程（4 步）

1. **定位层**：先判断被审文件属于 Model / AO / Factory / Service / Fixture 哪一层（看目录）。
2. **逐项过清单**：按下表逐条验证。
3. **查反模式**：对照「跨层红线」。
4. **跨层一致性**：依赖方向、命名、Allure 标签是否贯通。

## Model 层审查

| 信号 | 验证 | 失败症状 |
| --- | --- | --- |
| 类继承 | 继承项目 Model 基类（若有，如 JavaBaseModel），非裸 pydantic | 序列化不带 alias/extra |
| Request/Response 分离 | `XxxRequest`/`XxxResponse` 后缀，未一类两用 | 一个类既当请求又当响应 |
| 不照搬实体表 | 只含链路读取字段，docstring 注明省略原因 | 字段一堆后端自动填充/只写项 |
| 标量 data | 标量用项目响应包装类泛型（若有，如 `ApiResult[T]`），无空 `XxxResponse` | 为 bool/int 造空响应类 |
| Field 约定 | 必填 `Field(...)` / 可选 `Field(None)` | 裸 `x: str` 无 description |
| 分组校验 | 项目后端校验链分组（若有，如 jakarta groups）→ 私有基类 + 分组子类 | 一个 Request 混多组必填 |

## AO 层审查

| 信号 | 验证 | 失败症状 |
| --- | --- | --- |
| 继承项目 AO 基类 | 类签名 `(api_client, endpoints)`（若有，如 BaseAO） | 自建 HTTP 客户端 |
| 纯通信 | 无 `if response.code` / 无 `context.` / 无 factory | AO 里写业务逻辑 |
| 序列化 | 用项目 Model 序列化方法（若有，如 `to_payload()`），无裸 `model_dump()` | 后端收到 snake_case / None 脏字段 |
| 一 Controller 一 AO | 端点常量都属同一 Controller | 一个 AO 混多个 Controller |
| 端点常量 | 用项目端点常量（若有，如 `Endpoints.X`），无魔法字符串 | 路径散落字符串 |
| 无反向依赖 | 不 import Service | AO 依赖 Service（成环） |

## Factory 层审查

| 信号 | 验证 | 失败症状 |
| --- | --- | --- |
| 继承项目 Factory 基类 | 构造 `(fake)`，存 `self._fake`（若有，如 BaseFactory） | 自建数据生成 |
| 注入项目 Fake 工具 | 无 `from faker import Faker`（用项目 Fake，若有） | 绕过唯一性封装 |
| 纯函数 | 无网络 / 无 `context` 参数 / 无副作用 | Factory 发请求或改全局 |
| 命名 | 方法 `build_*`，返回 `*Request` | `get_*`/`make_*` 命名 |
| 必填显式 | 必填参数显式列出，可选走 `**overrides` | 全 `**kwargs` 无类型 |

## Service 层审查

| 信号 | 验证 | 失败症状 |
| --- | --- | --- |
| 注入 AO+Factory | 构造 `(xxx_ao, xxx_factory)`，**无 `api_client`** | Service 直连客户端 |
| 不持项目 Fake | 无 `self._fake`（红线） | Service 持有数据生成器 |
| context 取参 | 项目测试上下文取参（若有，如 `test_context.get_or_raise(CtxKeys.X)`） | 魔法字符串 key |
| 用 Factory | `self.user_factory.build_*`，无手搓 Request | `XxxRequest(...)` 直构 |
| 硬断言 | 项目断言工具硬断言（若有，如 `assert_api_result_success` / `require_success`，无 `check_*`） | Service 里用软断言 |
| 返回业务数据 | 返回 dict / model，非项目响应包装类 | 把响应包装类抛给上层 |
| 写回 context | 结果写回项目测试上下文（若有）供后续步骤 | 跨步骤靠返回值传 |

## Fixture 装配审查

| 信号 | 验证 | 失败症状 |
| --- | --- | --- |
| scope | session 级（ao/factory/service） | function 级导致每用例重建 |
| AO 依赖 | 依赖项目登录 fixture（如有 `session_auth`）+ 对应 `*_client` | AO 没鉴权 / 绑错后端 |
| Factory 依赖 | 依赖项目 Fake fixture（如有 `fake`） | Factory 拿不到项目 Fake |
| 懒导入 | fixture 内 import（避免循环） | 模块顶部 import 成环 |
| 位置 | ao/factory/service fixture 在项目测试 conftest | 放错 conftest 注入不到 |

## Allure 报告审查

| 信号 | 验证 | 失败症状 |
| --- | --- | --- |
| 分层 | API 用 Epic/Feature/Story，单测用 suite/sub_suite，未混 | API 测试用 suite/sub_suite |
| Epic/Feature | 模块级常量 + pytestmark 复用 | 每个类重写 |
| Title | 每方法有中文 title；参数化用 `{}`/`ids` | 裸 `test_xxx[0]` / title 含 `{...}` |
| Severity | 每方法标 severity | 无优先级 |
| step | 多请求拆 step ≤5-7、命名业务化 | 「step1」无意义名 |
| attach | 走项目 allure 工具（若有），无手写 / 重复 attach | `allure.attach(json.dumps(...))` |

## 跨层红线（见 api-test-method 的 references/pytest-ao-layer.md）

- AO 触碰项目测试上下文 / 写业务逻辑 / 用裸 `model_dump`。
- Factory 触碰网络 / context / 有副作用。
- Service 直连 `api_client` / 持项目 Fake / 绕 Factory 手搓 Request。
- 依赖成环；用 `status_code == 200` 判成功（应项目响应包装类的 `is_success`，若有）。
- 端点魔法字符串（应项目端点常量，如有 `Endpoints.X`）。

## 一页纸总清单

- [ ] **层归属**：每文件落在正确层目录、命名后缀对。
- [ ] **依赖方向**：Service→AO+Factory，AO→项目 AO 基类+端点常量+Model，Factory→项目 Fake+Model，无环。
- [ ] **Model**：项目 Model 基类（若有）、Request/Response 分离、项目 Model 序列化方法（若有）、不照搬实体。
- [ ] **纯度**：AO 纯通信、Factory 纯函数、Service 不持项目 Fake 不碰 api_client。
- [ ] **Fixture**：session 级、AO 依赖项目登录 fixture+正确 client、懒导入。
- [ ] **断言**：Service 硬断言（项目断言工具，无 `check_*`）、成功判项目响应包装类 `is_success`（若有）。
- [ ] **Allure**：分层正确、Title+Severity 齐全、attach 走项目 allure 工具（若有）。

## 参考

- 模板：`pytest-ao-scaffold`（同插件内）；Model 规则：详见 `api-test-method` 的 references/pytest-model.md；断言：详见 `api-test-method` 的 references/pytest-assertion.md；Allure：详见 `api-test-method` 的 references/pytest-allure.md；红线：详见 `api-test-method` 的 references/pytest-ao-layer.md。
- canonical 产物：项目内 canonical 实现文件（若有，按项目实际路径替换）。
