---
name: python-api-design
description: Python 接口边界设计与契约规范：pydantic v2 请求/响应模型分离、字段校验与约束、ORM 映射、统一错误结构与错误码、分页/幂等/版本、FastAPI 依赖注入与 OpenAPI 注解即契约。当用户要「Python 接口设计、pydantic 模型怎么写、请求响应模型、字段校验、统一错误响应、错误码、分页、幂等、OpenAPI 契约、FastAPI 接口规范」，或提到 Python API 契约时使用。不要用于：REST 通用风格与资源建模的教学（通用部分按项目既有约定）、数据库访问与迁移（查 python:python-data-access）、异步并发正确性（查 python:python-async-runtime）、非 Python 栈接口。
user-invocable: false
paths:
  - "**/*.py"
---

# python-api-design —— Python 接口边界与契约

Python 服务端的契约质量，取决于**边界模型是否完整**：请求、响应、错误、分页全部是模型，OpenAPI 自动生成，前后端按生成的契约对齐。裸 dict 一旦跨层，契约就只剩口头约定。

## 一、边界模型三件套

每个业务域至少三组模型，**禁止一个模型同时承担读写**：

| 模型 | 用途 | 关键纪律 |
| --- | --- | --- |
| `XxxCreate` / `XxxUpdate` | 写请求 | 字段白名单、`extra="forbid"`、必填/可选明确 |
| `XxxResponse` | 读响应 | 只放允许对外的字段；敏感字段不出现 |
| `XxxQuery` | 查询参数 | 分页/排序/过滤显式声明，不裸收 `dict` |

- 命名用 `XxxCreateRequest` / `XxxResponse` / `XxxQuery`，不用缩写。
- 响应模型配置 `model_config = ConfigDict(from_attributes=True)` 以支持从 ORM 对象转换。
- 禁止 `extra="allow"` 接收写请求——未知字段被静默忽略或写入，是最常见的越权/脏数据入口。
- 字段描述写进 `Field(description=...)`，OpenAPI 里就是契约文档；枚举值、取值范围、null 语义必须写。

## 二、校验放模型，业务放 service

| 校验类型 | 放哪 | 例子 |
| --- | --- | --- |
| 类型/格式/长度/范围 | pydantic 字段约束 | `Field(min_length=1, max_length=64)`、`conint(gt=0)` |
| 字段间约束 | `@model_validator(mode="after")` | 结束时间晚于开始时间 |
| 依赖外部状态的规则 | service | 用户名唯一、余额充足、状态机合法迁移 |
| 权限 | 依赖/中间件 | 当前用户是否有权操作该资源 |

**禁**在模型校验里查库（模型应可独立单测）；**禁**在 service 里重复做格式校验（模型已挡住）。

写边界模型（请求 / 响应 / 查询三件套）时必读 [`references/templates.md`](references/templates.md)，仅对照纪律不加载。

## 三、统一错误结构

所有业务失败返回同一结构，HTTP 状态码表达类别、响应体 `code` 表达具体业务错误：

```json
{
  "code": "USER_NOT_FOUND",
  "message": "用户不存在",
  "trace_id": "...",
  "details": []
}
```

纪律：

- **错误码分段**：按域前缀（`USER_` / `ORDER_` / `COMMON_`），稳定不变；前端按 code 分支，不按 message 文案。
- **业务异常基类**：`AppError(code, message, status_code, details)`，service 只抛它，不抛 `HTTPException`。
- **全局异常处理器**：把 `AppError` 映射为响应、把未捕获异常映射为 `500` + 通用文案（不泄漏堆栈）、把 pydantic `ValidationError` 映射为 `422` 字段明细。
- **message 面向用户**，内部细节（SQL、堆栈、内部 ID）只进日志。
- 不要用 `{"success": false, "msg": ...}` 与 `{"code": ...}` 两套并存。

pydantic 校验失败由全局异常处理器映射为 `422` + 字段明细（处理器模板见下文 [`references/templates.md`](references/templates.md)）：

```json
{
  "code": "VALIDATION_ERROR",
  "message": "参数校验失败",
  "trace_id": "...",
  "details": [
    {"field": "email", "message": "value is not a valid email address"}
  ]
}
```

定义错误结构 / 异常基类 / 全局异常处理器时必读 [`references/templates.md`](references/templates.md)，仅对照纪律不加载。

## 四、分页 / 过滤 / 排序

- 请求统一 `page` / `page_size`（或 `limit` / `offset`），`page_size` 设上限（如 100）。
- 响应统一分页结构：`items` / `total` / `page` / `page_size`，不要让每个接口自定义。
- 过滤参数显式声明在 `XxxQuery` 模型里，不用 `**filters` 透传。
- 排序字段用白名单校验，禁止直接把用户输入拼进 `order_by`。

## 五、幂等与重试

- **创建类接口**支持幂等键（`Idempotency-Key` 头或业务唯一键），重复提交返回同一结果。
- **PUT/DELETE** 天然幂等；POST 非幂等要在契约里写明。
- 重试只对幂等操作开放；客户端重试与超时策略写进契约文档。

## 六、版本与兼容

- URL 版本（`/api/v1/...`）或项目既有版本策略，选一种，不混用。
- **加字段是兼容的，删字段/改类型/改必填是不兼容的**；不兼容变更走新版本或先双写过渡。走法判定：调用方能随发版同步升级（同仓 / 内部团队）→ 直接开 `/v2`，旧版随后下线；调用方分散无法同步升级（对外契约）→ 先双写过渡，旧版保留至调用方迁移完成再下线。
- 响应模型字段默认值变化也算契约变更，评审时要标出来。
- OpenAPI 文档进 CI 对照（如 `openapi.json` diff），契约漂移在评审可见。

## 七、FastAPI 注解即契约

- 每个端点 `summary` / `description` 写业务语义；参数/字段 `description` 写取值与 null 语义。
- `response_model` 必填；错误响应用 `responses={404: {"model": ErrorResponse}}` 声明。
- 内部/调试端点用 `include_in_schema=False` 或独立 router，不进对外契约。
- 认证方式用 `SecurityScheme` 声明（Bearer），不在每个接口手写 header 参数。
- 示例数据用 `model_config = ConfigDict(json_schema_extra={"example": {...}})`，但**示例不得含真实敏感数据**。

## 八、自查

- [ ] 请求/响应/查询各有模型，写请求 `extra="forbid"`。
- [ ] 响应模型字段白名单，敏感字段未出现。
- [ ] 字段 description 覆盖取值范围与 null 语义。
- [ ] 业务失败走统一错误结构 + 稳定错误码，service 不抛 HTTP 异常。
- [ ] 全局异常处理器已注册，500 不泄漏堆栈。
- [ ] 分页/排序/过滤有统一结构与上限。
- [ ] 不兼容变更已识别，版本策略明确。
- [ ] endpoint 有 `response_model` 与错误响应声明。
