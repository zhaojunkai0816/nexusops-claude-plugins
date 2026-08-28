---
name: redis-cache
description: Java 后端 Redis 缓存使用规范：key 命名空间设计（namespace:key + 服务前缀隔离）、TTL 纪律（禁永不过期/正负缓存/TTL 抖动防雪崩）、read-through 回源模式、cache-aside 一致性（先更库后删缓存）、穿透/击穿/雪崩三防落地（负缓存短 TTL/锁互斥回源/随机抖动）、序列化红线（String key 可读 + JSON value + 多态 NON_FINAL 必配白名单防 RCE）、独立 ObjectMapper 不污染全局、Lettuce 缓存与 Redisson 锁并存各自连接各自配置、统一入口薄封装不散用裸 RedisTemplate、Lua 脚本原子复合操作、什么不该进缓存。当用户要「加缓存、Redis 缓存、缓存 key 怎么起、缓存穿透/击穿/雪崩、TTL 设多长、缓存和数据库一致性、read-through、负缓存、RedisTemplate 序列化、GenericJackson2JsonRedisSerializer、缓存对象反序列化失败、Lettuce、redisTemplate 配置」，或 review 缓存代码时使用。不要用于：分布式锁/幂等/限流的 Redis 防护语义（查 java:java-concurrency-guard）、Redis 连接的自动装配与 starter 写法（查 java:java-autoconfigure）、DB 侧查询优化（查 java:mybatis）、本地缓存 Caffeine 选型对比。
user-invocable: false
---

# redis-cache —— Redis 缓存使用规范

> 本 skill 讲**把 Redis 当缓存用**的纪律：key 怎么起、TTL 怎么给、回源怎么写、一致性怎么保、序列化怎么配不踩 RCE。防护类用法（锁/幂等/限流）不在此，见 `java:java-concurrency-guard`。
> **基建类名约定**：下文 `RedisClient`/`RedisCacheOperations`/`RedisUtils` 为 nexusops base-cache 的类名，其他项目按等价基建替换——agent 运行时 Grep 项目现有 Redis 封装（`RedisTemplate`/`RedisClient`/`StringRedisTemplate`）确认；没有等价基建时按 [`references/redis-cache-templates.md`](references/redis-cache-templates.md) 模板自建（装配侧见 `java:java-autoconfigure`）。
> 关联：击穿防护的分布式锁见 `java:java-concurrency-guard`；回源查库与 DB 层规范见 `java:mybatis`；缓存数据的脱敏（缓存明文敏感字段=延长敏感数据暴露面）见 `java:java-sensitive-data`。

## 一、key 设计：命名空间 + 业务维度

- **一律经 namespace 拼接**（`namespace:key`，如 `user:123`、`order:detail:456`）——**禁裸 key**。namespace 用业务域单词（user/order/session/perm），key 含业务主键维度；项目封装类（如 `RedisUtils.buildKey`）统一拼，调用方不手拼。
- **多服务共享 Redis 实例时，namespace 前再叠服务前缀**（`{spring.application.name}:{namespace}:key`）——platform/test 共用实例时同 domain 互相串读是真实事故源；哪怕当前只有一个服务也按此约定起步，迁移零成本。
- **key 可读性**：key 序列化用 String（UTF-8），线上 `redis-cli` 里肉眼可辨——排查问题靠它，禁把 key 序列化成二进制/JSON。
- **禁在 value 里塞可从 key 推导的冗余**；**禁**用 `KEYS pattern`（O(N) 阻塞）遍历业务数据——线上枚举用 SCAN 或维护索引 Set。

## 二、TTL 纪律

- **写缓存必须带 TTL**（`setWithExpire`），**禁永不过期**——无 TTL 的 key 是泄漏与脏数据之源（业务删漏/结构演进后旧值永存）。确无过期概念的极少数常量（如配置快照）也显式给长 TTL（如 7d）+ 明确注释。
- **TTL 加随机抖动防雪崩**：批量预热/同一批 key 的 TTL 统一值 = 同一秒集体过期、请求全打 DB。给 TTL 叠 ±10–20% 随机量（`base + random(base*0.2)`）。
- **正/负缓存分离**（防穿透的核心落法）：
  - **正缓存**：命中真实数据，TTL 按业务容忍度（参考 30min）。
  - **负缓存**：查库确认「不存在」也缓存（空串/null 标记），TTL **故意更短**（参考 5min）——既挡住恶意穿透刷库，又保证实体重建后尽快自愈。
  - resolve 时命中负缓存标记直接按「查无」处理，**不回源**。
- TTL 时长写常量 + javadoc 说明理由，别散落魔法数字。

## 三、读模式：read-through 回源

```java
// 标准读链路：缓存命中直接返回 → 未命中回源 → 回填（含负缓存分支）
T v = cache.get(namespace, key);
if (v != null) { return isNegativeMarker(v) ? null : v; }   // 命中：负标记→null，否则返回
T fromDb = repository.findXxx(id);                           // 回源
if (fromDb == null) {
    cache.setWithExpire(namespace, key, NEGATIVE_MARKER, SHORT_TTL);   // 负缓存
    return null;
}
cache.setWithExpire(namespace, key, fromDb, jitteredTtl());  // 正缓存 + 抖动
return fromDb;
```

- 回源逻辑**收敛在一个方法/组件里**（read-through 封装），**禁**散在各 Service 各写各的「查缓存-回源-回填」——回填口径不一致是脏缓存之源。
- **热点 key 防击穿**：回源前加分布式锁互斥（拿到锁的回源回填，其余等待后重读缓存）——锁语义见 `java:java-concurrency-guard`（**短持有、watchdog**，这正是 lock 而非 idempotent 的场景）。非热点 key 不必加锁，别过度设计。

## 四、写模式：cache-aside 一致性

- **先更新 DB，再删除缓存**（del，不是改）——删下次读时自然回源重建，避免「写库与写缓存两步失败产生永久不一致」。
- **禁先删缓存再更新库**：删后到库更新前的并发读会把旧值重新填进缓存，脏到下次过期。
- 删除失败的兜底：**短 TTL 是最终一致性的底线**——哪怕删除链路出 bug，缓存也活不过 TTL；对一致性敏感的再叠加「更新后延迟再删一次」或订阅 binlog 异步删，不自研复杂方案起步。
- 更新类操作顺手删相关缓存，别只依赖 TTL 到期——用户改完头像刷新页面还看到旧头像，是「只靠 TTL」的典型体验 bug。

## 五、序列化红线（RCE 防线，配置错就是漏洞）

- **Key/HashKey 用 `StringRedisSerializer`**（可读，见一）；**Value/HashValue 用 JSON**（`GenericJackson2JsonRedisSerializer` 类），禁 JDK 原生序列化（`JdkSerializationRedisSerializer`——脆弱 + 跨语言不兼容）。
- **多态反序列化（`DefaultTyping.NON_FINAL`）必须搭配 `PolymorphicTypeValidator` 白名单，缺一不可**：
  - 只开 NON_FINAL 不限白名单 = 任意 `@class` 可触发 gadget chain，**反序列化 RCE**；
  - 只设白名单不开 NON_FINAL = 类型信息丢失，多态还原失效（`Set<String>` 还原不回 `HashSet`）。
  - 白名单范围：本项目包前缀 + `java.util./java.lang./java.time./java.math.`，其余一律拒绝。
- **缓存用独立 ObjectMapper**，禁复用 Web 层全局实例——多态配置（NON_FINAL + `@class` 写入）污染全局序列化链路会波及 API 响应。
- 时间类型注册 JavaTimeModule（项目统一格式），`Optional` 等注册 Jdk8Module；读出类型必须与写入一致，否则 `ClassCastException`——读写类型一致性由调用方保证（模板里注释讲清这是 RedisTemplate 泛型设计的固有约束）。

## 六、连接与并存：cache 的 Lettuce ≠ 锁的 Redisson

- **缓存走 spring-data-redis（Lettuce）+ `RedisTemplate`**；分布式锁/幂等走 Redisson（见 java-concurrency-guard）。**两者并存**：各连各的客户端与连接池，可指向同一 Redis 实例无冲突。
- **配置前缀分开**：cache 用 `nexusops.redis.*`，lock 用 `nexusops.lock.redis.*`——独立连接参数，迁移/扩容互不牵连。
- 缓存模块**禁**顺手引 Redisson、锁模块**禁**顺手引 spring-boot-starter-data-redis——各自最小依赖（库纯净性见 `java:java-autoconfigure`）。

## 七、封装入口与通用坑

- **统一经项目封装入口**（如 `RedisClient`/`RedisCacheOperations`），**禁**业务代码散用裸 `RedisTemplate`——namespace 拼接、序列化、TTL 纪律才能单点收口。
- **原子复合操作走 Lua 脚本**（`RedisScriptExecutor`/`DefaultRedisScript`）：「判断+写+过期」等多步操作不在应用层拼（并发窗口 + 多次 RTT）——如限流计数、原子抢占。
- **什么不进缓存**：大 value（>100KB 的对象/集合，压网络与内存）、高频变（秒级变的数据缓存了也白缓存）、强一致数据（余额扣减后的精确值）、敏感字段裸值（要缓存放掩码或加密后，见 java-sensitive-data）。
- **缓存空集合 vs 空指针**：集合类回源结果为空时缓存空集合（走正缓存语义），别 null——null 语义留给负缓存标记，混用后判断逻辑必乱。
- 连接失败降级口径：缓存是增强不是依赖——读失败回源 DB（记 WARN 不记 ERROR），**禁**让 Redis 抖动把读接口整个打挂（fail-open 思想，与幂等的取舍同理见 java-concurrency-guard 三）。

## 验证清单

加缓存 / review 缓存代码前逐条勾：

- [ ] key 走 namespace 拼接 + 业务维度；共享实例叠了服务前缀；无裸 key
- [ ] 所有写缓存带 TTL；批量预热有抖动；TTL 是常量带注释
- [ ] 「查无」走负缓存（短 TTL 标记），穿透刷库打不到 DB
- [ ] 回源逻辑收敛单点；热点 key 回源有锁互斥（lock 不是 idempotent）
- [ ] 写路径先更 DB 后删缓存；删除失败有短 TTL 兜底；用户可感知的更新顺手删了缓存
- [ ] Value JSON 序列化；多态 NON_FINAL 配了白名单（缺一即 RCE/失效）；缓存独立 ObjectMapper
- [ ] 没散用裸 RedisTemplate；复合原子操作走 Lua
- [ ] 大 value/高频变/强一致/敏感裸值没进缓存
- [ ] Redis 不可用时读链路回源降级，不整体打挂
