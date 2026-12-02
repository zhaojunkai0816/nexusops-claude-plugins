---
name: java-logging
description: "Java 日志规范。SLF4J 门面 + Logback、五级分级、占位符、异常打印、TraceId MDC、操作日志注解、脱敏。当用户要「打日志、日志级别怎么选、SLF4J、@Slf4j、TraceId/MDC、@OperateLog、日志脱敏、logback 配置」，或提到日志规范、日志分级、链路追踪时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# Java 日志规范（SLF4J 门面 + 五级分级）

> 团队 base 库日志基建类名：`@OperateLog`、`@AuditLog`、`OperateLogAspect`、`TraceIdFilter`、`AuditLogDispatcher`、`MdcTaskDecorator`、`LogDesensitizer`。其他项目 agent 运行时 Grep 现有基建，按等价类替换，不假设存在某个类。

> 关联：命名与注释见 `java:java-coding-style`，响应侧脱敏与字段加密见 `java:java-sensitive-data`，异常抛出与两层错误响应见 `java:java-error-handling`。

## 一、门面与依赖：只用 SLF4J

- 一律用 `@Slf4j` 注入 `log`，或 `LoggerFactory.getLogger(...)` 拿 `org.slf4j.Logger`。
- 禁直接 import 日志实现类：`ch.qos.logback.*`、`org.apache.logging.log4j.*`。
- 不另引日志库：`spring-boot-starter-logging` 已带 slf4j-api 加 logback，日志基建经 starter-aop 引入。
- 禁在业务模块 pom 显式加 `logback-classic`、`log4j-slf4j-impl`、`slf4j-simple` 等冲突依赖。

## 二、日志分级：ERROR / WARN / INFO

DEBUG、TRACE 生产关闭，仅本地或排障经 `logging.level.<包>=DEBUG` 临时开启，用完即收。

写日志前按四步判定：

1. 归类场景：系统故障、降级恢复、业务节点、调试细节。
2. 查「分级速查表」定级。
3. 有 Throwable 就作为最后一个参数传入，SLF4J 自动打堆栈。
4. 入参出参走 `@OperateLog` 自动脱敏，不手写。

分不清 INFO 与 WARN 时：需关注的降级或可恢复异常 → WARN；纯业务或生命周期节点且无异常 → INFO。影响可用性且无法恢复 → ERROR（见下）。

### ERROR：系统级故障，需人工介入

- 系统级故障：影响可用性、数据一致性，或无法继续运行，且不捕获或捕获后无法恢复。
- 必带堆栈：`log.error(msg, e)`，最后一个参数传 Throwable，SLF4J 自动打堆栈。
- 禁把 `e` 拼进 msg，也不要把异常转成字符串再拼。
- 禁记业务校验失败、用户输入错误、可预期业务分支。
- 用户输入或参数非法记 INFO，业务规则拒绝（BizException）记 WARN。

### WARN：可恢复的异常、降级、意料外的边界

- 系统仍可用，但出现需关注、已自动降级或兜底处理的情况。
- 堆栈可选：首次或原因不明时带 `e`。
- 已知高频降级（缓存未命中回源）只记消息，避免堆栈刷屏。
- MQ 消费者解析、校验失败跳过该条记 WARN，禁抛业务异常触发重试加死信。
- 单条 / 局部不可恢复但系统整体可用 → WARN，防漏告警。
- 系统级不可恢复 → ERROR。

### INFO：关键业务节点与生命周期，生产主级别

- 只记请求、任务、状态变更的关键节点。
- 不带堆栈，消息自包含：谁、做了什么、关键标识。
- 禁记逐条循环细节、方法内中间状态，归 DEBUG。
- 禁堆参数全文，大对象用 `@OperateLog` 的 `ignoreResult` 或脱敏。

## 三、分级速查表（场景 → 级别）

| 场景 | 级别 | 要点 |
| --- | --- | --- |
| DB、Redis、MQ 连接失败，外部服务不可达 | ERROR | 带堆栈 |
| RuntimeException、系统异常兜底 | ERROR | 带堆栈 |
| 启动失败、Bean 装配失败 | ERROR | 带堆栈 |
| 用户输入非法、参数校验失败 | INFO | 配合响应体 code |
| 业务规则拒绝（状态机非法转移、前置条件不满足） | WARN | 配合响应体 code |
| 缓存未命中回源、重试成功 | WARN | 堆栈按频次取舍 |
| 限流触发、降级兜底、过滤器链异常 | WARN | 消息即可 |
| 审计队列满丢弃、异步任务拒绝 | WARN | 记丢弃计数 |
| 接口入口出口摘要、状态流转 | INFO | 自包含 |
| 生命周期事件（启动、就绪、关闭）、异步任务结果 | INFO | 自包含 |
| 定时任务启动、完成摘要 | INFO | 耗时、处理量 |
| 中间计算、分支命中、SQL 参数、第三方明细 | DEBUG | isDebugEnabled 守卫 |
| MDC 读写、单循环逐条、底层探针 | TRACE | 仅排障 |
| 入参、出参、耗时 | INFO | 经 `@OperateLog`，自动脱敏 |

业务信息至少 INFO 或 DEBUG，禁落 TRACE。

## 四、占位符与异常打印

- 用 `{}` 占位符传参，禁字符串拼接。

### 异常作为最后一个参数

- 正例：`log.error("保存失败: code={}", code, e);`，`e` 是 Throwable，自动打堆栈。
- 反例：`log.error("保存失败: " + e.getMessage());`，丢堆栈。
- 反例：`log.error("失败", e.getMessage());`，getMessage 是 String，打不出堆栈。
- 反例：`log.error("保存失败: " + e);`，依赖隐式 toString，与占位符混用易歧义。

### 禁 printStackTrace 与 System.out

- 反例：`e.printStackTrace()`、`System.out`、`System.err`。
- 这类输出不走日志框架，无 traceId、无级别、不落文件、无法聚合。
- 正例：`log.error("xxx 失败", e)`。

### 级别守卫（高频路径）

- 循环内、高频调用路径的 DEBUG、TRACE 必须先判级别启用：

```java
if (log.isDebugEnabled()) {
    log.debug("处理第 {} 条: {}", i, item);
}
```

- 低频路径无需守卫。
- 守卫防参数本身昂贵：深序列化、大集合 toString。

## 五、TraceId 链路：用 MDC，不手拼

- TraceId 自动注入：请求入口把 traceId 写入 MDC（`TraceIdFilter` 这类 Servlet Filter）。
- logback pattern 用 `[%X{traceId}]` 自动带出。
- 禁在日志消息里手拼 traceId，它已在行首。
- 跨服务透传：Feign 调用经拦截器透传 `X-Trace-Id`。
- 异步线程经 `MdcTaskDecorator` 透传 MDC。
- 手起线程池、异步任务必须用装饰器，否则子线程日志丢 traceId。
- MDC 用完即清：自定义写入 MDC 的代码在 finally 清理，防 Tomcat 线程池复用污染，ThreadLocal 泄漏同理。
- 禁业务代码手写 `MDC.put("traceId", xxx)` 生成或覆盖 traceId，生成与回收归 Filter、TraceUtil 收口。

## 六、AOP 日志优先用注解

入参、出参、耗时的打印优先用注解让切面自动打，不在每个方法手写「开始 / 结束 / 耗时」。

### `@OperateLog`（排查向：入参、出参、耗时）

- 标在 Controller 或核心 Service 方法上，切面自动打印。
- 成功 INFO（args、result、cost），异常 ERROR 带堆栈。
- 入参出参经 `LogDesensitizer` 脱敏。
- 敏感入参用 `ignoreArgs` 排除，大响应用 `ignoreResult` 关闭出参打印：

```java
@OperateLog(value = "重置密码", ignoreArgs = {"oldPassword", "newPassword"})
public ApiResult<Void> resetPassword(ResetPasswordRequest request) { ... }
```

- 禁在已标 `@OperateLog` 的方法里再手写「开始、结束、耗时」日志。

### `@AuditLog`（留痕向：谁、何时、对什么、做了什么）

- 偏审计查询：操作人、模块、动作、IP、时间。
- 异步投递本地队列或 MQ，与 `@OperateLog` 互补不互斥。
- 关键写操作（创建、删除、禁用、权限变更）叠 `@AuditLog`。
- 查询接口不标。

### 何时仍需手写

- 注解覆盖不到的：方法内分支逻辑、循环体、降级兜底、第三方调用中间态。
- 手写时遵循上文全部分级与打印规则。

## 七、脱敏：敏感信息不进日志

- 日志脱敏由项目脱敏基建 `LogDesensitizer` 完成：字段名匹配加正则匹配。
- `@OperateLog`、`@AuditLog` 自动调用脱敏。
- 手写日志的敏感信息禁明文：密码、token、身份证号、手机号、银行卡号。
- 三种处理：不记、走脱敏基建、只记掩码（`phone=138****1234`）。
- 禁把整个 Request、Response 实体 `toString()` 进日志，易夹带敏感字段。
- 改用 `@OperateLog`（已脱敏），或只记关键字段。

## 八、各层日志职责（DDD 分层）

| 层 | 记什么 | 级别偏好 |
| --- | --- | --- |
| web（Controller、Filter、Interceptor） | 入口摘要、鉴权失败、绑定异常、`@OperateLog` | INFO、WARN |
| biz（Service 编排） | 流程关键节点、跨域调用决策、规则不满足、降级兜底 | INFO、WARN |
| domain（领域服务、校验） | 领域规则中间态、状态机流转 | INFO、DEBUG |
| infra（Repository、外部 client） | SQL 异常、外部调用失败、重试超时、调用明细 | ERROR、WARN、DEBUG |

- web 层不手写耗时日志，用 `@OperateLog`。
- infra 层外部调用失败记 ERROR 带堆栈。
- 500 类响应不向客户端泄露堆栈，详情仅写日志。
- domain 层少记日志：领域逻辑应纯净，日志主要在 biz、infra 边界。

## 九、特殊场景与生产配置

特殊场景级别分配：

| 场景 | 级别 | 要点 |
| --- | --- | --- |
| MQ 消费成功 | INFO | topic、tag、处理量 |
| MQ 不可恢复 | ERROR | 带堆栈 |
| 定时任务启动 / 完成 | INFO | 处理量、耗时 |
| 定时任务单条失败 | WARN | 带 id |
| 定时任务整体失败 | ERROR | 带堆栈 |
| 循环内逐条 | DEBUG | isDebugEnabled 守卫 |
| 循环外汇总 | INFO | 处理量 |
| 批量失败项 | WARN | 带索引 |
| 第三方调用前 | DEBUG | 脱敏 |
| 第三方调用失败 | ERROR | 加耗时 |
| 第三方超时 | WARN | 区分连接、读超时 |

生产配置约定：

- root 用 INFO。
- 第三方噪音压低到 WARN：`org.springframework`、`org.hibernate`、`com.zaxxer.hikari`。
- 本项目包按需：本地、排障把项目根包开 DEBUG，生产收回 INFO。
- pattern 必含 `[%X{traceId}]`，否则 TraceId 写入 MDC 也带不出。
- 高并发服务用 `AsyncAppender` 包 FILE，控制台保持同步，排障直连看。
- 滚动按天加按大小（如 100MB），`maxHistory` 30 天，`totalSizeCap` 防磁盘打爆。
- 禁生产只用 CONSOLE 不落文件，容器重启日志丢，无法聚合。
