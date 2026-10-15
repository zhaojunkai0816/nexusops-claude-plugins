---
name: pytest-model
description: Model 层建模规范——不照搬后端实体表、Request/Response 分离、to_payload 序列化、Field 必填/可选约定、jakarta validation 分组校验。
---

# Model 层建模规范

> Model 继承 `JavaBaseModel`（`models/common.py`）。本规则是「必须 / 禁止」。
> 四层边界见 `pytest-ao-layer.md`；模板见 `pytest:pytest-api-dev` skill「一、搭四层基建」。

## 核心原则：不顺着后端烂设计

- Model 是**接口契约**，不是后端实体表的镜像。只建模「后端校验链路真正会读取的字段」。
- 判断字段是否要建：grep 后端 Controller → Service → 校验链里的 `getXxx()` 读操作；`setXxx(null)` / 自动填充的字段**不建**。
- 宁可少建（靠 `extra="ignore"` 兜底多余响应字段），不要把整个实体搬进来。

## 文件组织约定

- `models/<name>.py`（业务模型）+ `models/common.py`（基类 `JavaBaseModel` / `ApiResult[T]`）。
- 同一实体的 Request + Response 放**同一文件**，便于对照。
- 命名后缀：`XxxRequest` / `XxxResponse`；**禁止**用一个类既当请求又当响应。

## 规则一：干净的请求模型

- 只含后端**真正校验 / 读取**的入参字段。
- 必填 `Field(..., description=...)`，可选 `Field(None, ...)`。
- 字段名 `snake_case`，靠 `alias_generator=to_camel` 自动转 camelCase——**禁止**手写 camelCase 字段名。

## 规则二：响应模型 extra=ignore 兜底

- 响应模型**依赖** `JavaBaseModel` 的 `extra="ignore"` 兜底后端新增字段，不要过度裁剪。
- 唯一硬约束：**禁止**把 request 的入参字段混进 response 模型。

## 规则三：Request / Response 分离命名

- 即便后端 Java 用一个类复用（如某个 `QO` / `VO`），测试侧也要拆成 `XxxRequest` / `XxxResponse`。
- 标量 `data`（bool / int / str）→ 直接用 `ApiResult[T]`，**禁止**为它造空 `XxxResponse`。

## 规则四：序列化只发干净字段

- AO 发请求一律 `request.to_payload()`（= `model_dump(by_alias=True, exclude_none=True)` + 枚举转值）。
- **禁止** AO 里用 `model_dump()`（不带 alias、不排除 None，后端收到脏字段）。
- **禁止**故意塞 `None` 字段再靠 `exclude_none` 过滤——不传就别建。

## 规则五：必填 / 可选 Field

- 必填：`Field(..., description="xxx")`（缺失即校验失败）。
- 可选：`Field(None, description="xxx")`。
- **禁止**裸 `x: str`（无默认值 = 必填但无 description，IDE / 报告不友好）。

## 规则六：校验分组（后端 jakarta.validation groups）

后端用 `@Valid` + groups 时，测试侧按组拆：

- 私有基类 `_XxxRequestBase`：所有字段设为可选（`Field(None)`），不在 `__all__`。
- 每个要测的分组建子类 `XxxRequestFor<Group>`：把该组必填字段重声明为 `Field(...)`。
- 只为**会测到的组**建子类，不要全建。

## 规则七：命名与注释

- 类 docstring 必须写明：「参照后端 `XxxController.yyy` 链路」，以及**有意省略了哪些字段、为什么**。
- 枚举字段用 `code + label` 双字段约定（见根目录 CLAUDE.md「枚举 code+label 约定」），DB/JSON 用 code。

## Checklist

- [ ] 继承 `JavaBaseModel`，非裸 `pydantic.BaseModel`。
- [ ] 只建模后端链路真正读取的字段，不照搬实体表。
- [ ] Request / Response 分离（后缀），标量用 `ApiResult[T]`。
- [ ] AO 序列化用 `to_payload()`，无 `model_dump()`。
- [ ] 必填 `Field(...)` / 可选 `Field(None)`，字段名 snake_case（alias 自动转 camel）。
- [ ] jakarta groups → 私有基类 + 分组子类。
- [ ] 类 docstring 注明参照的后端链路 + 省略字段原因。
