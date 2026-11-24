---
name: go-concurrency
description: Go 并发与生命周期纪律：goroutine 归属与退出条件、context 取消、errgroup、channel/sync、worker pool 与背压、timer/ticker 泄漏、race detector、优雅停机与信号处理。当用户要「写 Go 并发、goroutine 泄漏、context 取消、errgroup、channel 怎么用、worker pool、Go 竞态、go test -race、Go 优雅停机、Go 信号处理」或提到 Go 并发正确性时使用。不要用于：数据访问事务（查 go:go-data-access）、HTTP 中间件与路由（查 go:go-api-design）、通用编码规范（查 go:go-coding-method）、性能压测（查 go:go-performance-testing）。
user-invocable: false
paths:
  - "**/*.go"
---

# go-concurrency —— Go 并发与生命周期

Go 并发的主线是**所有权**：谁创建 goroutine，谁负责让它退出并等它结束。本 skill 定并发结构与收口纪律；业务写法归 `go:go-coding-method`。

## 一、三条铁律

1. **每个 goroutine 有退出条件**：`ctx.Done()`、channel 关闭、任务队列耗尽，三者至少其一。
2. **每个 goroutine 有等待方式**：`errgroup.Wait()`、`sync.WaitGroup.Wait()`、`<-done`；起了不等就是泄漏。
3. **并发写共享状态必须有同步**：mutex、channel、atomic 三选一；map 并发写直接 fatal。

## 二、context

- 入口创建：`signal.NotifyContext` 或请求 `r.Context()`；一路传到 IO 边界。
- **不存 struct**：`ctx` 是第一个参数，不放进依赖对象。
- `WithTimeout` / `WithCancel` 的 cancel 必须 `defer cancel()`，即使提前返回。
- 下游调用前检查 `ctx.Err()`，不要对着已取消的 ctx 继续做重活。
- **禁**用 `context.Background()` 替换调用方 ctx；只有最外层 `main` 或明确的独立后台任务可以新建。

## 三、errgroup

并行子任务 + 首个错误取消全部：

```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(8) // 有界并发，防打爆下游

for _, id := range ids {
    id := id
    g.Go(func() error {
        return process(ctx, id)
    })
}
if err := g.Wait(); err != nil {
    return fmt.Errorf("process batch: %w", err)
}
```

- `SetLimit` 是背压的第一道闸；无界 `g.Go` 在大量任务时会创建海量 goroutine。
- 子任务必须响应 ctx 取消；不可取消的阻塞调用是设计缺陷。
- 需要收集全部结果而非首错时，用 channel + WaitGroup，并在每个结果里带错误。

## 四、channel

- **方向**：生产者关闭 channel，消费者不关；`chan<-` / `<-chan` 表达方向。
- **缓冲**：有界缓冲用于削峰；无界缓冲等于把内存当队列，迟早 OOM。
- **select**：永远带 `ctx.Done()` 分支，避免永久阻塞。
- **不要用 channel 传大对象**：传指针/ID，数据走共享存储。
- **不要用 channel 做锁**：互斥用 `sync.Mutex`，channel 用于传递所有权或事件。

## 五、worker pool 与背压

```go
func runPool(ctx context.Context, jobs <-chan Job, workers int) error {
    var wg sync.WaitGroup
    errCh := make(chan error, workers)
    for i := 0; i < workers; i++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            for {
                select {
                case <-ctx.Done():
                    return
                case job, ok := <-jobs:
                    if !ok {
                        return
                    }
                    if err := handle(ctx, job); err != nil {
                        select {
                        case errCh <- err:
                        case <-ctx.Done():
                            return
                        }
                    }
                }
            }
        }()
    }
    wg.Wait()
    close(errCh)
    for err := range errCh {
        return err
    }
    return nil
}
```

- 生产端在队列满时要阻塞或降级，不能无限入队。
- worker 数由配置给，按下游容量定；不是越多越快。
- 关闭顺序：停止生产 → 关闭 jobs → worker 退出 → 等 WaitGroup。

## 六、定时器与泄漏

- `time.Tick` 不可停止 → 用 `time.NewTicker` + `defer ticker.Stop()`。
- `context.WithTimeout` 不 cancel 会泄漏 timer → `defer cancel()`。
- 每个长生命周期 goroutine 在退出时释放其持有的 ticker、timer、订阅、连接。
- `httptest.Server` / `grpc.Server` / `sql.DB` / `pgxpool.Pool` 在测试与进程退出时关闭。

## 七、竞态检测

```bash
go test -race ./...
go build -race ./...
```

- 涉及并发的包 Gate 必须带 `-race`；CI 至少一次全量 `-race`。
- `-race` 只在 CGO 可用时生效；交叉编译/`CGO_ENABLED=0` 环境另设 job。
- 竞态报告是真 bug，不要用 sleep / 重试掩盖。

## 八、优雅停机

```go
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()

g, ctx := errgroup.WithContext(ctx)
g.Go(func() error { return runHTTP(ctx, srv) })
g.Go(func() error { return runWorker(ctx, w) })

if err := g.Wait(); err != nil && !errors.Is(err, context.Canceled) {
    return err
}
```

- 收到信号后：停止接收新请求 → 等在途请求 → 停 worker → 关连接池 → 退出。
- `http.Server.Shutdown` 给超时；超时后 `Close`。
- 后台任务把 `ctx.Done()` 作为唯一退出信号，不用全局 flag 轮询。

> 更多模式（单飞、限流、并发安全的缓存、原子计数）见 [`references/patterns.md`](references/patterns.md)——设计并发结构时读。

## 九、产出前自查

- [ ] 每个 goroutine 有明确退出条件与等待方式。
- [ ] `ctx` 贯穿到所有阻塞调用，cancel 已 defer。
- [ ] 并发写共享状态有锁/channel/atomic。
- [ ] channel 有界、有方向、由生产者关闭。
- [ ] select 带 `ctx.Done()`。
- [ ] ticker/timer/订阅/连接在退出时释放。
- [ ] 涉及并发的包跑过 `-race`。
- [ ] 停机顺序正确，在途请求与后台任务都收口。
