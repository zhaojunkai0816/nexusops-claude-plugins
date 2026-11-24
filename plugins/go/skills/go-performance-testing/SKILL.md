---
name: go-performance-testing
description: Go 性能量化取证：pprof（CPU/heap/block/mutex/goroutine）、go tool pprof、benchmark 与 benchstat、runtime/trace、逃逸分析、内存分配取证。当用户要「Go 性能分析、pprof 怎么用、Go CPU 火焰图、Go 内存泄漏、Go benchmark、benchstat、go trace、Go 逃逸分析、Go alloc、Go 性能取证」或提到 Go profiling 时使用。不要用于：接口负载压测与基线（查 performance:performance-testing）、SQL 执行计划（查 db:db-performance-testing）、并发正确性（查 go:go-concurrency）、通用编码规范（查 go:go-coding-method）。
user-invocable: false
paths:
  - "**/*.go"
  - "**/profiling/**"
---

# go-performance-testing —— Go 性能取证

性能问题先用**证据**定位，再改代码：pprof 看 CPU/内存热点，benchstat 看改动前后差异，trace 看调度与阻塞。本 skill 只管 Go 运行时取证；接口负载压测归 `performance:performance-testing`。

## 一、先问目标

- **延迟**：P50/P95/P99 哪个超标？目标值多少？
- **吞吐**：QPS/并发下是否饱和？瓶颈在 CPU、IO、锁还是下游？
- **内存**：常驻涨、峰值高、还是 GC 频繁？
- **启动**：冷启动/初始化慢在哪一段？

没有目标不开 profile；否则只会看到一堆无关热点。

## 二、pprof 入口

服务端暴露（仅内网/独立端口）：

```go
import _ "net/http/pprof"

go func() {
    _ = http.ListenAndServe("127.0.0.1:6060", nil) // 不挂公网
}()
```

命令行取：

```bash
go tool pprof http://127.0.0.1:6060/debug/pprof/profile?seconds=30   # CPU
go tool pprof http://127.0.0.1:6060/debug/pprof/heap                # 堆
go tool pprof http://127.0.0.1:6060/debug/pprof/goroutine?debug=1   # goroutine
go tool pprof http://127.0.0.1:6060/debug/pprof/block               # 阻塞
go tool pprof http://127.0.0.1:6060/debug/pprof/mutex               # 锁竞争
```

- CPU profile 默认 30s；太短噪声大，太长影响线上。
- heap 默认是**采样**的，看 `inuse_space` / `alloc_space` 两种视角。
- block/mutex 需要先开采样率（`runtime.SetBlockProfileRate` / `SetMutexProfileFraction`），按需临时开。

## 三、pprof 判读

```bash
go tool pprof -top -cum profile.pb.gz       # 累计耗时
go tool pprof -list 'FuncName' profile.pb.gz # 函数内逐行
go tool pprof -http=:8080 profile.pb.gz     # 火焰图/调用图
```

- **flat vs cum**：flat 是函数自身耗时，cum 含下游；先看 cum 找链路，再看 flat 找自身热点。
- **alloc_space vs inuse_space**：谁分配最多 vs 谁占用最多；泄漏看 inuse 增长。
- **goroutine 数量**：按栈聚合，找长期阻塞的栈。
- **block/mutex**：找锁竞争与 channel 阻塞点。

## 四、benchmark

```go
func BenchmarkListIssues(b *testing.B) {
    b.ReportAllocs()
    b.ResetTimer()
    for i := 0; i < b.N; i++ {
        _, _ = listIssues(ctx, store, wsID, 100)
    }
}
```

```bash
go test -run '^$' -bench . -benchmem -count=6 ./internal/issue > old.txt
# 改代码
go test -run '^$' -bench . -benchmem -count=6 ./internal/issue > new.txt
benchstat old.txt new.txt
```

- `-count=6` 取多次样本，benchstat 给中位数与显著性；单次数字不可信。
- `b.ReportAllocs` 看分配次数/字节；优化常从减少分配开始。
- benchmark 里不要包含 setup 耗时；用 `b.ResetTimer`。
- 微基准只证明函数级差异，端到端收益仍要压测/线上指标验证。

## 五、runtime/trace

```bash
go test -run TestX -trace trace.out ./internal/...
go tool trace trace.out
```

或服务端：

```go
import "runtime/trace"

f, _ := os.Create("trace.out")
_ = trace.Start(f)
defer trace.Stop()
```

- 看 goroutine 调度延迟、GC 停顿、系统调用阻塞、channel 等待。
- 适合「CPU 不高但延迟高」「goroutine 很多但不干活」类问题。
- trace 文件大，只采短窗口。

## 六、逃逸与分配

```bash
go build -gcflags='-m=2' ./internal/... 2>&1 | grep -E 'escapes to heap|moved to heap'
go test -run '^$' -bench . -benchmem -gcflags='-m' ./...
```

- 热路径上的堆分配会放大 GC 压力；能栈分配就别逃逸。
- 常见逃逸：返回局部变量指针、interface 装箱、闭包捕获、切片扩容、字符串拼接。
- 不要为省一次分配牺牲可读性；先用 benchmark 证明热点。

## 七、常见瓶颈

| 现象 | 常见原因 | 取证 |
| --- | --- | --- |
| CPU 高、QPS 上不去 | 热路径分配/序列化/正则 | CPU profile + alloc |
| 延迟高、CPU 不高 | 锁竞争、channel 阻塞、下游慢 | block/mutex profile + trace |
| 内存持续涨 | goroutine 泄漏、缓存无界、连接未关 | heap inuse + goroutine |
| GC 频繁 | 分配率高、对象太大 | alloc profile + GOGC |
| 启动慢 | 初始化串行、迁移、预热 | trace + 启动日志计时 |

> pprof 命令与判读细节见 [`references/pprof.md`](references/pprof.md)——实际取证时读。

## 八、产出前自查

- [ ] 有明确性能目标与场景，不是无目标开 profile。
- [ ] CPU 用 profile、内存用 heap、阻塞用 block/mutex，工具与问题匹配。
- [ ] benchmark 用 `-count` + benchstat，不用单次数字下结论。
- [ ] 区分函数级收益与端到端收益；端到端有压测/指标证据。
- [ ] pprof 端点只在内网/独立端口，不暴露公网。
