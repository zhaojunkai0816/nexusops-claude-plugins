---
name: java-logging
description: Java 日志规范。SLF4J 门面 + Logback、五级分级（ERROR/WARN/INFO/DEBUG/TRACE）、占位符、异常打印、TraceId 走 MDC、操作日志注解、脱敏、各层职责。当用户要「打日志、日志级别怎么选、SLF4J、@Slf4j、TraceId/MDC、@OperateLog、日志脱敏、logback 配置」，或提到日志规范、日志分级、链路追踪时使用。 不要用于：普通业务代码审查、非日志相关性能优化、敏感字段脱敏体系（查 java:java-sensitive-data）、前端日志。
user-invocable: false
paths:
  - "**/*.java"
---

# Java 日志规范（SLF4J 门面 + 五级分级）

> 本规则是「必须 / 禁止」硬约束：日志门面、分级、占位符、异常打印、链路透传、脱敏、各层职责。
> **基建类名约定**：下文 `@OperateLog`/`@AuditLog`/`OperateLogAspect`/`TraceIdFilter`/`AuditLogDispatcher`/`MdcTaskDecorator`/`LogDesensitizer` 等为 nexusops 日志基建的注解/类名，其他项目按等价基建替换——agent 运行时 Grep 项目现有日志基建确认，不假设项目有某个类。
> 关联规则：命名/注释见 `java:java-coding-style` 的 references/java-code-style；异常怎么抛/错误响应两层机制见 `java:java-error-handling`（全局异常处理器现状 Grep `@RestControllerAdvice`）；响应侧数据脱敏与字段加密（与本 skill 日志脱敏互补）见 `java:java-sensitive-data`；通用 Java 踩坑见 java-coding-style 的 references/java-pitfalls。

## 一、门面与依赖：只用 SLF4J，不碰实现

- **门面**：一律 `import lombok.extern.slf4j.Slf4j;` + `@Slf4j` 注入 `log`，或 `import org.slf4j.Logger;` + `LoggerFactory.getLogger(...)`。**禁止**直接 `import` Logback / Log4j2 实现类（`ch.qos.logback.*`、`org.apache.logging.log4j.*`）。
- **为什么**：面向门面编程，日志实现可替换；直接耦合 Logback 类会在切换实现时全军覆没。
- **日志库不另引**：`spring-boot-starter-logging` 已传递 slf4j-api + logback；日志基建经 `starter-aop` 引入。**禁止**在业务模块 pom 显式加 `logback-classic`/`log4j-slf4j-impl`/`slf4j-simple` 等冲突依赖。

## 二、日志分级（核心：五级各司其职）

> 一句话总纲：**ERROR 看故障、WARN 看降级、INFO 看业务轨迹、DEBUG 看调试细节、TRACE 看逐条循环。**
> 生产环境 root 默认 **INFO**；DEBUG/TRACE 仅本地/排障临时开启，用完即收。

### ERROR —— 系统级故障，需人工介入

- **语义**：影响业务可用性、数据一致性，或系统无法继续正常运行的错误；不捕获或捕获后无法恢复。
- **必带堆栈**：`log.error(msg, e)`（最后一个参数是 `Throwable`，SLF4J 自动打印堆栈，**不要**把 `e` 拼进 msg）。
- **何时用**：数据库连接失败、外部依赖（Redis/MQ/Feign）不可达、`RuntimeException` 兜底、启动失败、`@OperateLog` 切面捕获的方法异常。
- **禁止**：用 ERROR 记录业务校验失败、用户输入错误、可预期的业务分支（这些是 WARN 或 INFO + 响应体 code）。

### WARN —— 可恢复的异常 / 降级 / 意料外的边界

- **语义**：系统仍可用，但出现了需要关注、已自动降级或兜底处理的异常情况。
- **可选堆栈**：首次出现或原因不明时带 `e`；已知且高频的降级（如缓存未命中回源）只记消息，避免堆栈刷屏。
- **何时用**：缓存击穿回源、重试成功、审计队列满丢弃记录、过滤器链异常、兜底默认值生效、限流触发。
- **禁止**：把可恢复降级记成 ERROR（制造告警噪音）；把不可恢复故障记成 WARN（漏告警）。

### INFO —— 关键业务节点与生命周期，生产主级别

- **语义**：刻画业务运行轨迹的高层信息——一个请求/任务/状态变更的关键节点，让人能从日志还原「系统做了什么」。
- **不带堆栈**；消息自包含（谁、做了什么、关键标识）。
- **何时用**：核心接口入口/出口摘要、状态机流转（启用/禁用/发布）、定时任务启动与完成摘要、`@OperateLog` 成功分支（含耗时）、生命周期事件（服务启动/就绪/关闭）、关键异步任务结果。
- **禁止**：INFO 记逐条循环细节、方法内每一步中间状态（归 DEBUG）；INFO 消息堆参数全文（大对象用 `@OperateLog` 的 `ignoreResult` 或脱敏）。

### DEBUG —— 调试细节与中间状态

- **语义**：排查问题时才需要的信息——中间计算结果、分支命中、SQL/参数、第三方交互明细。
- **生产关闭**；本地排障或临时定位线上问题经 `logging.level.<包>=DEBUG` 开启。
- **何时用**：请求处理流程、缓存命中/未命中细节、条件分支走向、关键变量取值。
- **性能**：循环内或高频路径的 DEBUG **必须**用 `log.isDebugEnabled()` 守卫，避免禁用级别时仍做字符串拼接/序列化（见第四节）。

### TRACE —— 最细粒度，逐条循环

- **语义**：比 DEBUG 更细——MDC 操作、单循环体内逐条、极底层探针。
- **生产关闭**；极少使用，仅定位疑难问题临时开启。
- **何时用**：框架内部动作（如 TraceId 写入/清理 MDC 这类）。
- **禁止**：用 TRACE 记业务信息（业务信息至少 INFO/DEBUG）。

## 三、分级速查表（场景 → 级别）

| 场景 | 级别 | 要点 |
| --- | --- | --- |
| DB/Redis/MQ 连接失败、外部服务不可达 | ERROR | 带堆栈 |
| `RuntimeException`/系统异常兜底 | ERROR | 带堆栈 |
| 启动失败、Bean 装配失败 | ERROR | 带堆栈 |
| 业务校验失败、用户输入非法 | INFO（配合响应体 code） | 不记 ERROR/WARN |
| 缓存未命中回源、重试成功 | WARN | 不带/带堆栈视频次 |
| 限流触发、降级兜底生效 | WARN | 消息即可 |
| 审计队列满丢弃、异步任务拒绝 | WARN | 记丢弃计数 |
| 接口入口/出口摘要、状态流转 | INFO | 自包含 |
| 定时任务启动/完成摘要 | INFO | 记耗时/处理量 |
| 请求处理流程、分支命中 | DEBUG | `isDebugEnabled` 守卫 |
| MDC 读写、单循环逐条 | TRACE | 仅排障 |
| 入参/出参/耗时打印 | INFO（经 `@OperateLog`） | 自动脱敏，不手写 |

## 四、占位符与异常打印（硬约束）

### 占位符，禁字符串拼接

- ✅ `log.info("创建工作空间: code={}, name={}", code, name);`（SLF4J `{}` 占位符）
- ❌ `log.info("创建工作空间: code=" + code + ", name=" + name);`
- **为什么**：拼接在日志禁用时（级别不够）仍先算出字符串、白做功；占位符只在级别启用时才求值参数。拼接大对象/序列化尤其浪费。

### 异常对象必须作为最后一个参数，不拼进消息

- ✅ `log.error("保存工作空间失败: code={}", code, e);`（`e` 是 `Throwable`，自动打堆栈）
- ❌ `log.error("保存工作空间失败: " + e.getMessage());`（丢堆栈）
- ❌ `log.error("保存失败: " + e);`（依赖隐式 toString，且与占位符混用易歧义）
- ❌ `log.error("失败", e.getMessage());`（`getMessage()` 是 String 不是 Throwable，打不出堆栈）

### 禁 printStackTrace / 禁 System.out

- ❌ `e.printStackTrace();` / `System.out.println(...)` / `System.err.println(...)`
- ✅ `log.error("xxx 失败", e);`
- **为什么**：`printStackTrace` 输出到 stderr 不走日志框架、无 traceId、无级别、不落文件、无法聚合。

### 禁用级别守卫（高频路径）

- 循环内、高频调用路径的 DEBUG/TRACE **必须**先 `isDebugEnabled()`/`isTraceEnabled()` 判定：
  ```java
  if (log.isDebugEnabled()) {
      log.debug("处理第 {} 条: {}", i, item);
  }
  ```
- 低频路径（如接口入口）无需守卫——SLF4J 占位符已避免拼接开销，守卫是防「参数本身昂贵」（如深序列化、大集合 toString）。

## 五、TraceId 链路：用 MDC，不手拼

- **TraceId 自动注入**：项目在请求入口把 traceId 写入 MDC（如 `TraceIdFilter` 这类 Servlet Filter），logback pattern 用 `[%X{traceId}]` 自动带出——**不要**在日志消息里手拼 `traceId`，它已在行首。
- **跨服务透传**：Feign 调用经拦截器透传 `X-Trace-Id`；异步线程经 `MdcTaskDecorator` 透传 MDC。**手起线程池/异步任务时，用 MDC 透传装饰器装饰，否则子线程日志丢 traceId。**
- **MDC 用完即清**：任何自定义写入 MDC 的代码都要在 `finally` 清理，防 Tomcat 线程池复用污染（ThreadLocal 泄漏同理——线程池复用致上一次请求上下文残留）。
- **禁止**业务代码手写 `MDC.put("traceId", xxx)` 生成/覆盖 traceId——生成与回收归 Filter/TraceUtil 收口。

## 六、AOP 日志优先用注解，少手写

> 入参/出参/耗时的打印是高频需求，**优先用注解让切面自动打**，不要在每个方法手写 `log.info("开始...")` + `log.info("结束，耗时 {}ms")`。

### `@OperateLog`（排查向：入参/出参/耗时）

- 标在 Controller 或核心 Service 方法上，切面自动打印：成功 INFO（`args`/`result`/`cost`），异常 ERROR（带堆栈），入参出参经 `LogDesensitizer` 脱敏。
- **敏感入参**用 `ignoreArgs` 排除（密码等），大响应用 `ignoreResult` 关闭出参打印：
  ```java
  @OperateLog(value = "重置密码", ignoreArgs = {"oldPassword", "newPassword"})
  public ApiResult<Void> resetPassword(ResetPasswordRequest request) { ... }
  ```
- **禁止**已标 `@OperateLog` 的方法里再手写「开始/结束/耗时」日志——重复。

### `@AuditLog`（留痕向：谁、何时、对什么、做了什么）

- 偏审计查询（操作人/模块/动作/IP/时间），异步投递本地队列或 MQ，与 `@OperateLog` 互补不互斥。
- 关键写操作（创建/删除/禁用/权限变更）叠 `@AuditLog`，查询接口不标。

### 何时仍需手写日志

- 注解覆盖不到的：方法内分支逻辑、循环体、降级兜底、第三方调用中间态——这些手写，按分级用。
- 手写时遵循第二至第四节规则。

## 七、脱敏：敏感信息不进日志

- **日志脱敏**由项目脱敏基建（如 `LogDesensitizer`）经字段名匹配 + 正则匹配完成，`@OperateLog`/`@AuditLog` 自动调用。
- **手写日志的敏感信息**：**禁止**直接打印明文密码、token、身份证号、手机号、银行卡号。要么不记、要么走脱敏基建、要么只记掩码（`phone=138****1234`）。
- **禁止**把整个 Request/Response 实体 `toString()` 进日志（易夹带敏感字段）——用 `@OperateLog` 它已脱敏，或只记关键字段。

## 八、各层日志职责（DDD 分层）

| 层 | 记什么 | 级别偏好 |
| --- | --- | --- |
| **web**（Controller/Filter/Interceptor） | 接口入口摘要、鉴权失败、参数绑定异常、`@OperateLog`/`@AuditLog` | INFO/WARN |
| **biz**（Service 编排） | 业务流程关键节点、跨域调用决策、业务规则不满足（INFO + 抛业务异常）、降级兜底（WARN） | INFO/WARN |
| **domain**（领域服务/校验） | 领域规则判定中间态、状态机流转 | INFO/DEBUG |
| **infra**（Repository/外部 client） | SQL 异常、外部调用失败（ERROR）、重试/超时（WARN）、调用明细（DEBUG） | ERROR/WARN/DEBUG |

- **web 层不手写耗时日志**：用 `@OperateLog`。
- **infra 层外部调用失败记 ERROR 带堆栈**，500 类响应不向客户端泄露堆栈（详情仅写日志）。
- **domain 层少记日志**：领域逻辑应纯净，日志主要在 biz/infra 边界。

> MQ 消费者 / 定时任务 / 循环 / 第三方调用 的日志细节，以及生产级别 / pattern / 异步滚动配置，见 [`references/logging-advanced.md`](references/logging-advanced.md)。

## 红线

- **禁止**直接耦合日志实现类（`ch.qos.logback.*` / `org.apache.logging.log4j.*`）——只用 SLF4J 门面。
- **禁止** `e.printStackTrace()` / `System.out` / `System.err`——走 `log.error(msg, e)`。
- **禁止**字符串拼接日志消息——用 `{}` 占位符。
- **禁止**把异常 `e` 拼进消息或只取 `e.getMessage()` 丢堆栈——`e` 作为最后参数传入。
- **禁止**用 ERROR 记业务校验失败/可预期分支——这些是 INFO（+响应体 code）或 WARN。
- **禁止** INFO 记逐条循环/方法内每一步中间态——归 DEBUG（高频路径 `isDebugEnabled` 守卫）。
- **禁止**明文打印密码/token/身份证/手机号/银行卡——脱敏或不记。
- **禁止**手起线程池/异步任务不经 MDC 透传装饰器——子线程丢 traceId。
- **禁止**已标 `@OperateLog` 的方法手写重复的「开始/结束/耗时」日志。
- **禁止**生产 root 开 DEBUG/TRACE。
- **禁止**业务代码手写 `MDC.put("traceId", ...)` 生成/覆盖 traceId——归 Filter/TraceUtil 收口。

## Checklist（新增/改动日志时）

- [ ] 用 `@Slf4j` 注入 `log` 或 SLF4J `LoggerFactory`，未直接 import Logback/Log4j2 实现类。
- [ ] 级别选对：故障 ERROR（带堆栈）、降级 WARN、业务轨迹 INFO、调试 DEBUG、逐条 TRACE。
- [ ] 业务校验失败/可预期分支未记成 ERROR。
- [ ] 用 `{}` 占位符，无字符串拼接；异常 `e` 作为最后参数，未拼进消息、未只取 `getMessage()`。
- [ ] 无 `e.printStackTrace()` / `System.out` / `System.err`。
- [ ] 循环/高频路径 DEBUG 用 `isDebugEnabled()` 守卫。
- [ ] traceId 走 MDC（pattern 含 `[%X{traceId}]`），未在消息手拼；自定义 MDC 写入有 `finally` 清理。
- [ ] 异步任务用 MDC 透传装饰器，子线程不丢 traceId。
- [ ] 入参/出参/耗时优先 `@OperateLog`（敏感用 `ignoreArgs`/`ignoreResult`），未手写重复日志。
- [ ] 关键写操作叠 `@AuditLog` 留痕。
- [ ] 敏感信息脱敏或不记，未 `toString()` 整个 Request/Response。
- [ ] logback pattern 含 `[%X{traceId}]`；生产 root INFO，第三方噪音压低。
- [ ] MQ 消费者非法数据 try-catch + WARN 跳过，未抛业务异常（详见 [`references/logging-advanced.md`](references/logging-advanced.md)）。
