---
name: go-error-handling
description: "Go 错误处理规范：从 %w 包装到边界映射的全链纪律（sentinel 与 typed error、日志去重、panic/recover）。当用户要「Go 错误处理、error 怎么包装、%w、errors.Is、errors.As、自定义错误、panic recover、Go 错误响应映射」或提到 Go 错误设计时使用。"
user-invocable: false
paths:
  - "**/*.go"
---

# go-error-handling —— Go 错误处理

## 一、三层分工

| 层 | 职责 | 不做什么 |
| --- | --- | --- |
| 基础设施（store/client） | 返回原始错误，带 SQLSTATE/HTTP 状态等细节 | 不决定 HTTP 状态码、不写用户文案 |
| 业务（service） | 判定业务语义，返回 sentinel/typed error，包装上下文 | 不 log（除真正的异常兜底）、不碰 `http.ResponseWriter` |
| 边界（handler/server） | 映射状态码/code、记录一次日志、返回安全文案 | 不暴露内部错误原文、不重复记同一错误 |

## 二、包装

- 包装用 `%w` 保留错误链：`fmt.Errorf("load issue %s: %w", id, err)`。
- 包装加上下文不加废话：`"load issue"` 有用，`"error occurred"` 无用。
- 同一层不包装两次，每层加一次上下文足够。
- `%v` 只用于不再判定的场景，且明确接受断链。
- 错误消息小写、无标点：`fmt.Errorf("open config: %w", err)`。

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

- 只需判定类别用 sentinel，要携带字段详情用 typed error。
- 业务错误定义在 service 包，handler 用 `errors.Is/As` 映射。
- 禁字符串比较：`err.Error() == "not found"` 文案一改就失效。
- 对外稳定机器码与内部 sentinel 分离，内部改名不影响契约。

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

- `errors.Is` 判 sentinel 与包装链，`errors.As` 取具体类型。
- `context.Canceled` 不当 500，客户端断开是正常路径。
- 第三方错误（pgx、HTTP client）在边界映射，库类型不泄漏到上层。

## 五、日志

- 只在边界记录一次：handler/server 记 5xx 与需关注的 4xx，service 不重复记。
- 日志带 `request_id`、操作、关键标识。
- 不打印密码、token、完整敏感字段。
- 禁 log-and-return：中间层 log 又 return，边界再 log，同一错误两遍。
- 预期内业务错误（404、422）用 info/warn 带 code，不到 error 级。
- 用结构化 `slog.ErrorContext(ctx, "msg", "err", err, ...)`，不拼字符串。

## 六、panic / recover

- panic 只用于程序错误（nil 解引用、不可能状态），不用于业务失败。
- 边界必须有 recover：HTTP 中间件、gRPC 拦截器、worker 单任务包装。
- recover 后记录 stack，返回 500 或 `codes.Internal`。
- 库代码不 recover，panic 交给调用方决定，库自身 panic 是 bug。
- goroutine 内 panic 会杀进程：worker pool、后台任务等入口 goroutine 自带 recover。
- recover 后不假装成功，该失败就失败，该重试就重试。

## 七、映射

HTTP 映射：

| service 错误 | HTTP 状态码 |
| --- | --- |
| `ErrNotFound` | 404 |
| `ErrConflict` / `ErrVersionConflict` | 409 |
| `ValidationError` | 422 |
| `ErrUnauthorized` | 401 |
| `ErrForbidden` | 403 |
| `ErrRateLimited` | 429 |
| 其他 | 500 |

gRPC 映射：

| service 错误 | gRPC code |
| --- | --- |
| `ErrNotFound` | `codes.NotFound` |
| `ErrConflict` | `codes.Aborted` |
| `ValidationError` | `codes.InvalidArgument` |
| `context.DeadlineExceeded` | `codes.DeadlineExceeded` |
| 其他 | `codes.Internal` |

- 映射集中在一处（`writeServiceError`、`toStatus`），不逐 handler 重复 switch。
- 内部错误对外统一 `internal error` 加 request_id，细节进日志。

> sentinel、typed error、映射函数、recover 模板见 [`references/templates.md`](references/templates.md)，写错误体系时读。

## 八、产出前自查

- [ ] 每条错误要么返回要么处理，无 `_` 吞错。
- [ ] service 不写用户文案、不重复 log。
- [ ] 边界只记录一次，5xx 带 request_id，敏感字段已脱敏。
- [ ] `context.Canceled` 不当 500。
- [ ] 入口 goroutine、HTTP、gRPC 都有 recover。
- [ ] HTTP 与 gRPC 映射集中且覆盖主要类别。
