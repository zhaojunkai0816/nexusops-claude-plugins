---
name: go-observability
description: "Go 服务可观测性纪律：结构化日志、指标、请求追踪与健康探活的落地约定。当用户要「Go 日志、slog、request id、Go 脱敏、Prometheus 指标、RED/USE、OpenTelemetry、health check」或提到 Go 服务可观测时使用。"
user-invocable: false
paths:
  - "**/logger/**"
  - "**/metrics/**"
  - "**/middleware/**"
---

# go-observability —— Go 可观测性

错误分层归 `go:go-error-handling`。

## 一、日志：log/slog

- 统一 `log/slog`，禁 `log.Printf` / `fmt.Println` 混用。
- logger 构造函数注入，默认实例只在 `main` 设置。
- 子 logger 用 `With("component", "issue")` 派生。
- 日志走 `InfoContext` / `ErrorContext` 带 ctx，handler 从 ctx 取 request id。
- 字段用键值对（`"issue_id", id`），不拼进 message 字符串。
- 级别按语义：debug 细节、info 业务事件、warn 可恢复、error 需人工，禁一律 error。
- 一个事件一条日志，禁循环里逐行刷 info。

## 二、日志内容

- 必带 component、request_id（请求路径）与关键业务 ID。
- 脱敏清单：密码、token、cookie、完整手机号/身份证/银行卡、请求体敏感字段，一律不落日志。
- 请求体、响应体、SQL 全量参数、文件内容不入日志，只记 ID 与摘要。
- 错误只记一次，用 `"err", err` 字段，禁 `err.Error()` 拼字符串。
- 高频 debug 按比例采样，error 不采样、同类告警聚合。

## 三、request id / trace

- 入口生成或透传 `X-Request-ID` / `traceparent`，放入 ctx 并写响应头。
- 中间件把带 request id 的 logger 塞进 ctx，跨 goroutine 传 ctx。
- 跨服务有 OpenTelemetry 用 trace id 关联，没有则透传 request id 到下游 header。
- 异步任务从消息或任务里恢复 trace id，不新开孤立 id。

## 四、指标：Prometheus

- 请求型服务选 RED（Rate、Errors、Duration），资源型选 USE（Utilization、Saturation、Errors）。
- 标签只用有界值：`method`、`route`（路由模板）、`status`。
- 禁用户 ID、原始 URL、错误消息当标签，基数爆炸。
- 直方图桶按业务定：HTTP 常用 5ms、10ms、25ms、50ms、100ms、250ms、500ms、1s、2.5s、5s。
- metric 在包级 `promauto` / `MustRegister` 注册一次，禁每请求新建。
- `/metrics` 只在内网或独立端口暴露，不挂公网业务路由。

## 五、health / readiness

- liveness 进程活着即 200，不查下游。
- readiness 关键依赖（DB、缓存、必要下游）可用才 200。
- `/healthz` 与 `/readyz` 分开路径，一个端点不兼两义。
- 探活超时 1–2s，失败快速返回，不阻塞启动。
- DB 连接池 `Ping` 失败时 readiness 非 200，liveness 仍 200。

## 六、OpenTelemetry（可选）

- 项目已有 OTel 就跟随：`otelhttp` / `otelgrpc` 中间件、span 命名、属性规范。
- 小服务不必引入，request id、结构化日志、Prometheus 已覆盖多数定位需求。
- 采样率按环境配：生产低采样，错误全采。
- span 属性只放 ID 与枚举，不放对象与敏感值。

> slog、Prometheus、health 模板见 [`references/templates.md`](references/templates.md)，搭日志与指标基础设施时读。
