---
name: java-logging
description: "Java 日志规范。SLF4J 门面 + Logback、五级分级、占位符、异常打印、TraceId MDC、操作日志注解、脱敏。当用户要「打日志、日志级别怎么选、SLF4J、@Slf4j、TraceId/MDC、@OperateLog、日志脱敏、logback 配置」，或提到日志规范、日志分级、链路追踪时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# Java 日志规范（SLF4J 门面 + 五级分级）

> 基建类名约定：`@OperateLog`、`@AuditLog`、`OperateLogAspect`、`TraceIdFilter`、`AuditLogDispatcher`、`MdcTaskDecorator`、`LogDesensitizer` 等为团队 base 库日志基建的注解与类名。
> 其他项目按等价基建替换：agent 运行时 Grep 项目现有日志基建确认，不假设项目有某个类。

> 关联：
>
> - 命名、注释见 `java:java-coding-style` 的 references/java-code-style
> - 异常怎么抛、错误响应两层机制见 `java:java-error-handling`（全局异常处理器现状 Grep `@RestControllerAdvice`）
> - 响应侧数据脱敏与字段加密见 `java:java-sensitive-data`（与本 skill 日志脱敏互补）

## 一、门面与依赖：只用 SLF4J，不碰实现

- 一律 `@Slf4j` 注入 `log`，或 `LoggerFactory.getLogger(...)` 拿 org.slf4j.Logger。
- 禁直接 import 日志实现类：`ch.qos.logback.*`、`org.apache.logging.log4j.*`。
- 日志库不另引：`spring-boot-starter-logging` 已传递 slf4j-api 加 logback。
- 日志基建经 starter-aop 引入。
- 禁在业务模块 pom 显式加 `logback-classic`、`log4j-slf4j-impl`、`slf4j-simple` 等冲突依赖。

## 二、日志分级：ERROR / WARN / INFO

生产环境 root 默认 INFO；DEBUG、TRACE 仅本地与排障临时开启，用完即收。

### ERROR：系统级故障，需人工介入

- 影响业务可用性、数据一致性，或系统无法继续运行，不捕获或捕获后无法恢复。
- 必带堆栈：`log.error(msg, e)`，最后一个参数是 Throwable，SLF4J 自动打印堆栈。
  - 不要把 `e` 拼进 msg。
- 禁用 ERROR 记业务校验失败、用户输入错误、可预期业务分支。
- 用户输入与参数非法记 INFO 加响应体 code。
- 业务规则拒绝（BizException）记 WARN。

### WARN：可恢复的异常、降级、意料外的边界

- 系统仍可用，但出现了需要关注、已自动降级或兜底处理的情况。
- 堆栈可选：首次出现或原因不明时带 `e`。
  - 已知且高频的降级（缓存未命中回源）只记消息，避免堆栈刷屏。
- MQ 消费者解析、校验失败跳过该条记 WARN，禁抛业务异常触发重试加死信。
- 可恢复的降级记 WARN，不可恢复的故障也记 WARN 防漏告警，两者都不记 ERROR。

### INFO：关键业务节点与生命周期，生产主级别

- 只记请求、任务、状态变更的关键节点。
- 不带堆栈，消息自包含（谁、做了什么、关键标识）。
- 禁用 INFO 记逐条循环细节、方法内每步中间状态：归 DEBUG。
- 禁 INFO 消息堆参数全文：大对象用 `@OperateLog` 的 `ignoreResult`，或脱敏。

## 三、日志分级：DEBUG / TRACE

### DEBUG：调试细节与中间状态

- 排查问题时才需要：中间计算结果、分支命中、SQL 与参数、第三方交互明细。
- 生产关闭。
- 本地排障或临时定位线上问题经 `logging.level.<包>=DEBUG` 开启。
- 循环内或高频路径的 DEBUG 必须用 `log.isDebugEnabled()` 守卫（见第五节）。

### TRACE：最细粒度，逐条循环

- 比 DEBUG 更细：MDC 操作、单循环体内逐条、极底层探针。
- 生产关闭，极少使用，仅定位疑难问题临时开启。
- 禁用 TRACE 记业务信息：业务信息至少 INFO 或 DEBUG。

## 四、分级速查表（场景 → 级别）

| 场景 | 级别 | 要点 |
| --- | --- | --- |
| DB、Redis、MQ 连接失败；外部服务不可达 | ERROR | 带堆栈 |
| RuntimeException、系统异常兜底 | ERROR | 带堆栈 |
| 启动失败、Bean 装配失败 | ERROR | 带堆栈 |
| 用户输入非法、参数校验失败 | INFO | 配合响应体 code，不记 ERROR、WARN |
| 业务规则拒绝（状态机非法转移、前置条件不满足） | WARN | 预期内失败，配合响应体 code |
| 缓存未命中回源、重试成功 | WARN | 堆栈视频次 |
| 限流触发、降级兜底、过滤器链异常 | WARN | 消息即可 |
| 审计队列满丢弃、异步任务拒绝 | WARN | 记丢弃计数 |
| 接口入口出口摘要、状态流转 | INFO | 自包含 |
| 生命周期事件（启动、就绪、关闭）、异步任务结果 | INFO | 自包含 |
| 定时任务启动、完成摘要 | INFO | 记耗时与处理量 |
| 请求处理流程、分支命中 | DEBUG | isDebugEnabled 守卫 |
| MDC 读写、单循环逐条 | TRACE | 仅排障 |
| 入参、出参、耗时打印 | INFO | 经 `@OperateLog`，自动脱敏，不手写 |

## 五、占位符与异常打印（硬约束）

### 占位符，禁字符串拼接

- 正例：`log.info("创建工作空间: code={}, name={}", code, name);`
- 反例：`log.info("创建工作空间: code=" + code + ", name=" + name);`

### 异常对象作为最后一个参数

- 正例：`log.error("保存工作空间失败: code={}", code, e);`，`e` 是 Throwable，自动打堆栈。
- 反例：`log.error("保存工作空间失败: " + e.getMessage());`，丢堆栈。
- 反例：`log.error("保存失败: " + e);`，依赖隐式 toString，与占位符混用易歧义。
- 反例：`log.error("失败", e.getMessage());`，getMessage 是 String 不是 Throwable，打不出堆栈。

### 禁 printStackTrace 与 System.out

- 反例：`e.printStackTrace()`、`System.out`、`System.err`。
  - stderr 不走日志框架，无 traceId、无级别、不落文件、无法聚合。
- 正例：`log.error("xxx 失败", e)`。

### 禁用级别守卫（高频路径）

- 循环内、高频调用路径的 DEBUG、TRACE 必须先判定级别启用：

```java
if (log.isDebugEnabled()) {
    log.debug("处理第 {} 条: {}", i, item);
}
```

- 低频路径无需守卫。
- 守卫防的是「参数本身昂贵」：深序列化、大集合 toString。

## 六、TraceId 链路：用 MDC，不手拼

- TraceId 自动注入：项目在请求入口把 traceId 写入 MDC（`TraceIdFilter` 这类 Servlet Filter）。
  - logback pattern 用 `[%X{traceId}]` 自动带出。
  - 不要在日志消息里手拼 traceId，它已在行首。
- 跨服务透传：Feign 调用经拦截器透传 `X-Trace-Id`。
- 异步线程经 `MdcTaskDecorator` 透传 MDC。
  - 手起线程池、异步任务时，必须用 MDC 透传装饰器装饰，否则子线程日志丢 traceId。
- MDC 用完即清：任何自定义写入 MDC 的代码都要在 finally 清理。
  - 防 Tomcat 线程池复用污染，ThreadLocal 泄漏同理。
- 禁业务代码手写 `MDC.put("traceId", xxx)` 生成或覆盖 traceId：生成与回收归 Filter、TraceUtil 收口。

## 七、AOP 日志优先用注解，少手写

入参、出参、耗时的打印优先用注解让切面自动打，不在每个方法手写「开始 / 结束 / 耗时」。

### `@OperateLog`（排查向：入参、出参、耗时）

- 标在 Controller 或核心 Service 方法上，切面自动打印。
  - 成功 INFO（args、result、cost），异常 ERROR 带堆栈。
  - 入参出参经 `LogDesensitizer` 脱敏。
- 敏感入参用 `ignoreArgs` 排除（密码等），大响应用 `ignoreResult` 关闭出参打印：

```java
@OperateLog(value = "重置密码", ignoreArgs = {"oldPassword", "newPassword"})
public ApiResult<Void> resetPassword(ResetPasswordRequest request) { ... }
```

- 禁在已标 `@OperateLog` 的方法里再手写「开始、结束、耗时」日志：重复。

### `@AuditLog`（留痕向：谁、何时、对什么、做了什么）

- 偏审计查询：操作人、模块、动作、IP、时间，异步投递本地队列或 MQ，与 `@OperateLog` 互补不互斥。
- 关键写操作（创建、删除、禁用、权限变更）叠 `@AuditLog`。
- 查询接口不标。

### 何时仍需手写日志

- 注解覆盖不到的：方法内分支逻辑、循环体、降级兜底、第三方调用中间态。
- 手写时遵循第二至第五节规则。

## 八、脱敏：敏感信息不进日志

- 日志脱敏由项目脱敏基建（`LogDesensitizer`）经字段名匹配加正则匹配完成，`@OperateLog`、`@AuditLog` 自动调用。
- 手写日志的敏感信息禁明文：密码、token、身份证号、手机号、银行卡号。
  - 要么不记，要么走脱敏基建，要么只记掩码（`phone=138****1234`）。
- 禁把整个 Request、Response 实体 `toString()` 进日志：易夹带敏感字段。
  - 用 `@OperateLog`（已脱敏），或只记关键字段。

## 九、各层日志职责（DDD 分层）

| 层 | 记什么 | 级别偏好 |
| --- | --- | --- |
| web（Controller、Filter、Interceptor） | 接口入口摘要、鉴权失败、参数绑定异常、`@OperateLog` | INFO、WARN |
| biz（Service 编排） | 业务流程关键节点、跨域调用决策、规则不满足、降级兜底 | INFO、WARN |
| domain（领域服务、校验） | 领域规则判定中间态、状态机流转 | INFO、DEBUG |
| infra（Repository、外部 client） | SQL 异常、外部调用失败、重试超时、调用明细 | ERROR、WARN、DEBUG |

- web 层不手写耗时日志：用 `@OperateLog`。
- infra 层外部调用失败记 ERROR 带堆栈。
- 500 类响应不向客户端泄露堆栈，详情仅写日志。
- domain 层少记日志：领域逻辑应纯净，日志主要在 biz、infra 边界。

## 十、特殊场景与生产配置

特殊场景的级别分配：

| 场景 | 分配 |
| --- | --- |
| MQ 消费成功 | INFO 摘要（topic、tag、处理量）；不可恢复（DB 不可用）记 ERROR |
| 定时任务 | 启动、完成 INFO（处理量、耗时）；单条失败 WARN 带 id；整体失败 ERROR 带堆栈 |
| 循环批量 | 循环内 DEBUG 加守卫；循环外汇总 INFO；失败项 WARN 带索引 |
| 第三方调用 | 调用前 DEBUG（脱敏）；失败 ERROR 加耗时；超时 WARN 区分连接、读超时 |

生产配置约定：

- root 用 INFO。
- 第三方噪音压低：`org.springframework`、`org.hibernate`、`com.zaxxer.hikari` 到 WARN。
- 本项目包按需：本地、排障把项目根包开 DEBUG，生产收回 INFO。
- pattern 必含 `[%X{traceId}]`，否则 TraceId 写入 MDC 也带不出。
- 高并发服务用 `AsyncAppender` 包 FILE，控制台保持同步（排障直连看）。
- 滚动：按天加按大小（如 100MB），`maxHistory` 30 天，`totalSizeCap` 防磁盘打爆。
- 禁生产只用 CONSOLE 不落文件（容器重启日志丢，无法聚合）。

## Checklist（新增/改动日志时）

- [ ] 异步任务、手起线程池经 `MdcTaskDecorator` 透传 MDC，子线程不丢 traceId。
- [ ] MQ 消费者非法数据 try-catch 加 WARN 跳过，未抛业务异常。
- [ ] 敏感字段不明文进日志（脱敏基建或掩码）。
- [ ] 生产第三方噪音库级别压低，高并发服务日志异步落文件。
