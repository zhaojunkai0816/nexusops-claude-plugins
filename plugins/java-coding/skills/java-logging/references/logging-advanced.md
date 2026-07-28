# 日志进阶：特殊场景 + 生产配置

> java-logging skill 的进阶 reference：MQ 消费者 / 定时任务 / 循环 / 第三方调用 的日志处理，以及生产级别 / pattern / 异步滚动 配置。
> 基建类名（`@OperateLog`/`AuditLogDispatcher` 等）见 SKILL.md 顶部约定，按项目等价基建替换（agent 运行时 Grep 确认）。

## 一、特殊场景

### MQ 消费者：禁抛业务异常，记 WARN 跳过

- 消费者解析/校验失败 **try-catch 跳过 + 记 WARN**，合法项正常处理，**禁止**抛异常（触发 16 次重试 + 死信，单条非法拖垮整批）。
- 消费成功记 INFO 摘要（topic/tag/处理量）；消费异常但可跳过记 WARN；消费异常且不可恢复（如 DB 完全不可用）记 ERROR。

### 定时任务：记生命周期摘要

- 启动 INFO（任务名 + 触发条件）、完成 INFO（处理量 + 耗时）、单条失败 WARN（带 id 便于追溯）、整体失败 ERROR（带堆栈）。
- **禁止**循环内每条 INFO——用 DEBUG 或汇总 INFO。

### 循环内日志：汇总优先，逐条用 DEBUG 守卫

- 批量处理：循环内 DEBUG（`isDebugEnabled` 守卫）+ 循环外汇总 INFO（`处理完成: total={}, success={}, fail={}`）。
- 失败项可 WARN（带索引/id），但**禁止**成功项逐条 INFO。

### 第三方调用：边界记全

- 调用前 DEBUG（url/参数摘要，脱敏）、调用失败 WARN/ERROR（带堆栈 + 耗时）、超时单独记 WARN（区分连接超时 vs 读超时）。

## 二、生产配置约定

### 级别

- root **INFO**；第三方噪音压低：`org.springframework: WARN`、`org.hibernate: WARN`、`com.zaxxer.hikari: WARN`。
- 本项目包按需：本地/排障把项目根包开 `DEBUG`，生产收回 INFO。
- **禁止**生产 root 开 DEBUG/TRACE（日志量爆炸 + 敏感信息泄漏风险）。

### pattern（含 traceId）

- 复用项目日志基建的 logback 模板，模板形如：`%d{yyyy-MM-dd HH:mm:ss.SSS} [%thread] [%X{traceId}] %-5level %logger{36} - %msg%n`。
- **`[%X{traceId}]` 必须在 pattern 中**，否则 TraceId 写入 MDC 也带不出。

### 异步与滚动

- 高并发服务用 `AsyncAppender` 包 FILE，避免 IO 阻塞业务线程；控制台保持同步（排障直连看）。
- 滚动：按天 + 按大小（如 100MB），`maxHistory` 30 天，总容量上限（`totalSizeCap`）防磁盘打爆。
- **禁止**生产只用 CONSOLE 不落文件（容器重启日志丢、无法聚合）。
