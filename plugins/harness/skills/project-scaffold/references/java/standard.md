# 后端 Java 初始化标准

> harness:project-scaffold 的后端部件 reference。只定**栈与版本与骨架**；分层职责/包结构白名单查 `java:ddd-architecture`（搭模块按其 minimal-example 对齐**包结构与目录**，不落其 task 示例业务代码，初始化禁业务代码），编码规范查 `java:java-coding-style`。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Java | **25** | LTS（Boot 4.1 支持 17–25） |
| Spring Boot | **4.1.2**（starter-parent） | Boot 4.1 最新 GA。BOM 管住 jackson3/validation/lombok/commons-lang3/micrometer/flyway/pg 驱动等常用版本，子项不另钉 |
| MyBatis-Plus | **3.5.18** | `mybatis-plus-spring-boot4-starter` + `mybatis-plus-jsqlparser` 连引 |
| MapStruct | **1.6.3**（钉版） | Boot BOM 不管理；`mapstruct` + `mapstruct-processor` 连引 |
| Flyway | BOM 管（12.4.0） | 12 按 DB 拆模块，PG 必连引 `flyway-database-postgresql` |
| PostgreSQL 驱动 | BOM 管 | `org.postgresql:postgresql` |
| springdoc | **3.2.0**（钉版） | `springdoc-openapi-starter-webmvc-ui`；Boot 4 线唯一选择 |
| Swagger Annotations | springdoc 传递 | `io.swagger.core.v3:swagger-annotations-jakarta`；不单独钉版 |
| JaCoCo | **0.8.16** | 覆盖率采集（Java 25 class 文件），用法查 `jacoco:jacoco` |
| Checkstyle | **14.4.0**（钉版） | 注释门引擎；配套 `maven-checkstyle-plugin` **3.6.0** |
| maven-checkstyle-plugin | **3.6.0** | 绑 `validate` 阶段，`failOnViolation=true` |

**Boot 4 口径（与 Boot 3 的断层）**：

- **starter 新名**：`spring-boot-starter-webmvc`（对应旧名 `spring-boot-starter-web`）、`spring-boot-starter-jackson`（旧名 `-json`）、`spring-boot-starter-aspectj`（旧名 `-aop`）。旧名被上游弃用，新项目一律用新名。
- **Jackson 3**：默认 `tools.jackson`（`jackson-databind` 等搬迁），注解包仍 `com.fasterxml.jackson.annotation`。自定义序列化器/反序列化器（Redis 多态、Long→String 等）必须逐个迁到 Jackson 3 API。
- **MyBatis-Plus 包路径**：3.5.17 起 `IService`/`ServiceImpl` 在 `com.baomidou.mybatisplus.spring.service(.impl)`，旧 `extension.service` 无兼容类。
- **模块化**：starter 拆细，部分自动装配（如 H2 console）需显式引入对应 starter 才生效。

**Java 25 特性口径**：语言特性全开：record / sealed / text block（17 起）+ 21 的 switch 模式匹配 / record patterns / `SequencedCollection` + 25 正式定稿的 compact source files & instance main、flexible constructor bodies、scoped values、module import declarations。

虚拟线程按需开（Boot 配 `spring.threads.virtual.enabled=true`，IO 密集服务收益大，注意 synchronized 长持锁块会 pin 平台载体的老坑，字节数组缓冲/文件 IO 段优先挪出 synchronized）。

**preview 特性禁进生产**（如 string templates，21 时是预览、后续版本已回撤，未定稿的 API 会随 JDK 升级破坏编译）。

## 二、必配依赖

```xml
<properties>
    <java.version>25</java.version>
    <mybatis-plus.version>3.5.18</mybatis-plus.version>
    <mapstruct.version>1.6.3</mapstruct.version>
    <springdoc.version>3.2.0</springdoc.version>
</properties>
```

- **根 pom**：`lombok`（provided）+ `spring-boot-starter-test`（test）+ `spring-boot-configuration-processor`（optional，写 `@ConfigurationProperties` 的模块用）。
- **web 模块**：`spring-boot-starter-webmvc` + `spring-boot-starter-validation` + `spring-boot-starter-aspectj`（切面底座）+ `spring-boot-starter-actuator`（health 探活）。
  - `micrometer-registry-prometheus`（指标暴露，BOM 管版本）+ `springdoc-openapi-starter-webmvc-ui`（接口文档；webmvc 已传递 `spring-boot-starter-jackson`，不重复引）。
  - Vo 打 `@Schema`，注解纪律查 `java:java-api-doc`。
- **common 模块**：`commons-lang3`（BOM 管版本）。
- **infra 模块**：MyBatis-Plus 两件套 + PG 驱动 + Flyway 两件套（迁移脚本在 infra classpath）。
- **domain 模块**：零框架依赖（纯接口/实体/枚举/dto）。
- **MapStruct**：用到对象转换的模块引 `mapstruct` + `mapstruct-processor`（processor 置 provided；与 Lombok 共存时按 mapstruct 官方 binding 配置，查 `java:java-coding-style` 的 `references/mapstruct.md`）。
- **单测**：`h2`（test，PG 兼容模式跑 repo 层测试）；写法查 `java:junit`。

## 三、注释门（必配，构建期强制）

- 根目录落 `checkstyle-comments.xml`：从本 skill 的 [`checkstyle-comments.xml`](../../assets/checkstyle-comments.xml) 原样拷贝（正典随本标准维护，禁现场改规则）；基线更新后用现行文件覆盖旧文件，存量旧注释随重构自然淘汰。注释规则 C1–C12 与语义 S1–S8 见 `java:java-coding-style` 的注释规范。
  - 旧基线机检：`java-comment-baseline`（CLI ≥ 8.4.0）报 `authorFormat` / `WriteTag @date` 等旧配置，命中即用现行文件覆盖。
- 根 pom 绑 `maven-checkstyle-plugin` 3.6.0 到 `validate` 阶段：

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-checkstyle-plugin</artifactId>
    <version>3.6.0</version>
    <dependencies>
        <dependency>
            <groupId>com.puppycrawl.tools</groupId>
            <artifactId>checkstyle</artifactId>
            <version>14.4.0</version>
        </dependency>
    </dependencies>
    <configuration>
        <configLocation>${maven.multiModuleProjectDirectory}/checkstyle-comments.xml</configLocation>
        <includeTestSourceDirectory>true</includeTestSourceDirectory>
        <consoleOutput>true</consoleOutput>
        <failOnViolation>true</failOnViolation>
        <violationSeverity>warning</violationSeverity>
        <linkXRef>false</linkXRef>
    </configuration>
    <executions>
        <execution>
            <id>checkstyle</id>
            <phase>validate</phase>
            <goals><goal>check</goal></goals>
        </execution>
    </executions>
</plugin>
```

- 通过标准：`mvn validate` / `mvn compile` 注释门零违规（测试源码经 `allowedAnnotations` 豁免生命周期方法，保留类级 Javadoc 与格式纪律）；违规即构建红，禁 `-Dcheckstyle.skip` 绕过。

## 四、按需依赖（用到才引）

> 只列公共开源依赖，团队自研 base 模块不在本标准。用到才引、用到才进 properties，禁全量预铺。钉版为团队验证过的口径（与团队 base 库版本口径对齐）。

| 能力 | 依赖 | 钉版 | 备注 |
| --- | --- | --- | --- |
| Redis 缓存 | `spring-boot-starter-data-redis` | BOM 管 | 用法查 `java:redis-cache` |
| 认证 | `spring-boot-starter-security` + `jjwt-api` + `java-jwt` | 0.12.6 / 4.5.0 | 两套 JWT 并存：jjwt 新链路、java-jwt 存量校验 |
| SSO | `spring-security-oauth2-client` + `spring-security-oauth2-jose` | Security BOM 管 | OAuth2 登录与 JWT 校验 |
| 服务间调用 | `spring-cloud-starter-openfeign` + `spring-cloud-dependencies`（BOM import） | 2025.1.4 | Boot 4.1.x → 2025.1.x |
| MQ（推荐） | `spring-cloud-starter-stream-rocketmq`（Spring Cloud Alibaba） | 2025.1.0.0 | Boot 4 路线：函数式 binder 模型，不再用 `RocketMQTemplate` |
| MQ（v5 直连） | `rocketmq-client-java` | 5.2.2 | 框架无关，自行封装 `MessageQueueSender` 门面 |
| 分布式锁/幂等 | `redisson-spring-boot-starter` + `spring-boot-starter-aop` | 4.8.0 | Boot 4 用 starter；确需避开 starter 版本耦合时改裸库 `redisson` 自装配 |
| 限流/熔断 | `bucket4j-core` + `resilience4j-circuitbreaker`（配 aop） | 8.10.1 / 2.3.0 | 单机令牌桶 + 状态机熔断 |
| 国密加密 | `bcprov-jdk18on` | 1.80 | SM4-GCM 等国密算法底层 |
| 文件存储 | `spring-cloud-aws-starter-s3` | 4.2.1 | S3 兼容端点可接 MinIO/OSS/COS；建议 infra 层包 `FileStorageService` |
| Excel 导入导出 | `easyexcel` | 4.0.3 | 读写 Excel |

> `rocketmq-spring-boot-starter` 2.3.6 的构建基线仍是 Boot 2.7 / Spring 5.3，Boot 4 不推荐（自动装配机制跨代风险）；`x-file-storage` 无 Boot 4 starter。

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

模块内包结构与 pom 依赖方向（**infra → domain**，不是 domain → infra）查 `java:ddd-architecture`。

## 六、数据库迁移

- **PostgreSQL**；Flyway 脚本在 `<app>-infra/src/main/resources/db/migration/`，初始化只落基础设施基线 `V1__init_schema.sql`（扩展/公共 schema，**不建业务表**）；业务表由需求开发期新增 `V<n+1>`，不预置业务种子。
- 迁移只增不改：已合入的 `V<n>` 禁修改，变更新增 `V<n+1>`。

## 七、契约快照接线（全栈项目必配，纯后端跳过）

- 仓库根 `openapi.json` 快照是前后端契约唯一交付真相：薄脚本 `scripts/openapi-export.sh` 拉运行中服务 `/v3/api-docs`（pretty + `ensure_ascii=false`）落盘入库；前端消费端接线查 [../react/standard.md](../react/standard.md) / [../vue/standard.md](../vue/standard.md)。
- 门双检：项目检查薄入口加「生成物 vs 快照」契约过期门（离线可跑）；链路冒烟门加「快照 vs 活服务」对账步（复用运行中服务前置）。
- 纪律：接口落地即重导出 + 前端重生成，快照、生成物与后端改动同一提交。

## 八、变异测试（按需）

- 引擎：PIT **1.30.2** + `pitest-junit5-plugin` **1.2.3**；1.30.x 内置 ASM 9.11，支持 Java 25 class（1.19.x 会在 major 69 报 `Unsupported class file major version`）。
- 根 pom 只声明插件、不绑生命周期，按需跑 `org.pitest:pitest-maven:mutationCoverage`：

```xml
<plugin>
    <groupId>org.pitest</groupId>
    <artifactId>pitest-maven</artifactId>
    <version>1.30.2</version>
    <dependencies>
        <dependency>
            <groupId>org.pitest</groupId>
            <artifactId>pitest-junit5-plugin</artifactId>
            <version>1.2.3</version>
        </dependency>
    </dependencies>
    <configuration>
        <threads>4</threads>
        <timeoutFactor>2.0</timeoutFactor>
        <outputFormats>
            <outputFormat>HTML</outputFormat>
            <outputFormat>XML</outputFormat>
        </outputFormats>
    </configuration>
</plugin>
```

- 变更范围由脚本按 git diff 收窄 `targetClasses`；排除 DTO / 枚举 / `@Configuration` / MapStruct 生成物 / 迁移脚本 / 启动类。
- 执行脚本从 `code-quality:mutation-testing` 的 `assets/` 拷贝到 `scripts/`，不自行重写；运行日志 `.claude/logs/mutation/`，豁免台账 `scripts/mutation-exemptions.env`。

## 对账扫描面

- 读 `pom.xml` 的 properties 版本、依赖与模块结构。
- 核对注释门两件：`checkstyle-comments.xml` 与 pom 的 `maven-checkstyle-plugin` 绑定。
- 核对旧基线：`@author` / `@date` 等旧注释规则命中即列漂移。

## 冒烟验证

`mvn validate`（注释门）→ `mvn compile` → 起 health 接口。

## 专属红线

- Checkstyle 注释门必开，违规即 Gate2 红；确需放宽按规则精确 ignore，不关整族、不加 skip。
- `checkstyle-comments.xml` 从本 skill 的 [`assets/checkstyle-comments.xml`](../../assets/checkstyle-comments.xml) 原样拷贝，禁现场改规则；规则要变先改插件发版。
- Java 注释门不设保留偏离，所有 Java 项目都必须接 Checkstyle 注释门。

## Checklist

- [ ] Boot starter-parent 4.1.2，版本集中根 pom properties。
- [ ] 五模块齐（common 第一天建），pom 依赖方向 infra→domain 无环。
- [ ] MyBatis-Plus 两件套（boot4 starter）/ MapStruct 两件套 / PG 驱动 / Flyway 两件套 / springdoc 齐。
- [ ] 注释门齐：根 `checkstyle-comments.xml` 原样拷贝 + pom 绑 `validate`（`failOnViolation=true`、`includeTestSourceDirectory=true`），`mvn validate` 零违规。
- [ ] web 模块 webmvc/validation/aspectj/actuator + prometheus 指标 + health 探活 + springdoc。
- [ ] 按需依赖不预铺：表内项用到才引、才进 properties。
- [ ] db/migration 起步 V1 基础设施基线（无业务表、无业务种子）。
- [ ] 契约快照接线（全栈项目）：导出脚本在位、根 `openapi.json` 入库、检查门 + 冒烟门对账绿。
- [ ] `mvn compile` 过 + 启动 health 200。
