---
name: java
description: 后端 Java 项目初始化标准：Java 17 + Boot 3.5 + MyBatis-Plus + MapStruct + PostgreSQL + Flyway 版本基线、必配依赖清单、DDD 五模块骨架、Flyway 迁移结构。
---

# 后端 Java 初始化标准

> project:new 的后端部件 reference。只定**栈与版本与骨架**；分层职责/包结构白名单/最小示例查 `java:ddd-code-style`（搭模块按其 minimal-example 逐包对齐），编码规范查 `java:java-coding-style`。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Java | **17** | LTS |
| Spring Boot | **3.5.x**（starter-parent） | 管住 jackson/validation/lombok 等常用版本，子项不另钉 |
| MyBatis-Plus | **3.5.x** | `mybatis-plus-spring-boot3-starter` + `mybatis-plus-jsqlparser` 连引 |
| MapStruct | **1.6.x**（钉版） | Boot BOM 不管理；`mapstruct` + `mapstruct-processor` 连引 |
| Flyway | **11.x**（钉版） | Boot BOM 不管理；11 按 DB 拆模块，PG 必连引 `flyway-database-postgresql` |
| PostgreSQL 驱动 | Boot BOM 管 | `org.postgresql:postgresql` |
| JaCoCo | **0.8.x** | 覆盖率采集，用法查 `jacoco:jacoco` |

## 二、必配依赖

```xml
<properties>
    <java.version>17</java.version>
    <mybatis-plus.version>3.5.17</mybatis-plus.version>
    <mapstruct.version>1.6.3</mapstruct.version>
    <flyway.version>11.7.2</flyway.version>
</properties>
```

- **根 pom**：`lombok`（provided）+ `spring-boot-starter-test`（test）。
- **web 模块**：`spring-boot-starter-web` + `spring-boot-starter-validation` + `spring-boot-starter-json`；接口文档 `knife4j-openapi3-jakarta-spring-boot-starter`（注解纪律查 `java:java-api-doc`）。
- **infra 模块**：MyBatis-Plus 两件套 + PG 驱动 + Flyway 两件套（迁移脚本在 infra classpath）。
- **domain 模块**：零框架依赖（纯接口/实体/枚举/dto）。
- **MapStruct**：用到对象转换的模块引 `mapstruct` + `mapstruct-processor`（processor 置 provided；与 Lombok 共存时按 mapstruct 官方 binding 配置，查 `java:mapstruct`）。
- **单测**：`h2`（test，PG 兼容模式跑 repo 层测试）；写法查 `java:junit`。

## 三、模块骨架（DDD 五模块）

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

## 四、数据库迁移

- **PostgreSQL**；Flyway 脚本在 `<app>-infra/src/main/resources/db/migration/`，起步 `V1__init_schema.sql`（建表）+ `V2__seed_data.sql`（种子）。
- 迁移只增不改：已合入的 `V<n>` 禁修改，变更新增 `V<n+1>`。

## Checklist

- [ ] Boot starter-parent 3.5.x，版本集中根 pom properties。
- [ ] 五模块齐（common 第一天建），pom 依赖方向 infra→domain 无环。
- [ ] MyBatis-Plus 两件套 / MapStruct 两件套 / PG 驱动 / Flyway 两件套齐。
- [ ] db/migration 起步 V1 建表 + V2 种子。
- [ ] web 模块 starter-web/validation/json + health 接口可探活。
- [ ] `mvn compile` 过 + 启动 health 200。
