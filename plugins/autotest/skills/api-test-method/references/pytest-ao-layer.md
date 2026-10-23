---
name: pytest-ao-layer
description: AO 四层架构（AO/Service/Factory/Model）边界硬约束——职责划分、依赖方向、禁止越界。搭脚手架看 autotest:pytest-api-dev，审查看 autotest:pytest-ao-architecture-reviewer，字段建模看 pytest-model.md。
---

# AO 四层架构边界（硬约束）

> nexusops 接口自动化采用 **AO / Service / Factory / Model** 四层。本规则是「必须 / 禁止」，
> 做法查 `autotest:pytest-api-dev` skill（「一、搭四层基建」），审查清单查 `autotest:pytest-ao-architecture-reviewer` skill。

## 核心原则

一次请求的生命周期：`Test → Service → AO → APIClient → ApiResult`，跨步骤状态走 `TestContext`。

| 层 | 目录 | 职责 | 一句话 |
| --- | --- | --- | --- |
| **AO** | `ao/<backend>/` | 纯 HTTP 通信 | 一个 Controller 一个 AO，只发请求 |
| **Service** | `services/` | 业务编排 | 从 context 取参 → Factory 构造 → AO 发请求 → 断言 → 写回 context |
| **Factory** | `data/factories/<backend>/` | 纯数据构建 | 注入 Fake，纯函数构造 Request，无副作用 |
| **Model** | `models/` | 类型契约 | 继承 `JavaBaseModel`，Request/Response 分离 |

> `<backend>` ∈ {`platform`, `test`}，对应两个后端。每层文件同名便于 grep（如 `user_ao.py` / `user_service.py` / `user_factory.py` / `user.py`）。

## AO 层（纯通信）

- 继承 `BaseAO`（`ao/base_ao.py`），一个 Controller 一个 AO。
- 只用 `_post` / `_get` / `_put` / `_delete` 发请求；序列化一律 `request.to_payload()`。
- **禁止** `model_dump()`（不带 alias / 不排除 None，后端收到脏字段）。
- **禁止** 业务逻辑（`if response.code == 0: ...` 属于 Service/Test，不属于 AO）。
- **禁止** 触碰 `TestContext`（AO 不知道业务上下文）。
- **禁止** 依赖 Service（依赖单向：Service → AO）。
- 端点经 `self._get_endpoint(KEY)` 取；**nexusops 的端点已是 `settings.yaml` 全路径**，`BaseAO` 不加任何前缀（与 pcx 的 `/pty` 前缀不同——勿混淆）。

## Service 层（业务编排）

- 构造注入 `AO` + `Factory`；**禁止**直接注入 `api_client`（绕过 AO）。
- 业务参数从 `TestContext` 取（`test_context.get_or_raise(CtxKeys.X)`）。
- 成功后**硬断言**（`assert_api_result_success` 或 `require_success`，二者等价 Fail-Fast），返回业务数据（dict / model），**禁止**把 `ApiResult` 整个抛给上层。
- 结果写回 `TestContext` 供后续步骤用。
- **禁止**持有 `Fake`（`self._fake` 是反模式——数据构建是 Factory 的事）。
- **禁止**手搓 `XxxRequest(...)`——必须用 Factory 的 `build_*`。
- 跨步骤编排涉及多 Service 时，靠 fixture 装配，**禁止** Service 之间循环依赖。

## Factory 层（纯数据构建器）

- 继承 `BaseFactory`（`data/factories/base_factory.py`），构造注入项目 `Fake`（`utils/fake.py`）。
- **禁止** `from faker import Faker` 直接用——统一走项目 `Fake` 封装（唯一性 / 业务码生成）。
- 纯函数：**无网络、无副作用、不接 `context` 参数**。
- 方法名 `build_*`，必填参数显式列出，可选参数走 `**overrides`。

## Model 层（类型契约）

- 继承 `JavaBaseModel`（`models/common.py`）；建模规范见 `pytest-model.md`。
- **禁止**裸 `pydantic.BaseModel`。
- Request / Response 分离（`XxxRequest` / `XxxResponse` 后缀）；标量 `data` 直接用 `ApiResult[T]`，**禁止**为标量造空 `XxxResponse`。

## 依赖方向（单向无循环）

```
Service → AO + Factory
AO      → BaseAO + Endpoints + Model
Factory → Fake + Model
```

- **禁止**反向依赖（AO 依赖 Service、Factory 依赖 AO 等）。
- **禁止**循环依赖。跨 Service 需求 → 抽第三方 Service 或在 fixture 层装配。

## 跨层红线

| 红线 | 说明 |
| --- | --- |
| AO 触碰 TestContext | AO 不知业务上下文 |
| AO 写业务逻辑 / 判 code | 判定属于 Service/Test |
| AO 用 `model_dump()` | 必须用 `to_payload()` |
| Factory 触碰网络 / context | Factory 是纯函数 |
| Factory 有副作用（改全局、发请求） | 纯构建，可重复调用 |
| Service 直接用 `api_client` | 必须经 AO |
| Service 持有 `Fake` | 数据构建归 Factory |
| Service 绕过 Factory 手搓 Request | 必须用 `build_*` |
| 依赖成环 | 单向无循环 |
| 端点魔法字符串 | 用 `Endpoints.X` 常量（`constants/endpoints.py`） |
| 用 `status_code == 200` 判成功 | 用 `response.is_success`（`code == 0`，业务码非 HTTP 码） |

## Checklist（提交前）

- [ ] AO 只发请求，无业务逻辑、无 context、无 `model_dump`。
- [ ] Service 经 AO + Factory，不碰 `api_client`、不持 `Fake`、不手搓 Request。
- [ ] Factory 纯函数，注入 `Fake`，方法名 `build_*`。
- [ ] Model 继承 `JavaBaseModel`，Request/Response 分离。
- [ ] 依赖单向无环；端点走 `Endpoints` 常量。
- [ ] 成功判定用 `is_success`（`code == 0`），不是 HTTP 200。
