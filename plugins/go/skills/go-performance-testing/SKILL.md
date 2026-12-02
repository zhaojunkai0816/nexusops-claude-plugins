---
name: go-performance-testing
description: "Go 性能量化取证：pprof、benchmark、runtime/trace 与逃逸分析。当用户要「Go 性能分析、pprof 怎么用、Go CPU 火焰图、Go 内存泄漏、Go benchmark、benchstat、go trace、Go 逃逸分析」或提到 Go profiling 时使用。"
user-invocable: false
paths:
  - "**/*.go"
  - "**/profiling/**"
---

# go-performance-testing —— Go 性能取证

接口负载压测走 `performance:performance-testing`。

## 一、先问目标

- 延迟：P95/P99 超标在哪，目标值多少。
- 吞吐：饱和点在 CPU、IO、锁还是下游。
- 内存：常驻涨、峰值高还是 GC 频繁。
- 启动：冷启动慢在哪一段。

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

- CPU profile 默认采 `seconds=30`。
- heap 默认采样，看 `inuse_space` 与 `alloc_space` 两种视角。
- block、mutex 取前先开 `runtime.SetBlockProfileRate` / `SetMutexProfileFraction`，只在排障窗口开。
- 取 profile 或判读时读 [`references/pprof.md`](references/pprof.md)。
- 只写 benchmark 时用正文，不预载。

## 三、pprof 判读

```bash
go tool pprof -top -cum profile.pb.gz       # 累计耗时
go tool pprof -list 'FuncName' profile.pb.gz # 函数内逐行
go tool pprof -http=:8080 profile.pb.gz     # 火焰图/调用图
```

- 先看 cum 定位耗时链路，再看 flat 定位函数自身热点。
- 泄漏看 `inuse_space` 增长，分配热点看 `alloc_space`。
- goroutine 按栈聚合，找长期阻塞的栈。
- 采样开关、heap/goroutine/trace 判读见 [`references/pprof.md`](references/pprof.md)。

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

- `-count=6` 取 6 次样本，少于 6 次不下结论。
- 改前改后同机、同负载、同 `GOGC`，固定环境再比。
- `benchstat` 看中位数与 p 值，出现统计显著性才算有结论。
- 分配数据靠 `b.ReportAllocs` 与 `-benchmem`，优化常从减少分配开始。
- benchmark 不含 setup 耗时，计时前用 `b.ResetTimer`。
- 微基准只证明函数级差异，端到端收益仍要压测或线上指标验证。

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

- 热路径堆分配放大 GC 压力，能栈分配就不逃逸。
- 常见逃逸源：返回局部变量指针、interface 装箱、闭包捕获、切片扩容、字符串拼接。

## 七、常见瓶颈

| 现象 | 常见原因 | 取证 |
| --- | --- | --- |
| CPU 高、QPS 上不去 | 热路径分配/序列化/正则 | CPU profile + alloc |
| 延迟高、CPU 不高 | 锁竞争、channel 阻塞、下游慢 | block/mutex profile + trace |
| 内存持续涨 | goroutine 泄漏、缓存无界、连接未关 | heap inuse + goroutine |
| GC 频繁 | 分配率高、对象太大 | alloc profile + GOGC |
| 启动慢 | 初始化串行、迁移、预热 | trace + 启动日志计时 |

## 八、反模式

| 反模式 | 后果 |
| --- | --- |
| 无目标就开 profile | 只看到无关热点，无法归因 |
| 单次 benchmark 下结论 | 噪声当收益，改错方向 |
| 采样窗口随手定 | 过短噪声大，过长拖慢线上 |
| 生产长期全开 block/mutex 采样 | 持续性能开销，排障后未关 |
| 未证明热点就优化分配 | 热路径没动，可读性先降 |
