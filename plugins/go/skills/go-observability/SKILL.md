---
name: go-observability
description: Go 可观测性：log/slog 结构化日志、级别与上下文、request id、PII 脱敏、Prometheus RED/USE 指标、OpenTelemetry 可选、health/readiness 端点。当用户要「Go 日志、slog 怎么用、Go request id、Go 脱敏、Prometheus 指标、RED 指标、Go OpenTelemetry、Go health check、Go readiness」或提到 Go 服务可观测时使用。不要用于：错误处理与日志去重（查 go:go-error-handling）、HTTP 中间件结构（查 go:go-api-design）、性能 profiling（查 go:go-performance-testing）、通用编码规范（查 go:go-coding-method）。
user-invocable: false
paths:
  - "**/logger/**"
  - "**/metrics/**"
  - "**/middleware/**"
---

# go-observability —— Go 可观测性

可观测解决三个问题：**出了事能不能定位（日志）**、**趋势变了能不能看见（指标）**、**一条请求跨服务能不能串起来（trace/id）**。本 skill 定日志与指标纪律；错误分层归 `go:go-error-handling`。

## 一、日志：log/slog

- **统一用 `log/slog`**：结构化、分级、可替换 handler；**禁** `log.Printf` / `fmt.Println` 混用。
- **注入而非全局**：构造函数传入 `*slog.Logger`，用 `log.With("component", "issue")` 派生子 logger；只在 `main` 设置默认。
- **带 context**：`slog.ErrorContext(ctx, "msg", ...)`，handler 可从 ctx 取 request id。
- **结构化字段**：`"issue_id", id`，不拼字符串；日志可被采集器按字段检索。
- **级别**：debug 诊断细节、info 正常业务事件、warn 可恢复异常、error 需人工关注；不要一切都 error。
- **一次一条**：一个事件一条日志；不在循环里每行刷一条 info。

## 二、日志内容

- **必带**：时间、级别、message、component、request_id（请求路径）、关键业务 ID。
- **脱敏**：密码、token、cookie、完整手机号/身份证/银行卡、请求体中的敏感字段不落日志。
- **不记录大对象**：完整请求/响应体、SQL 参数全量、文件内容；只记 ID 与摘要。
- **错误字段**：`"err", err`，slog 会调用 `Error()`；不要 `err.Error()` 再拼字符串。
- **采样**：高频 debug 日志按比例采样；error 不采样但同类告警要聚合。

## 三、request id / trace

- **入口生成或透传**：`X-Request-ID` / `traceparent`；生成后放 ctx、写响应头。
- **日志带 id**：中间件把 logger 塞进 ctx 或由 handler 取出；跨 goroutine 传递 ctx。
- **跨服务**：有 OpenTelemetry 时用 trace id 关联；没有时至少透传 request id 到下游 header。
- **异步任务**：从消息/任务里恢复 trace id，不新开一个孤立 id。

## 四、指标：Prometheus

- **RED**（请求型）：Rate（QPS）、Errors（错误数/比例）、Duration（延迟直方图）。
- **USE**（资源型）：Utilization、Saturation、Errors（连接池、队列、goroutine）。
- **标签有界**：`method`、`route`（模板化路径，不用原始 URL）、`status`；**禁**把用户 ID、原始路径、错误消息当标签——基数爆炸。
- **直方图桶**按业务定：HTTP 常用 5ms/10ms/25ms/50ms/100ms/250ms/500ms/1s/2.5s/5s。
- **注册一次**：`promauto` 或 `MustRegister` 在包级初始化；不每次请求新建 metric。
- **端点隔离**：`/metrics` 只在内网/独立端口暴露，不挂公网业务路由。

## 五、health / readiness

- **liveness**：进程活着即 200，不查下游；用于重启判定。
- **readiness**：关键依赖（DB、缓存、必要下游）可用才 200；用于摘流量。
- **分开路径**：`/healthz` 与 `/readyz`；不要一个端点兼两义。
- **超时短**：探活 1–2s，失败快速返回；不阻塞启动。
- **启动探活**：DB 连接池 `Ping` 失败时不 ready，但 liveness 仍 200。

## 六、OpenTelemetry（可选）

- 项目已有 OTel 时跟随：`otelhttp` / `otelgrpc` 中间件、span 命名、属性规范。
- 没有时不必为小服务引入；request id + 结构化日志 + Prometheus 已能覆盖多数定位需求。
- trace 采样率按环境配：生产低采样、错误全采。
- span 属性不放大对象/敏感值；用 ID 与枚举。

> slog / Prometheus / health 模板见 [`references/templates.md`](references/templates.md)——搭日志与指标基础设施时读。

## 七、产出前自查

- [ ] 统一 `slog`，logger 注入，带 context。
- [ ] 请求路径带 request_id，响应头回传。
- [ ] 敏感字段脱敏，不记录大对象。
- [ ] 错误只记一次，带 `"err", err`。
- [ ] RED/USE 指标齐全，标签基数有界。
- [ ] liveness 与 readiness 分离，readiness 查关键依赖。
- [ ] `/metrics` 不暴露公网。
