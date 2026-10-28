---
name: java-concurrency-guard
description: Java 后端防并发/防重/流量防护选型与使用。当用户要「防超卖、防重复提交、防连点、加分布式锁、幂等处理、接口限流、熔断降级、@DistributedLock、@Idempotent、@RateLimit、@CircuitBreaker、Redisson、并发扣减怎么防、锁 key 怎么设计、watchdog 续期、trySet、幂等 token、开虚拟线程、virtual threads、spring.threads.virtual.enabled」，或 review 并发防护代码时使用。不要用于：锁/幂等基建的自动装配与 starter 写法（查 java:java-autoconfigure）、DB 层乐观锁 @Version（查 java:mybatis）、单机 JUC/线程池并发工具、前端防抖节流。
user-invocable: false
paths:
  - "**/*.java"
---

# java-concurrency-guard —— 防并发 / 防重 / 流量防护（锁 / 幂等 / 限流 / 熔断）

> 本 skill 讲业务代码遇到「防超卖 / 防连点 / 限流 / 熔断」时**选哪个、怎么标、坑在哪**。四个能力同族同构：方法注解 + SpEL key + AOP 切面 + 失败抛业务异常（HTTP 200 + 业务码，前端可直显 message）。
> **基建类名约定**：下文 `@DistributedLock`/`@Idempotent`/`@RateLimit`/`@CircuitBreaker`/`LockOperator`/`IdempotentTokenStore` 等为 nexusops base 库的注解/类名，其他项目按等价基建替换——agent 运行时 Grep 项目现有防护注解确认；没有等价基建时按 [`references/guard-templates.md`](references/guard-templates.md) 模板自建（装配侧见 `java:java-autoconfigure`）。
> 关联：拦截后的错误响应见 `java:java-error-handling`（200+业务码）；DB 层乐观锁 `@Version` 见 `java:mybatis`（最后兜底防线）；RBucket mock 泛型坑见 java-coding-style 的 references/java-pitfalls；装配写法见 `java:java-autoconfigure`；Redis 当缓存用（与锁的 Redisson 并存各自连接）的规范见 `java:redis-cache`。

## 一、选型决策（核心：四件套各防什么，不可互替）

| 需求现象 | 用什么 | 机制 | 失败动作 |
| --- | --- | --- | --- |
| **防超卖 / 并发互斥**（同一资源同时只能一个操作在改） | `@DistributedLock` | Redisson 可重入锁，**短持有**：方法执行期持有、`finally` 释放、watchdog 续期 | 抛 `BizException`（锁冲突） |
| **防连点 / 抖动重复提交**（用户重复点「提交」、网络重试） | `@Idempotent` | Redis token 抢占，**长持有**：固定 TTL 窗口、方法结束**不**释放、到期自然失效 | 抛 `BizException`（请勿重复提交） |
| **防流量打爆**（QPS/并发超上限） | `@RateLimit` | 令牌桶，按 SpEL 维度（用户/IP/接口）限流 | 抛 `BizException`（请求过于频繁） |
| **防下游故障扩散**（依赖失败率/慢调用率高） | `@CircuitBreaker` | 状态机 CLOSED↔OPEN↔HALF_OPEN，OPEN 直接拒绝 | 抛 `BizException`（服务暂不可用） |

**lock vs idempotent 是最容易混的一对**（机制都占个 Redis 键，语义完全不同）：

- **锁的生命周期跟着方法走**：方法返回即释放（watchdog 只防执行期超时）。用它防连点 → 第一次请求返回、锁立刻释放，连点的第二次**立即拿到锁再次落库**，防不住。
- **token 的生命周期跟着 TTL 走**：方法返回不释放，TTL 内第二次提交直接拦截。用它防超卖 → TTL 过后照样并发，且粒度是「同一业务标识的重复请求」不是「资源互斥」，防不住。
- 判定口诀：**「同一时刻只能一个在改」用 lock；「短时间内不许再来一次」用 idempotent**。既要互斥又要防重的（下单），两个注解叠加标同一方法。

## 二、@DistributedLock 使用规范

```java
@DistributedLock(key = "'order:' + #orderId")     // key 必须含业务维度
public void deductStock(Long orderId) { ... }
```

- **key 必须含业务维度**（`'order:' + #orderId`）——**禁固定 key**：固定 key = 全局串行化，所有用户/资源互相卡死。
- **watchdog 缺省启用**（`expireTime = -1`）：业务执行期间自动续期，业务超时不误释、宕机不死锁。**显式 `expireTime > 0` 是固定持有到期强释**——只在业务上限明确可知时用（如「该操作 30s 必失败」），拿它防宕机死锁是误用（先想到 watchdog）。
- `waitTime` 控制排队等待上限：抢不到锁等一会（短等待+友好提示）还是立即拒绝（0），按业务体验定。
- 拿不到锁/超时 → 抛业务异常（HTTP 200 + 锁冲突码），前端直显「操作冲突请重试」类 message。
- **锁内只放必须互斥的资源操作**，不放整个用户请求——锁粒度越细，并发越好。
- 释放安全靠实现内部校验持有者，**勿绕过操作接口手动操作 `RedissonClient`**（误释他人的锁）。
- 归层：标在 **biz 编排方法 / domain 服务方法**（互斥的是业务动作），不标 Controller。

## 三、@Idempotent 使用规范

```java
@Idempotent(key = "'submit:' + #formId", userScoped = true,
            expireTime = 10, message = "正在处理，请勿重复提交")
public ApiResult<Void> submit(Long formId) { ... }
```

- **key 含业务维度**（单号/表单 id），`userScoped = true` 再叠用户维度（同一表单不同用户互不干扰）。
- **TTL 窗口**按业务节奏：提交类 5–10s；重试敏感的资金类可更长，但要与「合法的再次操作」区分（用户改完重新提交是新 key/新窗口的场景别误伤）。
- **token 不主动释放**：靠 TTL 自然过期。**禁**手动删 Redis key——会把幂等窗口戳穿，第二次提交在窗口内穿透落库。
- key 超长自动走 MD5 摘要（防 Redis key 过长）——实现层兜底，业务侧 key 前缀+业务量即可，别自己先拼一段超长串。
- **fail-open / fail-close 取舍**（Redis 不可用时放行还是拦截）：
  - 默认 **fail-open（放行）**：防护是增强不是依赖，Redis 抖动不该把提交功能整个打挂——防连点场景合理默认。
  - **资金扣减类改 fail-close（拦截）**：重复扣款的代价 > 不可用的代价；再配人工对账兜底。
- 底层用 `RBucket.trySet`（Redis `SET NX EX` 原子语义），**不用 `RLock`**（见一的辨析）。

## 四、@RateLimit / @CircuitBreaker 使用规范

- **限流维度用 SpEL 声明**（按用户 `#userId` / 按 IP / 按接口固定 key），别全接口一把尺——公开接口按 IP 严、登录后接口按用户松。
- **单机令牌桶语义**要知道：多实例部署时**各实例各自限流**（4 实例 × 100 QPS = 名义 400）——够用的场景别过度设计；真要全局精确配额才上分布式方案。
- **熔断标在「对外部依赖的调用」上**（第三方 API/下游服务客户端方法），不包自家纯内存逻辑；OPEN 期间调用直接拒绝（快速失败），HALF_OPEN 放探测流量试恢复。
- 熔断触发抛业务异常（「服务暂不可用请稍后重试」）——与「依赖中间件不可达」的系统级 500 区分开：熔断是**主动拒绝**（可恢复的业务级），后者是**真故障**（系统级）。
- 限流/熔断状态都在本实例内存（Bucket4j / resilience4j）——重启清零，属预期。

## 五、通用坑

- **AOP 自调用失效**：同类内部 `this.method()` / 直接调本类方法**不走 Spring 代理**，注解全部失效——防护方法必须从外部 Bean 调入（或自注入代理调用）。写了注解不生效排查时**先看调用路径**。
- **SpEL key 拼错丢业务量**：`key = "'order'"`（忘了 `+ #orderId`）→ 所有请求同一把锁/同一个幂等 token——全局串行或全局只能提交一次。上线路径必查。
- **注解标了但 key 维度过粗**：`'deduct:'` 不带商品 id → 不同商品互相卡；幂等同理。
- **拿防护注解当事务边界**：锁/幂等不等于事务——方法内多步 DB 操作该有 `@Transactional` 的照样要（互斥与原子性是两件事）。
- **测试 mock**：`RBucket<String>` 泛型不协变，`when(...).thenReturn(...)` 编译报错，用 `doReturn`（详见 java-coding-style 的 references/java-pitfalls）。
- **三层防线各归其位**：应用层锁（互斥）→ 业务层幂等（防重）→ **DB 层乐观锁 `@Version`（最后兜底）**（见 `java:mybatis`）。应用层全被绕过（并发窗口/新代码忘加锁）时，乐观锁挡住最后一下覆盖写——关键资源三层都要有。

## 六、错误码与前端协作（呼应 java-error-handling）

四件套拦截都走**业务级**语义：HTTP 200 + 业务码 + 可直显 message：

| 拦截 | 业务码段 | 前端动作 |
| --- | --- | --- |
| 锁冲突 | 20002 段 | 直显「操作冲突，请重试」 |
| 幂等拦截 | 20003 | 直显「请勿重复提交」（不重试） |
| 限流 | 20004 | 直显「请求过于频繁」（退避后重试） |
| 熔断 OPEN | 20005 | 直显「稍后重试」（不立即重试） |

- message 可由注解属性覆盖（`message = "..."`），code 保持稳定分段——前端按 code 分支、不 parse message（见 `java:java-error-handling` 二）。
- 新增防护拦截类型时：先落业务码枚举（20000 段领域子段），别复用限流/幂等的既有码。

## 七、虚拟线程开启后的纪律（按需：`spring.threads.virtual.enabled=true` 才适用）

基线 Java 21 后 IO 密集服务可开虚拟线程（Boot 配 `spring.threads.virtual.enabled=true`，Tomcat 请求线程虚拟化）。开了之后四件套语义不变，纪律多三条（未开启的项目不涉及）：

- **synchronized 长持锁块要挪**：虚拟线程在 synchronized 块内会 pin 住载体平台线程（JDK 21 未解决 pinning）——块内做文件 IO / 大缓冲拷贝 / 下游调用的，换 `ReentrantLock` 或把慢操作挪出同步块；短临界区（纯内存操作）可留。
- **ThreadLocal 别挂重物**：虚拟线程按请求海量创建，ThreadLocal 里的重对象（大 buffer / 缓存实例）随线程量线性放大内存——跨请求复用走单例组件字段，不挂线程。
- **别池化虚拟线程**：线程是「租的」不是「养的」——并发用 per-task（`Executors.newVirtualThreadPerTaskExecutor` / `Thread.ofVirtual()`），传统线程池调参（核心数/队列长度）那套对它无效；CPU 密集型服务不开（虚拟线程只救 IO 等待）。
- 资源上限不随线程数走：DB 连接池 / 信号量 / 下游配额才是真瓶颈，`@RateLimit` / `@CircuitBreaker` 照常标、语义不变。

## 验证清单

标防护注解 / review 防护代码前逐条勾：

- [ ] 需求语义选对了：互斥（lock）/ 防重（idempotent）/ 限流（rate）/ 熔断（circuit），没拿锁防连点或拿 token 防超卖
- [ ] SpEL key 含业务维度，维度粒度与资源一致（商品级/订单级），无固定 key
- [ ] 需要用户隔离的幂等加了 `userScoped`；TTL 与业务节奏匹配
- [ ] lock 用 watchdog 缺省；显式 expireTime 有明确的业务上限依据
- [ ] 幂等 token 没被手动释放/删除；fail-open/close 与业务代价匹配（资金类 fail-close）
- [ ] 调用路径走代理（无同类自调用）；注解标在 biz/domain 方法上
- [ ] 关键资源 DB 层还有乐观锁兜底（三层防线齐）
- [ ] 拦截错误码落业务段、message 可直显；前端动作与 code 对得上
