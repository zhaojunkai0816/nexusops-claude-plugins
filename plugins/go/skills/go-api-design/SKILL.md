---
name: go-api-design
description: Go HTTP 接口契约设计：net/http（Go 1.22+ 方法路由）与 Chi 路由、请求/响应 DTO、统一错误结构与状态码、分页/游标、幂等键、版本与兼容、中间件（认证/恢复/请求 ID/超时/CORS/限流）、WebSocket 生命周期、优雅停机、OpenAPI。当用户要「设计 Go 接口、写 HTTP handler、Chi 路由怎么组织、Go 错误响应、Go 分页、Go 幂等、Go 中间件、Go WebSocket、Go 优雅停机、Go OpenAPI」或提到 Go REST 接口契约时使用。不要用于：gRPC/protobuf 契约（查 go:go-grpc）、数据访问与事务（查 go:go-data-access）、通用编码规范（查 go:go-coding-method）、前端接口调用。
user-invocable: false
paths:
  - "**/handler/**"
  - "**/api/**"
  - "**/router*.go"
---

# go-api-design —— Go HTTP 接口契约

接口契约是前后端/客户端唯一的耦合面：路由、请求、响应、错误、分页、幂等、版本，任一处漂移都会把成本转给调用方。本 skill 定契约形态与中间件纪律；业务逻辑归 `go:go-coding-method`，数据访问归 `go:go-data-access`。

## 一、路由与分层

- **标准库优先**：Go 1.22+ 的 `http.ServeMux` 已支持方法与路径参数（`mux.HandleFunc("GET /issues/{id}", h)`），简单服务不引框架。
- **Chi**：需要中间件链、路由组、子路由时用 `chi/v5`；`r.Route("/issues", func(r chi.Router) {...})` 按资源分组。
- **gin/echo**：项目已用则跟随，不在同一服务里混两套路由。
- **handler 只做传输层**：解析/校验请求 → 调 service → 写响应；不直接碰 SQL、不写业务分支。
- **路由表集中**：`router.go` 汇总，handler 方法挂在明确的依赖对象上（struct + 构造函数注入）。

## 二、请求与响应 DTO

- **边界类型独立**：请求/响应各用 struct，标签 `json:"..."`；**禁**把数据库生成类型（sqlc row / ORM model）直接当响应体。
- **请求校验在 handler**：必填、格式、长度、枚举先校验再进 service；错误返回字段级信息。
- **响应显式构造**：不 `json.Marshal(map[string]any)` 拼响应；DTO 字段类型稳定，可选字段用指针/`omitempty` 并写清语义。
- **时间与 ID**：时间统一 RFC3339 UTC 字符串；ID 用字符串传输，不把内部整数主键泄漏成契约。
- **null vs 缺省**：对外契约要区分「字段不存在」与「值为 null」时，用指针 + 明确文档；不要靠客户端猜。

## 三、错误结构

统一错误响应（示例）：

```json
{ "error": { "code": "issue_not_found", "message": "issue not found", "request_id": "..." } }
```

- **HTTP 状态码表达类别**：400 参数、401 未认证、403 无权限、404 不存在、409 冲突、422 语义错误、429 限流、500 内部错误。
- **业务错误码稳定**：`code` 是机器可读的稳定标识，`message` 可改；**禁**把 SQL/内部错误原文返回给客户端。
- **错误映射集中**：service 返回 typed error，handler 一处映射到状态码与 code；不在每个 handler 里手写 switch。
- **request_id 回传**：响应头与错误体都带，方便对日志。

## 四、分页与列表

- **优先游标**：`?cursor=<opaque>&limit=N`，游标对客户端不透明（编码排序键），避免深分页 offset 性能塌陷。
- **offset 分页**只在数据量小、需要跳页时用；响应带 `total` 只在能低成本计数时提供。
- **limit 有上限**：服务端 clamp（如默认 20、最大 100），不信任客户端。
- **列表响应带 `next_cursor`**：空值表示结束；不靠「返回条数 < limit」猜结束。
- **N+1 在契约层暴露**：列表项需要的关联数据要么批量预取，要么明确用子资源接口。

## 五、幂等与并发

- **写操作幂等键**：创建类接口支持 `Idempotency-Key` 头；服务端存 key → 结果，重复请求返回同一结果。
- **乐观锁**：更新带 `version` / `If-Match`；冲突返回 409，不静默覆盖。
- **重复提交防护**：前端禁用按钮只是体验，服务端必须有幂等/去重。
- **DELETE 幂等**：重复删除返回 204/404 的语义要在契约里定死，不能这次 500 下次 204。

## 六、版本与兼容

- **URL 版本**：`/api/v1/...` 或项目既有前缀；不轻易加 v2。
- **向后兼容**：加字段安全、删字段/改类型是破坏性变更；破坏性变更走新版本或弃用周期。
- **未知字段容忍**：服务端解码不因未知字段失败（或明确拒绝并文档化）；客户端对未知枚举有 fallback。
- **弃用**：`Deprecation` / `Sunset` 响应头 + 文档，不静默删。

## 七、中间件

常见顺序（外到内）：`RequestID → RealIP → Logger → Recoverer → Timeout → CORS → Auth → RateLimit → Handler`。

- **Recoverer**：panic 转 500 + 日志（含 stack），不让进程挂。
- **RequestID**：入口生成/透传，写日志与响应头。
- **Timeout**：`http.TimeoutHandler` 或 `context.WithTimeout`，避免慢请求占满连接。
- **Auth**：认证与授权分离；工作区/租户上下文从 token/头解析后注入 ctx，不信任请求体。
- **CORS**：显式白名单，不用 `*` 配凭据；自定义响应头要加到 `ExposedHeaders`。
- **限流**：按用户/IP/租户维度；返回 429 + `Retry-After`。

## 八、WebSocket / 长连接

- **握手复用认证中间件**：升级前完成鉴权，不把 token 放 query 明文。
- **读/写各一个 goroutine**：一个读循环、一个写循环；写用 channel 串行化，避免并发写连接。
- **心跳与超时**：`SetReadDeadline` + ping/pong；客户端断线要能感知并清理。
- **背压**：发送缓冲有界，满了断开慢客户端，不无限堆积。
- **关闭握手**：服务端主动关闭时发 close frame，等待对端回应；连接池/订阅在 `defer` 清理。

## 九、优雅停机

```go
srv := &http.Server{
    Addr:              addr,
    Handler:           router,
    ReadHeaderTimeout: 5 * time.Second,
    ReadTimeout:       30 * time.Second,
    WriteTimeout:      30 * time.Second,
    IdleTimeout:       120 * time.Second,
}
go func() { _ = srv.ListenAndServe() }()
<-ctx.Done()
shutdownCtx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
defer cancel()
_ = srv.Shutdown(shutdownCtx)
```

- 必须设四类超时，否则慢连接/慢 header 可耗尽服务。
- `Shutdown` 等待在途请求；超时后 `Close` 强制断开。
- 后台任务、数据库连接、消息消费者按同一 ctx 收口。

## 十、OpenAPI（可选）

- 项目已有 OpenAPI 生成（swag / ogen / 手写）时跟随；没有不必为小服务引入。
- 契约以代码 DTO 为准，文档是投影；改了 DTO 必须同步更新注解/文档。
- 生成物入库或 CI 校验，二者选一，不双轨。

> 详细契约检查表与模板见 [`references/http-contract.md`](references/http-contract.md) 与 [`references/templates.md`](references/templates.md)——设计新接口或评审契约时读。

## 十一、产出前自查

- [ ] 路由按资源分组，handler 不碰 SQL、不写业务分支。
- [ ] 请求/响应 DTO 独立于 DB 类型；时间/ID/可选字段语义明确。
- [ ] 错误结构统一，状态码与业务 code 稳定；内部错误不外泄。
- [ ] 列表有分页与 limit 上限；游标不透明。
- [ ] 写操作有幂等或乐观锁；重复删除语义明确。
- [ ] 中间件顺序合理，panic 有 recover，超时/CORS/认证/限流齐全。
- [ ] 长连接有读写分离、心跳、背压与清理。
- [ ] 服务有四类超时与优雅停机。
