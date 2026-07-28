---
name: java-coding-method
description: Java 后端编码方法论：DDD 四层(web/biz/domain/infra)落地、分批编码 + Gate1-3 验证、base 依赖处理、踩坑返工流程。当后端 Java 编码需要方法论指引时使用；规则细节读项目本地 .claude/rules/java-*.md。
---

# java-coding-method —— Java 后端编码方法论

本 skill 只给**方法论与流程**，规则细节（命名/注释/校验/日志/错误响应）读项目本地 `.claude/rules/java-*.md`，不在此复制。

## 一、DDD 四层落地

后端按 web / biz / domain / infra 四层组织，依赖单向：web → biz → domain → infra。

| 层 | 职责 | 禁止 |
| --- | --- | --- |
| **web** | Controller、入参校验、响应组装 | 业务逻辑 |
| **biz** | 业务编排、调用 domain 服务、事务边界 | 直接碰 infra |
| **domain** | 领域服务、业务规则、Repository 接口 | 依赖 web |
| **infra** | Repository 实现、外部调用、DB | 业务规则 |

## 二、分批编码 + Gate

每批改完跑 Gate，绿了再下一批：

1. **Gate1 编译**：`mvn compile`（或项目对应命令）通过
2. **Gate2 风险打分**：若项目有 code-review-graph MCP，`detect_changes` 给改动风险打分；否则人工审 diff 自评
3. **Gate3 单测**：相关单测通过

任一 Gate 红即返工，不攒着。

## 三、base 依赖处理（项目若有 nexusops-base）

- base 改动先 `mvn install -DskipTests` 再编译下游，否则下游拿到旧 jar
- base 版本号变更按项目 `versioning.md` 规范
- 不改 base 只消费时，确认本地 .m2 有对应版本

## 四、踩坑返工

编码中对照 `.claude/rules/known-bad-patterns.md` 后端 section 逐条避坑：
- `javax` → `jakarta`（Spring Boot 3）
- 禁 `saveOrUpdate`、禁 MyBatis-Plus 清空字段 lambdaUpdate
- 业务枚举用 code+label、Snowflake 序列化 String
- MQ 消费者禁抛业务异常
- 权限码枚举非裸字面量
- optional 依赖不传递（需显式引入）

命中即记、即修。

## 五、提交规范

遵循项目 `CLAUDE.md`（若有）：
- commit message 中文 + conventional-commits
- 禁 AI 署名 trailer
- 子仓库操作 `git -C <repo>`
- `/** */` 多行注释，禁单行

## 何时读规则文件

本 skill 只给编码流程。具体规范查同插件的其他 skill + reference + 项目本地 rules：

- **命名/注释**（通用）：查本 skill 的 `references/java-code-style.md`（命名约定、注释规范，跨项目适用）。
- **校验**（通用）：查同插件的 `java-validation` skill（jakarta validation 用法、注解优先、null 放行、@EnumValue 防御、分组校验、禁手写防御性校验）。
- **日志**（通用）：查同插件的 `java-logging` skill（SLF4J 门面、五级分级、占位符、TraceId 走 MDC、操作日志注解、脱敏）。
- **错误响应**（项目专属）：读项目本地 `.claude/rules/java-error-response-convention.md`（若有，先确认存在再读，缺失跳过不凭记忆——依赖项目响应包装类/全局异常处理器，各项目不同）。

不凭记忆，以规则原文为准。
