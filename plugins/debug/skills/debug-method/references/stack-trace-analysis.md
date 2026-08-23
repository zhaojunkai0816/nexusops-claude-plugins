# 栈帧分析详解

> debug-method SKILL.md 六的展开。stack trace 是调试信息密度最高的证据，多数人只读了 10%。

## 一、栈里有什么

| 要素 | 说明 | 怎么用 |
| --- | --- | --- |
| 错误类型 | 什么种类的异常 | 直接指向假设类别（NPE→null 处理；CME→并发修改；Timeout→集成/性能） |
| 错误消息 | 失败上下文 | 找出「哪个值/哪个操作」——超时多少 ms？哪个 key 找不到？ |
| 抛出点（最顶帧） | 异常起源 | 看现场，但**不一定是责任点**（框架深处的 NPE 责任通常在传参的应用代码） |
| 调用链 | 到达失败点的路径 | 向上追：非法状态是谁造出来的 |
| 框架帧 vs 应用帧 | 库代码 vs 自己代码 | **第一个应用帧**才是排查起点 |
| async 边界 | 线程切换/回调/协程断点 | 栈在此截断，真实链路要靠 trace_id/日志拼接 |

## 二、读栈五步法

1. 从栈顶确认错误类型和消息——先搞清「什么错」。
2. **向下扫到第一个应用包名的帧**——那是你的代码第一次参与的地方。
3. 读那一帧的代码：入参、可能的 null、状态假设。
4. 沿调用链向上读 2~3 帧应用代码——理解「怎么走到这的」，非法状态在哪里产生。
5. 看模式：在循环里？在回调里？在 async 操作之后？——loop 提示集合元素脏数据，callback/async 提示时序问题。

## 三、常见模式判例

### 模式 1：NPE 深在框架代码 → 责任在传参处

```
NullPointerException
  at java.util.HashMap.hash(HashMap.java:339)
  at java.util.HashMap.get(HashMap.java:556)
  at com.myapp.service.UserService.findUser(UserService.java:45)   ← 这里
```

判读：框架不会自己 NPE——应用传了 null 进 HashMap.get。看 UserService.java:45 哪来的 null（上游参数没校验/缓存 miss 返回 null）。**别去修框架调用加 try-catch，修数据来源。**

### 模式 2：长等待后超时 → 集成/容量问题

```
TimeoutException: Operation timed out after 30000ms
  at okhttp3.internal.http2.Http2Stream.waitForIo(...)
  at com.myapp.api.PaymentClient.processPayment(PaymentClient.java:89)   ← 这里
```

判读：外部服务慢/无响应。排查方向不是这行代码，而是：对方是否慢（网关侧 P95）、重试是否放大、有没有熔断兜底。假设类别走「集成失败」。

### 模式 3：并发修改异常 → 时序/线程安全问题

```
ConcurrentModificationException
  at java.util.ArrayList$Itr.checkForComodification(...)
  at com.myapp.processor.BatchProcessor.process(BatchProcessor.java:112)   ← 这里
```

判读：遍历中有别的线程（或同线程递归）改了集合。排查：谁在改（搜索该集合的所有写点）、是否跨线程共享、该用并发集合还是加锁/快照遍历。假设类别走「逻辑-竞态」。

## 四、async/并发栈的特殊处理

栈在线程切换处断掉（`ThreadPool.runWorker`、`CompletableFuture`、协程 resume、前端 Promise/async）时：

- 断点前后的因果**不在同一个栈里**——需要靠 correlation ID / trace_id 把两段日志拼起来（见 distributed-debugging.md）。
- 有些运行时给异步栈还原（JVM 的 async-profiler 因果栈、Node 的 async_hooks、浏览器的 async stack traces），能用则用。
- 并发 bug 的栈可能每次都不一样——栈不稳定本身就是「竞态」的证据，此时别死磕单次栈，转统计对比。

## 五、栈增强手段

错误平台（Sentry 类）能把栈变厚，排查时优先找这些信息：

- **源码上下文**：每帧前后几行代码（release/commit 关联）。
- **局部变量**：失败帧的变量值（debug 模式下）。
- **breadcrumbs**：错误前的事件序列（用户点了什么、发了什么请求）。
- **source map**：前端压缩代码还原到源码。
- **fingerprint**：同类栈聚合，看这一簇的首次出现时间（对齐部署时间线）。

> 没有错误平台时，最低配也要保证：异常日志带**完整 cause 链**（`e.getCause()` 链条不丢）+ correlation ID。只打 `e.getMessage()` 丢栈等于销毁证据。
