---
name: go-error-handling
description: Go 错误处理规范：%w 包装、sentinel 与自定义错误类型、errors.Is/As、边界错误分层、禁重复日志、panic/recover 边界、HTTP 与 gRPC 错误映射。当用户要「Go 错误处理、error 怎么包装、%w、errors.Is、errors.As、自定义错误、panic recover、Go 错误码、Go 错误响应映射、Go 不重复打日志」或提到 Go 错误设计时使用。不要用于：HTTP 错误响应结构（查 go:go-api-design）、gRPC status 映射（查 go:go-grpc）、数据层 SQLSTATE 判定（查 go:go-data-access）、通用编码规范（查 go:go-coding-method）。
user-invocable: false
paths:
  - "**/*.go"
---

# go-error-handling —— Go 错误处理

Go 的错误是值，不是异常：**在哪一层处理、在哪一层包装、在哪一层记录**必须有明确分工，否则同一故障会在日志里出现多次、在 API 上变成 500、在调用链上丢失原因。

## 一、三层分工

| 层 | 职责 | 不做什么 |
| --- | --- | --- |
| 基础设施（store/client） | 返回原始错误，带 SQLSTATE/HTTP 状态等细节 | 不决定 HTTP 状态码、不写用户文案 |
| 业务（service） | 判定业务语义，返回 sentinel/typed error，包装上下文 | 不 log（除真正的异常兜底）、不碰 `http.ResponseWriter` |
| 边界（handler/server） | 映射状态码/code、记录一次日志、返回安全文案 | 不暴露内部错误原文、不重复记同一错误 |

## 二、包装

- **用 `%w` 保留错误链**：`fmt.Errorf("load issue %s: %w", id, err)`；`errors.Is/As` 才能穿透。
- **加的是上下文，不是废话**：`"load issue"` 有用，`"error occurred"` 无用。
- **不要包装两次同一层**：每层加一次足够；重复包装让日志冗长。
- **`%v` 只用于不打算再判定的场景**，且明确知道会断链。
- **错误消息小写、无标点**（Go 惯例）：`fmt.Errorf("open config: %w", err)`。

## 三、sentinel 与 typed error

```go
var (
    ErrNotFound       = errors.New("not found")
    ErrConflict       = errors.New("conflict")
    ErrInvalidInput   = errors.New("invalid input")
    ErrVersionConflict = errors.New("version conflict")
)

type ValidationError struct {
    Field   string
    Message string
}

func (e *ValidationError) Error() string {
    return e.Field + ": " + e.Message
}
```

- **sentinel** 用于调用方只需判定类别；**typed error** 用于需要携带字段/详情。
- 业务错误定义在 service 包，handler 用 `errors.Is/As` 映射。
- **不要用字符串比较**：`err.Error() == "not found"` 一改文案就失效。
- 对外 API 的稳定机器码与内部 sentinel 分离：内部改名不影响契约。

## 四、判定

```go
switch {
case errors.Is(err, ErrNotFound):
    // 404
case errors.As(err, &validationErr):
    // 422 + 字段信息
case errors.Is(err, context.Canceled), errors.Is(err, context.DeadlineExceeded):
    // 499 / 504 或直接返回
default:
    // 500，记录原始错误
}
```

- `errors.Is` 用于 sentinel/包装链；`errors.As` 用于取具体类型。
- **不要把 `context.Canceled` 当 500**：客户端断开是正常路径。
- 第三方错误（pgx、HTTP client）在边界映射，不把库类型泄漏到上层。

## 五、日志

- **只在边界记录一次**：handler/server 记录 5xx 与需要关注的 4xx；service 不重复记。
- 记录时带 `request_id`、操作、关键标识；不打印密码/token/完整敏感字段。
- **不要 log-and-return**：中间层 log 后又 return，边界再 log，同一错误两遍。
- 预期内的业务错误（404、422）不必 error 级别；用 info/warn 并带 code。
- 用结构化的 `slog.ErrorContext(ctx, "msg", "err", err, ...)`，不拼字符串。

## 六、panic / recover

- **panic 只用于程序错误**（nil 解引用、不可能状态），不用于业务失败。
- **边界必须有 recover**：HTTP 中间件、gRPC 拦截器、worker 单任务包装；recover 后记录 stack 并返回 500/`codes.Internal`。
- **库代码不 recover**：让调用方决定；库自身 panic 是 bug。
- **goroutine 内 panic 会杀进程**：每个入口 goroutine 自带 recover（worker pool、后台任务）。
- recover 后不要假装成功；该失败就失败，该重试就重试。

## 七、映射

- HTTP：`ErrNotFound → 404`、`ErrConflict/ErrVersionConflict → 409`、`ValidationError → 422`、`ErrUnauthorized → 401`、`ErrForbidden → 403`、`ErrRateLimited → 429`、其他 → 500。
- gRPC：`ErrNotFound → codes.NotFound`、`ErrConflict → codes.Aborted`、`ValidationError → codes.InvalidArgument`、`context.DeadlineExceeded → codes.DeadlineExceeded`、其他 → `codes.Internal`。
- 映射集中在一处（`writeServiceError` / `toStatus`），不在每个 handler 里重复 switch。
- 内部错误对外统一 `internal error` + request_id；细节进日志。

> 模板（sentinel、typed error、映射函数、recover）见 [`references/templates.md`](references/templates.md)——写错误体系时读。

## 八、产出前自查

- [ ] 每条错误要么返回、要么处理；无 `_` 吞错。
- [ ] 包装用 `%w`，消息带上下文且小写。
- [ ] 业务错误用 sentinel/typed error，不用字符串比较。
- [ ] service 不写用户文案、不重复 log。
- [ ] 边界只记录一次，5xx 带 request_id，敏感字段已脱敏。
- [ ] `context.Canceled` 不当 500。
- [ ] 入口 goroutine / HTTP / gRPC 有 recover。
- [ ] HTTP/gRPC 映射集中且覆盖主要类别。
