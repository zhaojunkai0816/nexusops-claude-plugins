---
name: java-api-design
description: REST API 设计原则与契约产出物组织（Java 后端）——资源建模、方法语义与幂等、分页/错误响应/状态码/版本/序列化约定。当用户要「设计 REST 接口、定义 API 契约、契约文档怎么组织、URL 怎么定、用 GET 还是 POST、分页怎么传、错误码怎么设计、接口幂等、自定义请求头怎么命名、API 版本升级」，或出技术方案里的 API 契约、review 接口设计时使用。不要用于：Controller 代码写法与分层（查 java:ddd-code-style）、参数校验注解（查 java:java-validation）、错误响应两层机制实现（查 java:java-error-handling）、接口文档注解（查 java:java-api-doc）、GraphQL/内部 RPC 契约、前端 API 调用层（查 react:react-coding-method）。
user-invocable: false
paths:
  - "**/*.java"
---

# java-api-design —— REST API 设计原则

设计 REST 接口 / 出 API 契约时逐节对照。**API 是对外的契约**——前端、第三方、联调与文档都依赖它，改错成本比内部代码高一个量级。

> 项目特化（统一响应包装类、错误码枚举、已有分页对象）由 agent 运行时 Grep 项目现状按既有模式写——本 skill 给通用原则，不假设项目用某套包装。

## 一、资源建模

- **URL 是名词，动作用 HTTP 方法**：`/api/orders/{id}` 不是 `/api/getOrder`。
- **集合用复数**：`/users`、`/orders`，全 API 一致。
- **层级表达从属**：`GET /users/{id}/orders`（查某用户的订单）——嵌套**最多两层**，更深的关系用查询参数（`GET /orders?userId=x`）。
- **真正的「动作」语义**：状态机迁移等无法映射到 CRUD 的操作，用「子资源 + 动词」收敛到一处：`POST /orders/{id}/cancellation`（发起取消）、`POST /orders/{id}/payment`——比满地 `/cancelOrder` `/payOrder` 可枚举。

<Good>
```
GET    /api/v1/users              分页列表
POST   /api/v1/users              创建
GET    /api/v1/users/{id}         详情
PATCH  /api/v1/users/{id}         部分更新
DELETE /api/v1/users/{id}         删除
GET    /api/v1/users/{id}/orders  从属资源
POST   /api/v1/orders/{id}/cancellation   状态动作收敛
```
</Good>

<Bad>
```
POST /api/createUser     POST /api/getUserById
POST /api/deleteUser     POST /api/updateUserInfo
POST /api/cancelOrder    POST /api/orderPay    ← 全 POST 动词式 RPC，无幂等语义、无缓存语义
```
</Bad>

## 二、方法语义与幂等

GET 无副作用、PUT/DELETE 幂等、POST 不幂等是 HTTP 基线常识，照此选方法即可。两个易错点：

- **POST 默认不重试**——写操作要幂等加幂等键（见六）。
- **PATCH 是唯一顺序敏感的方法**：部分更新语义必须固定（JSON Merge Patch 类），不随实现漂移。

## 三、分页 / 过滤 / 排序

- **列表接口必须分页**：默认 `page=1&page_size=20`，`page_size` 服务端设上限（≤100）。
- 响应结构：`items` + `total` + `page` + `page_size`（+ `pages`/`has_next`）——**字段名全 API 统一**（Grep 项目既有分页对象照办）。
- 过滤用查询参数（`?status=PAID&type=X`）；跨层级深层过滤也走查询参数不加深嵌套。
- 排序 `?sort=created_at:desc`，**排序字段白名单**（防任意列名进 SQL，见 security:secure-coding-method 注入节）。
- 深翻页/数据变动频繁场景考虑游标（`?cursor=xxx`）——offset 深翻页性能差且会漏/重。

## 四、错误响应与状态码

- **结构统一**：`code`（业务错误码/枚举）+ `message`（用户可读）+ `details`（字段级校验错误等，可选）。**前端靠 code 分支，不 parse message**。
- 常规 4xx/5xx 状态码按语义对齐选即可；两条团队增量：**别用 500 表达业务错**；业务级失败走 HTTP 200+业务码还是 4xx，按团队两层机制约定——统一见 `java:java-error-handling` 一。
- 校验错误给**字段级明细**（哪个字段、为什么、收到什么值），不是一句「invalid」。
- 错误信息不泄漏内部细节（栈/SQL/类名），见 security 攻击面清单七。

## 五、序列化约定（跨端契约，最容易踩）

- **Long 雪花 ID 一律 String 序列化**——超 JS `Number.MAX_SAFE_INTEGER`（2^53），前端 `Number()` 即截断（呼应 react 陷阱清单）。
- 时间：ISO-8601 UTC（`2026-08-23T08:00:00Z`）或毫秒时间戳，**全 API 统一一种**。
- 金额：**分（整数）存储与传输**，字段名带单位语义（`amountInCents`/`totalFee`），避免浮点精度问题。
- 枚举用字符串名（`"PAID"`）不用序号——加枚举值不炸老客户端。
- 字段命名 camelCase 统一；DTO 字段可空性明确（ nullable 给默认值或文档标注）。

## 六、写操作幂等与并发

- **POST 天然不幂等**——支付/下单等重试敏感接口加幂等键：客户端生成 `Idempotency-Key` 头（或业务单号），服务端查重返回原结果。
- **自定义请求头不加 `X-` 前缀**（RFC 6648）：新自定义头直接用描述性名——`Idempotency-Key`、`Request-Id`、`Trace-Id`，不造 `X-Idempotency-Key`；对接既有事实标准头（网关 `X-Forwarded-For` 等）照旧跟对方走，不改名。
- **乐观锁并发控制**：更新带版本号（`If-Match: v3` 或 body 里的 `version` 字段），冲突返 409——防 ABA 覆盖。
- 重复创建判重：唯一约束 + 冲突返 409 带已有资源 id，不是报 500。

## 七、版本与兼容

- URL 版本（`/api/v1/`）最直白，团队起步首选；Header 版本留给纯 API 平台场景。
- **不兼容变更才升大版本**：删字段/改语义/改必填。加字段（可选、有默认）是兼容变更，不升版本。
- 废弃走两步：标 `Deprecated` 头 + 文档公告 → 观察调用量归零 → 下个大版本删。
- DTO 与内部领域模型**分开**——API 结构不镜像数据库表（内部重构不应破坏契约）。

## 八、批量与异步

- 批量接口：`POST /orders/batch-retrieval`（批量查）/ `POST /orders/batch-cancellation`——**批量上限 + 部分失败结构**（每项独立 success/error），不是全成全败。
- 耗时操作（导出/报表）：**202 + 任务资源**（`POST /exports` → 202 带 `/exports/{id}`）→ 前端轮询任务状态——不要同步阻塞大事务。

## 九、契约产出物组织

> **何时读 [contract-deliverables.md](references/contract-deliverables.md)**：本 skill 被加载且正在产出/重组契约文档（设计期契约、技术方案里的 API 契约、契约知识库落位）时**必读**；仅做接口设计评审、不出契约产物时不加载。

按该文件对照：

- **真相源随阶段切换**：设计期契约文档是唯一真相（完整字段表落知识库，含 story/AC 溯源）；实现后代码/OpenAPI 是可执行真相，文档瘦身为契约知识（清单/全局约定/决策/变更记录），**不再逐字段镜像维护**。
- **拆分档位信号触发，默认最粗够用档**：跨域或端点 >12 → 总览 + 域文件；域文件 >500 行按资源拆（不按端点拆，共享 DTO 会碎）；单端点契约 >150 行独立成文件；升档零成本（阅读入口恒为总览）。
- **全局约定单一真相源**：分页/错误结构/幂等/序列化约定只在 README 定义一次，域文件引用不复述。

## 反模式（NEVER）

- **NEVER** 全 POST 动词式 RPC（`/getUser`、`/cancelOrder`）——丢掉幂等与缓存语义，调用方无法判断重试是否安全。
- **NEVER** 前端 parse `message` 判断错误——message 是给人读的文案随时会改，分支只认 `code`。
- **NEVER** GET 夹带副作用（查询并修改）——代理/重试会重复触发，缓存层不可见。
- **NEVER** 用 500 表达业务错——5xx 触发的是基础设施告警与网关重试，业务失败走业务 code。
- **NEVER** 响应结构镜像数据库表——内部重构即破坏对外契约，DTO 与领域模型分离（见七）。

## 验证清单

出 API 契约前逐条勾：

- [ ] URL 全名词复数、层级 ≤2 层、动作收敛到子资源
- [ ] 每个接口的方法幂等性与业务语义匹配（GET 无副作用）
- [ ] 列表全分页，page_size 有上限，排序字段白名单
- [ ] 错误结构统一，字段级校验明细，状态码语义对
- [ ] Long→String / 时间 / 金额分 / 枚举字符串 的序列化约定全过
- [ ] 重试敏感的 POST 有幂等键，并发更新有乐观锁
- [ ] 新自定义请求头直接描述性命名，无 `X-` 前缀（对接既有 X- 事实标准头除外）
- [ ] 不兼容变更才升版本；本次变更是兼容还是不兼容已判定
- [ ] DTO 与领域模型分离，响应结构未泄漏内部表结构
- [ ] 契约文档按业务域拆分（跨域或端点 >12 → README 总览 + 每域一文件），字段表带来源溯源
- [ ] 实现后的契约文档已瘦身为契约知识（字段级指向代码/OpenAPI，无逐字段镜像），全局约定只在总览一处
