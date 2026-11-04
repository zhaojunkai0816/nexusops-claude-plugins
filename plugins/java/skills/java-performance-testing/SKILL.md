---
name: java-performance-testing
description: Java 性能量化取证：JMH 微基准（预热/死码消除/黑盒消费，HOT 方法对比）、async-profiler CPU/分配火焰图、arthas 在线诊断（trace/watch/profiler）、GC 日志与堆/线程 dump 判读、接口耗时与线程池瓶颈定位。当用户要「Java 性能测试、JMH、微基准、基准测试、热点方法、CPU 火焰图、async-profiler、arthas、trace 方法耗时、GC 日志、内存分配、线程 dump、线程池打满」时使用。不要用于：接口/服务负载压测（查 performance:performance-testing，k6）、编码层怎么写才快（查 java:java-performance-coding）、JVM 启动参数与 GC 调优、SQL 与索引（查 db:db-performance-testing）、应用架构扩容。
user-invocable: false
---

# java-performance-testing —— Java 性能怎么取证

本 skill 管**方法级 / JVM 级**的性能证据：微基准、火焰图、在线诊断、GC 与线程。接口负载与容量用 k6（`performance:performance-testing`），编码层纪律用 `java:java-performance-coding`。

## 一、JMH 微基准（纯计算方法）

**何时用**：集合 / 序列化 / 映射 / 加密 / 纯算法选型，不涉及 HTTP、DB、网络、Spring 上下文。

**何时不用**：能通过接口测的，一律用 k6 从外部测。JMH 测的是方法级常数成本，不替代端到端延迟。

**为什么不能手写 `System.nanoTime()` 循环**：JIT 会把结果没被使用的计算直接消除；不预热测的是解释执行；固定循环次数会让分支预测与内联状态失真。

```java
@BenchmarkMode(Mode.Throughput)
@OutputTimeUnit(TimeUnit.SECONDS)
@Warmup(iterations = 5, time = 1)
@Measurement(iterations = 5, time = 1)
@Fork(2)
@State(Scope.Thread)
public class OrderMapperBenchmark {

    private OrderMapper mapper;
    private OrderInput input;

    @Setup
    public void setup() {
        mapper = new OrderMapperImpl();
        input = Fixtures.order(); // 固定输入，避免随机噪声
    }

    @Benchmark
    public Order map() {
        return mapper.toEntity(input); // 返回值被 JMH 消费，不会被死码消除
    }
}
```

- 用 JMH Maven/Gradle 插件打 fat jar 跑，或 `mvn package` 后 `java -jar benchmarks.jar`。
- 结果看 `Score ± Error`；只有置信区间下限也拉开时才认定有差异。
- 记录 JDK 版本、CPU、堆参数——换机器数字不可比。

## 二、async-profiler（CPU / 分配火焰图）

**何时用**：接口慢但不知道慢在哪；CPU 高但方法级 trace 看不出；怀疑频繁分配 / GC 压力。

```bash
# CPU 火焰图（生产慎用，采样开销低但需授权）
asprof -d 30 -f /tmp/cpu.html <pid>

# 分配火焰图：看谁在频繁创建对象
asprof -e alloc -d 30 -f /tmp/alloc.html <pid>
```

- 火焰图看**平台**而非单个尖峰：宽而平的栈是主要成本，窄尖峰多是采样噪声。
- 分配火焰图定位大对象/高频短命对象，对应 `java:java-performance-coding` 的「少创建」纪律。
- 线上使用需授权并确认采样开销；容器内注意 `--cgroup` / 权限。

## 三、arthas 在线诊断

```bash
# 方法耗时分布（含调用次数、最大/平均 RT）
trace com.example.OrderService query '#cost > 100'

# 观测入参/返回值（低频调用）
watch com.example.OrderService query '{params, returnObj}' -x 2

# 采样 CPU 火焰图（内置 profiler）
profiler start --event cpu
profiler stop --format html
```

- `trace` 只适合低频调用；高频方法用 `monitor` 或采样，别把线上打挂。
- 先看调用次数 × 单次耗时，判断是「单次慢」还是「调用太多次」——后者是 N+1 / 循环内远程调用的信号。
- 用完立即 `stop`，不长期挂着。

## 四、GC 与线程

- **GC 日志**：看 Full GC 频率/停顿、晋升速率、老年代增长。频繁 Full GC 先找分配源头（通常不是调参数能解）。
- **堆 dump**：`jmap -dump:live,format=b,file=heap.hprof <pid>`，用 MAT 看支配树与大对象。
- **线程 dump**：`jstack <pid>` 连续抓 3 次（间隔数秒）——同一线程栈持续停在同一点才是热点；单次 dump 只能看「当下在干嘛」。
- **线程池**：看活跃线程数、队列长度、拒绝次数；队列堆积 + CPU 不高 = 下游/锁等待，不是加线程能解。

## 五、判定与产物

- JMH：置信区间下限优于基线才认定为改善；跨机器结果不比。
- 火焰图 / arthas：给出「热点方法 + 调用次数 + 单次耗时 + 占比」四要素，缺一不成立。
- 结论落 `.claude/specs/<specId>/performance/`；稳定结论（长期热点、容量瓶颈）进项目架构/容量文档。
- 需要端到端负载与基线对比 → 用 `performance:performance-testing` 的 k6 场景。

## 红线

- **禁**手写 `nanoTime` 循环当基准。
- **禁**未预热、单次运行就下性能结论。
- **禁**线上 profiler/trace 不打招呼、不限时长。
- **禁**拿不同机器/不同 JDK/不同堆参数的 JMH 数字直接比较。
- **禁**把「加线程/调大堆」当性能结论——先给证据定位瓶颈。
