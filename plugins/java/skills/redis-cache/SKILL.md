---
name: redis-cache
description: "Java 后端 Redis 缓存使用规范：key 设计、TTL 纪律、read-through 回源、正负缓存、cache-aside 一致性、序列化 RCE 防线、与分布式锁的 Lettuce/Redisson 并存。当用户要「加缓存、缓存 key 怎么起、缓存穿透/击穿/雪崩、TTL 设多长、缓存和数据库一致性、RedisTemplate 序列化配置、缓存对象反序列化失败」，或提到 RedisTemplate、GenericJacksonJsonRedisSerializer、Lettuce、read-through、负缓存 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# redis-cache —— Redis 缓存使用规范

> 防护类用法（锁、幂等、限流）不在此，见 `java:java-concurrency-guard`。

> 基建类名约定：`RedisClient`、`RedisCacheOperations`、`RedisUtils` 为团队 base 库缓存基建的类名，其他项目按等价基建替换。
> agent 运行时 Grep 项目现有 Redis 封装（`RedisTemplate`、`RedisClient`、`StringRedisTemplate`）确认；没有等价基建时按 [`references/redis-cache-templates.md`](references/redis-cache-templates.md) 模板自建（装配侧见 `java:java-autoconfigure`）。

> 关联：回源查库与 DB 层规范见 `java:mybatis`；缓存明文敏感字段等于延长敏感数据暴露面，见 `java:java-sensitive-data`。

## 一、key 设计：命名空间 + 业务维度

- 一律经 namespace 拼接（`namespace:key`，如 `user:123`、`order:detail:456`），禁裸 key。
  - namespace 用业务域单词（user、order、session、perm），key 含业务主键维度。
  - 项目封装类（如 `RedisUtils.buildKey`）统一拼，调用方不手拼。
- 多服务共享 Redis 实例时，namespace 前再叠服务前缀（`{spring.application.name}:{namespace}:key`）。
  - platform、test 共用实例时同 domain 互相串读是真实事故源。
  - 哪怕当前只有一个服务也按此约定起步，迁移零成本。
- key 序列化用 String（UTF-8），线上 `redis-cli` 肉眼可辨，排查问题靠它。
  - 禁把 key 序列化成二进制或 JSON。
- 禁在 value 里塞可从 key 推导的冗余。
- 禁用 `KEYS pattern` 遍历业务数据：O(N) 阻塞。线上枚举用 SCAN 或维护索引 Set。

## 二、TTL 纪律

- 写缓存必须带 TTL（`setWithExpire`），禁永不过期。
  - 确无过期概念的极少数常量（配置快照）也显式给长 TTL（如 7d）加明确注释。
- TTL 加随机抖动防雪崩：给 TTL 叠 ±10–20% 随机量（`base + random(base*0.2)`）。
- 正、负缓存分离，这是防穿透的核心落法：
  - 正缓存：命中真实数据，TTL 按业务容忍度（参考 30min）。
  - 负缓存：查库确认「不存在」也缓存（空串、null 标记），TTL 故意更短（参考 5min，实体重建后尽快自愈）。
  - resolve 命中负缓存标记直接按「查无」处理，不回源。
- TTL 时长写常量加 javadoc 说明理由，不散落魔法数字。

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

- 回源逻辑收敛在一个方法或组件里（read-through 封装），禁散在各 Service 各写各的「查缓存、回源、回填」。
  - 回填口径不一致是脏缓存之源。
- 热点 key 防击穿：回源前加分布式锁互斥，拿到锁的回源回填，其余等待后重读缓存。
  - 锁语义见 `java:java-concurrency-guard`（短持有、watchdog，这正是 lock 而非 idempotent 的场景）。
  - 非热点 key 不必加锁，别过度设计。

## 四、写模式：cache-aside 一致性

- 先更新 DB，再删除缓存（del，不是改）。
  - 删下次读时自然回源重建，避免「写库与写缓存两步失败产生永久不一致」。
- 禁先删缓存再更新库。
- 删除失败的兜底是短 TTL 本身。
- 一致性敏感的再叠加「更新后延迟再删一次」或订阅 binlog 异步删，不自研复杂方案起步。
- 更新类操作顺手删相关缓存，别只依赖 TTL 到期。

## 五、序列化红线（RCE 防线，配置错就是漏洞）

- Key、HashKey 用 `StringRedisSerializer`（可读，见一）。
- Value、HashValue 用 JSON（`GenericJacksonJsonRedisSerializer`，收 Jackson 3 `ObjectMapper`）。
  - 禁 JDK 原生序列化：脆弱且跨语言不兼容。
- 多态反序列化（`DefaultTyping.NON_FINAL`）必须搭配 `PolymorphicTypeValidator` 白名单，缺一不可：
  - 只开 NON_FINAL 不限白名单：任意 `@class` 可触发 gadget chain，反序列化 RCE。
  - 只设白名单不开 NON_FINAL：类型信息丢失，多态还原失效（`Set<String>` 还原不回 `HashSet`）。
  - 白名单范围：本项目包前缀加 `java.util.`、`java.lang.`、`java.time.`、`java.math.`，其余一律拒绝。
- 缓存用独立 ObjectMapper（经 `JsonMapper.builder()` 构建），禁复用 Web 层全局实例。
  - 多态配置（NON_FINAL 加 `@class` 写入）污染全局序列化链路，会波及 API 响应。
- `java.time`、`Optional` Jackson 3 已内建，无需注册模块。
- 读出类型必须与写入一致，否则 `ClassCastException`：读写类型一致性由调用方保证（RedisTemplate 泛型设计的固有约束）。
- 维护 Boot 3、Jackson 2 存量项目见 [`legacy`](references/redis-cache-legacy.md)。
  - 差异点：旧序列化器名、手动注册模块、旧定制器名。

## 六、连接与并存：cache 的 Lettuce ≠ 锁的 Redisson

- 缓存走 spring-data-redis（Lettuce）加 `RedisTemplate`。
- 分布式锁、幂等走 Redisson。
  - 两者并存：各连各的客户端与连接池，可指向同一 Redis 实例无冲突。
- 配置前缀分开：cache 用 `nexusops.redis.*`，lock 用 `nexusops.lock.redis.*`。
  - 独立连接参数，迁移、扩容互不牵连。
- 缓存模块禁顺手引 Redisson。
- 锁模块禁顺手引 spring-boot-starter-data-redis。
  - 各自最小依赖，库纯净性纪律见 `java:java-autoconfigure` 一。

## 七、封装入口与通用坑

- 统一经项目封装入口（如 `RedisClient`、`RedisCacheOperations`），禁业务代码散用裸 `RedisTemplate`。
  - namespace 拼接、序列化、TTL 纪律才能单点收口。
- 原子复合操作（判断加写加过期、限流计数、原子抢占）走 Lua 脚本（`RedisScriptExecutor`、`DefaultRedisScript`），不在应用层多步拼。
- 什么不进缓存：大 value（大于 100KB）、高频变（秒级）、强一致数据、敏感字段裸值（放掩码或加密后，见 java-sensitive-data）。
- 集合类回源结果为空时缓存空集合（走正缓存语义），别 null。
  - null 语义留给负缓存标记，混用后判断逻辑必乱。
- 连接失败降级口径：缓存是增强不是依赖。
  - 读失败回源 DB（记 WARN 不记 ERROR），禁让 Redis 抖动把读接口整个打挂。
  - fail-open 思想，与幂等的取舍同理。

## 验证清单

- [ ] 多态 NON_FINAL 配了 `PolymorphicTypeValidator` 白名单（缺一即 RCE 或失效），缓存用独立 ObjectMapper。
- [ ] 写路径先更 DB 后删缓存，删除失败有短 TTL 兜底，用户可感知的更新顺手删了缓存。
- [ ] 「查无」走负缓存（短 TTL 标记），穿透刷库打不到 DB。
- [ ] 批量预热的 TTL 带随机抖动。
- [ ] Redis 不可用时读链路回源降级，不整体打挂。
