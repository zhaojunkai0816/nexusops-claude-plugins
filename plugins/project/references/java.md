---
name: java
description: 后端 Java 项目初始化标准：Java 25 + Boot 3.5 + MyBatis-Plus + MapStruct + PostgreSQL + Flyway + Knife4j 版本基线、必配/按需依赖清单、DDD 五模块骨架、Flyway 迁移结构。
---

# 后端 Java 初始化标准

> project:new 的后端部件 reference。只定**栈与版本与骨架**；分层职责/包结构白名单查 `java:ddd-code-style`（搭模块按其 minimal-example 对齐**包结构与目录**，不落其 task 示例业务代码——初始化禁业务代码），编码规范查 `java:java-coding-style`。
> **版本基线必须经 AskUserQuestion 向用户确认后才开始编码/落盘**（推荐按本文件基线，备选记录偏离项）。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Java | **25** | LTS（Boot 3.5.x 支持 17–25） |
| Spring Boot | **3.5.16**（starter-parent） | Boot 3 最新稳定补丁。管住 jackson/validation/lombok/commons-lang3/micrometer 等常用版本，子项不另钉 |
| MyBatis-Plus | **3.5.18** | `mybatis-plus-spring-boot3-starter` + `mybatis-plus-jsqlparser` 连引 |
| MapStruct | **1.6.x**（钉版） | Boot BOM 不管理；`mapstruct` + `mapstruct-processor` 连引 |
| Flyway | **11.20.x**（钉版） | Boot BOM 不管理；11 按 DB 拆模块，PG 必连引 `flyway-database-postgresql` |
| PostgreSQL 驱动 | Boot BOM 管 | `org.postgresql:postgresql` |
| Knife4j | **4.5.0**（钉版） | Boot BOM 不管理；`knife4j-openapi3-jakarta-spring-boot-starter` |
| Swagger Annotations | **2.2.19**（钉版） | `io.swagger.core.v3:swagger-annotations`；与 knife4j 兼容性对齐，独立钉版不随 BOM 漂 |
| JaCoCo | **0.8.13** | 覆盖率采集，用法查 `jacoco:jacoco` |
| Checkstyle | **14.4.0**（钉版） | 注释门引擎；配套 `maven-checkstyle-plugin` **3.6.0** |
| maven-checkstyle-plugin | **3.6.0** | 绑 `validate` 阶段，`failOnViolation=true` |

**Java 25 特性口径**：语言特性全开——record / sealed / text block（17 起）+ 21 的 switch 模式匹配 / record patterns / `SequencedCollection` + 25 正式定稿的 compact source files & instance main、flexible constructor bodies、scoped values、module import declarations；虚拟线程按需开（Boot 配 `spring.threads.virtual.enabled=true`，IO 密集服务收益大，注意 synchronized 长持锁块会 pin 平台载体的老坑——字节数组缓冲/文件 IO 段优先挪出 synchronized）。**preview 特性禁进生产**（如 string templates——21 时是预览、后续版本已回撤，未定稿的 API 会随 JDK 升级破坏编译）。

## 二、必配依赖

```xml
<properties>
    <java.version>25</java.version>
    <mybatis-plus.version>3.5.18</mybatis-plus.version>
    <mapstruct.version>1.6.3</mapstruct.version>
    <flyway.version>11.20.3</flyway.version>
    <knife4j.version>4.5.0</knife4j.version>
    <swagger-annotations.version>2.2.19</swagger-annotations.version>
</properties>
```

- **根 pom**：`lombok`（provided）+ `spring-boot-starter-test`（test）+ `spring-boot-configuration-processor`（optional，写 `@ConfigurationProperties` 的模块用）。
- **web 模块**：`spring-boot-starter-web` + `spring-boot-starter-validation` + `spring-boot-starter-json` + `spring-boot-starter-aop`（切面底座）+ `spring-boot-starter-actuator`（health 探活）+ `micrometer-registry-prometheus`（指标暴露，BOM 管版本）；接口文档 `knife4j-openapi3-jakarta-spring-boot-starter` + `swagger-annotations`（Vo 打 `@Schema`，注解纪律查 `java:java-api-doc`）。
- **common 模块**：`commons-lang3`（BOM 管版本）。
- **infra 模块**：MyBatis-Plus 两件套 + PG 驱动 + Flyway 两件套（迁移脚本在 infra classpath）。
- **domain 模块**：零框架依赖（纯接口/实体/枚举/dto）。
- **MapStruct**：用到对象转换的模块引 `mapstruct` + `mapstruct-processor`（processor 置 provided；与 Lombok 共存时按 mapstruct 官方 binding 配置，查 `java:mapstruct`）。
- **单测**：`h2`（test，PG 兼容模式跑 repo 层测试）；写法查 `java:junit`。

## 三、注释门（必配，构建期强制）

- 根目录落 `checkstyle-comments.xml` + `checkstyle-suppressions.xml`：从 `java:java-coding-style` 的 `references/` **原样拷贝**（同目录两件），禁现场改规则；C1–C10 条文、测试分级豁免与 S1–S7 语义项见同 skill 的 `references/java-comment-standard.md`。配置是插件基线拷贝件——基线更新（如注释门已去掉 `@author` / `@date`）后用现行两件覆盖旧文件；存量旧注释不强制批量删，随重构自然淘汰。
- 根 pom 绑 `maven-checkstyle-plugin` 3.6.0 到 `validate` 阶段：`configLocation` 指根配置、`includeTestSourceDirectory=true`、`failOnViolation=true`、`violationSeverity=warning`；完整 pom 片段照 `java:java-coding-style` 的 `references/java-comment-standard.md` 四、接入。
- 通过标准：`mvn validate` / `mvn compile` 注释门零违规（测试源码分级豁免——豁免仪式项，保留类级说明与格式纪律）；违规即构建红，禁 `-Dcheckstyle.skip` 绕过。

## 四、按需依赖（用到才引）
> 只列公共开源依赖，团队自研 base 模块不在本标准。用到才引、用到才进 properties，禁全量预铺。钉版为团队验证过的口径（与团队 base 库版本口径对齐）。

| 能力 | 依赖 | 钉版 | 备注 |
| --- | --- | --- | --- |
| Redis 缓存 | `spring-boot-starter-data-redis` | BOM 管 | 用法查 `java:redis-cache` |
| 认证 | `spring-boot-starter-security` + `jjwt-api` + `java-jwt` | 0.12.6 / 4.5.0 | 两套 JWT 并存：jjwt 新链路、java-jwt 存量校验 |
| SSO | `spring-security-oauth2-client` + `spring-security-oauth2-jose` | Security BOM 管 | OAuth2 登录与 JWT 校验 |
| 服务间调用 | `spring-cloud-starter-openfeign` + `spring-cloud-dependencies`（BOM import） | 2025.0.3 | Boot 3.5.x → 2025.0.x |
| MQ | `rocketmq-spring-boot-starter` | 2.3.6 | 生产 `RocketMQTemplate` / 消费 `@RocketMQMessageListener` |
| 分布式锁/幂等 | `redisson`（裸库非 starter）+ `spring-boot-starter-aop` | 3.52.0 | 裸库避免 Boot 版本耦合；可重入锁 + 看门狗续期 |
| 限流/熔断 | `bucket4j-core` + `resilience4j-circuitbreaker`（配 aop） | 8.10.1 / 2.3.0 | 单机令牌桶 + 状态机熔断 |
| 国密加密 | `bcprov-jdk18on` | 1.80 | SM4-GCM 等国密算法底层 |
| 文件存储 | `x-file-storage-spring` + `commons-pool2` | 2.3.0 / BOM 管 | local 起步，云 SDK optional 不拽入 |
| Excel 导入导出 | `easyexcel` | 4.0.3 | 读写 Excel |

## 五、模块骨架（DDD 五模块）

```
<app>-backend/
├── pom.xml                 parent（packaging pom）
├── <app>-common/           BizException / ErrorCode / PageResult（多层消费横切，第一天就建）
├── <app>-domain/           零兄弟依赖（可依赖 common）
├── <app>-infrastructure/   依赖 domain + common
├── <app>-biz/              依赖 domain + common
└── <app>-web/              依赖 biz + domain + infrastructure（启动模块）
```

模块内包结构与 pom 依赖方向（**infra → domain**，不是 domain → infra）查 `java:ddd-code-style`。

## 六、数据库迁移

- **PostgreSQL**；Flyway 脚本在 `<app>-infra/src/main/resources/db/migration/`，初始化只落基础设施基线 `V1__init_schema.sql`（扩展/公共 schema，**不建业务表**）；业务表由需求开发期新增 `V<n+1>`，不预置业务种子。
- 迁移只增不改：已合入的 `V<n>` 禁修改，变更新增 `V<n+1>`。

## Checklist

- [ ] Boot starter-parent 3.5.16，版本集中根 pom properties。
- [ ] 五模块齐（common 第一天建），pom 依赖方向 infra→domain 无环。
- [ ] MyBatis-Plus 两件套 / MapStruct 两件套 / PG 驱动 / Flyway 两件套 / Knife4j+Swagger Annotations 齐。
- [ ] 注释门齐：根 `checkstyle-comments.xml` + `checkstyle-suppressions.xml` 原样拷贝 + pom 绑 `validate`（`failOnViolation=true`、`includeTestSourceDirectory=true`），`mvn validate` 零违规。
- [ ] web 模块 starter-web/validation/json/aop/actuator + prometheus 指标 + health 探活。
- [ ] 按需依赖不预铺：表内项用到才引、才进 properties。
- [ ] db/migration 起步 V1 基础设施基线（无业务表、无业务种子）。
- [ ] `mvn compile` 过 + 启动 health 200。
