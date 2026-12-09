---
name: java-concurrency-guard
description: "Java 后端防并发/防重/流量防护选型与使用。当用户要「防超卖、防重复提交、加分布式锁、幂等处理、接口限流、熔断降级、并发扣减怎么防、锁 key 怎么设计、watchdog 续期、开虚拟线程、@DistributedLock、@Idempotent、@RateLimit、@CircuitBreaker、Redisson」，或 review 并发防护代码时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# 防并发、防重与流量防护

> 团队 base 库提供 `@DistributedLock`、`@Idempotent`、`@RateLimit`、`@CircuitBreaker` 四个注解，以及 `LockOperator`、`IdempotentTokenStore` 等类。其他项目按等价基建替换：agent 运行时先 Grep 项目现有的防护注解，确认已经有哪些，再决定复用还是自建。项目没有等价基建时，按 [`references/guard-templates.md`](references/guard-templates.md) 的模板自建。

## 一、按需求选防护件

四个防护件同族同构：都是方法注解加 SpEL key、AOP 切面，拦截后抛业务异常（HTTP 200 加业务码，前端可以直接展示 message）。它们各防一类问题，不能互相替代。

| 需求现象 | 用什么 | 怎么防 | 失败时 |
| --- | --- | --- | --- |
| 防超卖、并发互斥，同一资源同时只能有一个操作在改 | `@DistributedLock` | Redisson 可重入锁，方法执行期持有，finally 释放，watchdog 续期 | 抛锁冲突业务异常 |
| 防连点、防抖动重复提交 | `@Idempotent` | Redis token 抢占，固定 TTL 窗口，方法结束不释放，到期自然失效 | 抛请勿重复提交业务异常 |
| 防流量打爆，QPS 或并发超过上限 | `@RateLimit` | 令牌桶，按 SpEL 维度限流 | 抛请求过于频繁业务异常 |
| 防下游故障扩散，依赖失败率或慢调用率高 | `@CircuitBreaker` | 状态机在 CLOSED、OPEN、HALF_OPEN 之间切换，OPEN 直接拒绝 | 抛服务暂不可用业务异常 |

lock 和 idempotent 最容易混，因为两者都占一个 Redis 键，但语义完全不同：

- 锁的生命周期跟方法走。方法一返回，锁立刻释放，watchdog 只防执行期超时。用它防连点时，第一次请求返回后锁就没了，连点的第二次立即拿到锁再次落库，防不住。
- token 的生命周期跟 TTL 走。方法返回不释放，TTL 内第二次提交直接被拦。用它防超卖时，TTL 一过照样并发，而且它的粒度是「同一业务标识的重复请求」，不是「资源互斥」，也防不住。

判断口诀：「同一时刻只能一个在改」用 lock，「短时间内不许再来一次」用 idempotent。既互斥又防重的场景（比如下单），两个注解叠在同一个方法上。

## 二、@DistributedLock 的用法

```java
@DistributedLock(key = "'order:' + #orderId")     // key 必须带业务维度
public void deductStock(Long orderId) { ... }
```

- key 必须包含业务维度，例如 `'order:' + #orderId`。禁写固定 key：固定 key 等于全局串行化，所有用户和资源互相卡死。
- watchdog 默认开启（`expireTime = -1`），靠它防宕机死锁，不要为了防死锁手动定一个很短的 expireTime。
- 只有业务上限明确可知时（比如这个操作三十秒内必然失败），才显式设 `expireTime > 0`，让锁到期强释。
- 用 `waitTime` 控制排队等待上限：抢不到锁时，是短等一会再友好提示，还是立即拒绝（0），按业务体验定。
- 锁里只放必须互斥的资源操作，不要包住整个用户请求。锁粒度越细，并发越好。
- 释放安全由实现内部校验持有者保证，不要绕过操作接口去手动操作 `RedissonClient`，否则会误释别人的锁。
- 锁标在 biz 编排方法或 domain 服务方法上，互斥的是业务动作，不标 Controller。

## 三、@Idempotent 的用法

```java
@Idempotent(key = "'submit:' + #formId", userScoped = true,
            expireTime = 10, message = "正在处理，请勿重复提交")
public ApiResult<Void> submit(Long formId) { ... }
```

- key 要含业务维度，比如单号、表单 id；需要按用户隔离时加 `userScoped = true`，同一表单的不同用户互不干扰。
- TTL 窗口按业务节奏定，提交类一般五到十秒。重试敏感的资金类可以更长，但要和「合法的再次操作」区分开：用户改完重新提交属于新 key、新窗口，别误伤。
- token 不主动释放，靠 TTL 自然过期。禁手动删 Redis key，删了等于把幂等窗口戳穿，第二次提交会在窗口内穿透落库。
- key 太长时实现层会自动转 MD5 摘要，业务侧只要写好 key 前缀和业务量，别自己先拼超长串。
- Redis 不可用时是放行还是拦截，按业务代价决定。默认 fail-open 放行，因为防护是增强不是依赖，Redis 抖动不该把提交功能整个打挂；资金扣减类改 fail-close 拦截，因为重复扣款的代价大于暂时不可用，再配人工对账兜底。
- 底层用 `RBucket.trySet` 原子抢占，不要用 `RLock`，原因见第一节的辨析。

## 四、@RateLimit 和 @CircuitBreaker 的用法

- 限流维度用 SpEL 声明，可以按用户 `#userId`、按 IP、按接口固定 key。不要所有接口同一把尺子：公开接口按 IP 严一点，登录后接口按用户松一点。
- 单机令牌桶的语义是每个实例各自限流。四实例部署、每个配 100 QPS，实际名义上是 400。够用的场景别过度设计，真要全局精确配额才上分布式方案。
- 熔断标在对外部依赖的调用上，比如第三方 API、下游服务客户端方法，不要包自家纯内存逻辑。
- 熔断触发抛业务异常（服务暂不可用），要和中间件不可达的系统级 500 区分开：熔断是业务级主动拒绝，500 是真故障。
- 限流和熔断的状态都在本实例内存里（Bucket4j、resilience4j），重启清零，这是预期行为。

## 五、常见坑

- AOP 自调用失效。同类里 `this.method()` 不走代理，注解全部失效。防护方法要从外部 Bean 调入，或者自注入代理；不生效时先查调用路径。
- SpEL key 拼错丢业务量。比如 `key = "'order'"` 忘了 `+ #orderId`，所有请求共用同一把锁或同一个幂等 token，结果全局串行或全局只能提交一次。上线前必查。
- 注解标了但 key 维度过粗。比如 `'deduct:'` 不带商品 id，不同商品互相卡住，幂等同理。
- 拿防护注解当事务边界。锁和幂等都不等于事务，方法内多步 DB 操作该加 `@Transactional` 的照样要加，互斥和原子性是两件事。
- 测试 mock 时，`RBucket<String>` 泛型不协变，`when(...).thenReturn(...)` 会编译报错，改用 `doReturn`。
- 三层防线各归其位：应用层锁负责互斥，业务层幂等负责防重，DB 层乐观锁 `@Version` 负责最后兜底。应用层全被绕过时（并发窗口、新代码忘加锁），乐观锁挡住最后一次覆盖写。关键资源三层都要有。

## 六、错误码与前端协作

四件套的拦截都走业务级语义：HTTP 200 加业务码，message 可以直接展示。

| 拦截 | 业务码段 | 前端动作 |
| --- | --- | --- |
| 锁冲突 | 20002 段 | 直显「操作冲突，请重试」 |
| 幂等拦截 | 20003 | 直显「请勿重复提交」，不重试 |
| 限流 | 20004 | 直显「请求过于频繁」，退避后重试 |
| 熔断 OPEN | 20005 | 直显「稍后重试」，不立即重试 |

- message 可以由注解属性覆盖（`message = "..."`），code 保持稳定分段。
- 前端按 code 分支，不 parse message。
- 新增防护拦截类型时，先落一个业务码枚举（20000 段的领域子段），不要复用限流或幂等的既有码。

## 七、开启虚拟线程后的纪律

基线 Java 21 之后，IO 密集服务可以开虚拟线程（`spring.threads.virtual.enabled=true`）。开启后四件套语义不变，只是多四条纪律；没开虚拟线程的项目不涉及。

- synchronized 会 pin 住载体平台线程（JDK 21 未解决 pinning）。块内有文件 IO、大缓冲拷贝或下游调用时，换成 `ReentrantLock` 或挪出同步块；纯内存的短临界区可以保留。
- ThreadLocal 不挂重物。虚拟线程按请求海量创建，ThreadLocal 里的重对象会随线程量线性放大内存，跨请求复用的对象放单例组件字段。
- 不池化虚拟线程，用 per-task 的 `Executors.newVirtualThreadPerTaskExecutor` 或 `Thread.ofVirtual()`。
- CPU 密集型服务不要开，虚拟线程只救 IO 等待；资源上限也不随线程数走，DB 连接池、信号量、下游配额才是真瓶颈。

## 验证清单

标防护注解或 review 防护代码前逐条勾：

- [ ] 需求语义选对了：互斥用 lock，防重用 idempotent，限流用 rate，熔断用 circuit；没有拿锁防连点，也没有拿 token 防超卖。
- [ ] SpEL key 含业务维度，维度和资源一致，没有固定 key。
- [ ] 需要用户隔离的幂等加了 `userScoped`。
- [ ] TTL 与业务节奏匹配。
- [ ] lock 用 watchdog 缺省。
- [ ] 显式 expireTime 有明确的业务上限依据。
- [ ] 幂等 token 没被手动释放。
- [ ] fail-open 还是 fail-close 与业务代价匹配，资金类 fail-close。
- [ ] 调用路径走代理，没有同类自调用。
- [ ] 注解标在 biz 或 domain 方法上。
- [ ] 关键资源在 DB 层还有乐观锁兜底，三层防线齐。
- [ ] 拦截错误码落在业务段，message 可以直接展示。
- [ ] 前端动作和 code 对得上。
