# 迁移：Java

基线见 [standards/java.md](../standards/java.md)。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

## JDK 升级

- JDK 17/21 → 25：根 pom `<java.version>25</java.version>`，maven-compiler `release` 25。
  - CI 镜像与运行时镜像 `eclipse-temurin:25-jre(-alpine)` 同步。

## Boot 4 跨代升级顺序

- Boot 3.x / 4.0 → 4.1.2（starter-parent）。Boot 4 是跨代升级，按下列顺序逐项迁移，每项单独验证：
  - starter 换名（旧名被上游弃用，迁移期先换名再清理）：
    - `spring-boot-starter-web` → `-webmvc`。
    - `-json` → `-jackson`。
    - `-aop` → `-aspectj`。
  - 接口文档切 springdoc 3.2.0：删旧接口文档组件依赖，引 `springdoc-openapi-starter-webmvc-ui`。
    - UI 地址切 `/swagger-ui/index.html`。
    - 配置迁到 `springdoc.*`。
    - 生产关文档改 `springdoc.swagger-ui.enabled: false`（细节查 `java:java-api-doc`）。
  - MyBatis-Plus：
    - `mybatis-plus-spring-boot3-starter` → `mybatis-plus-spring-boot4-starter`。
    - 版本 3.5.18。
    - 3.5.17+ 起包路径变为 `com.baomidou.mybatisplus.spring.service(.impl)`。
    - `IService` / `ServiceImpl` 全项目改 import（旧路径无兼容类）。
  - Jackson 2 → 3：Boot 4 默认 `tools.jackson`。
    - 自定义序列化器 / 反序列化器、`ObjectMapper` 自定义 Bean、Redis 多态序列化逐个验。
    - 注解仍 `com.fasterxml.jackson.annotation`。
  - Flyway 11 → 12（BOM 管）：PG 继续连引 `flyway-database-postgresql`，迁移脚本与命名不变。

## 依赖目标版本、换栈评估与注释门

- 依赖目标版本：MyBatis-Plus `3.5.18`（boot4 starter）、JaCoCo `0.8.16`。
  - java-jwt `4.5.0`、easyexcel `4.0.3`、redisson starter `4.8.0`、resilience4j `2.3.0`。
  - Spring Cloud `2025.1.4`、Spring Cloud Alibaba `2025.1.0.0`。
  - bcprov `1.80`、springdoc `3.2.0`。
- RocketMQ / 文件存储：`rocketmq-spring-boot-starter` 2.3.6（Boot 2.7 基线）在 Boot 4 不保留。
  - 改 SCA `spring-cloud-starter-stream-rocketmq`（编程模型要改）或 `rocketmq-client-java` 自行封装。
  - `x-file-storage` 无 Boot 4 starter。
  - 改 `spring-cloud-aws-starter-s3` 或官方 SDK 在 infra 层包 `FileStorageService`。
  - 这是换栈级迁移，只识别并指路 architect / `/agile-dev:director`，本 skill 不直接实施。
- 注释门（必补，不设保留偏离）：缺两件 checkstyle XML 或 pom 未绑 `validate` 时补齐。
  - 两件指 `checkstyle-comments.xml` / `checkstyle-suppressions.xml`。
  - 从 `java:java-coding-style` 的 `references/` 原样拷贝（同目录）。
  - 绑插件：Checkstyle 14.4.0 + maven-checkstyle-plugin 3.6.0（绑法见 `standards/java.md` 三）。
  - `failOnViolation=true`、`includeTestSourceDirectory=true`。
  - 配置存在但与插件基线不一致（如旧版仍用 `JavadocType` / `WriteTag` 校验 `@author` / `@date`）→ 用现行两件覆盖。
    - 配置是拷贝件，禁手改 XML。
    - 补齐后 `mvn validate` 零违规。
- 冒烟：`mvn compile` → 启动 → `/actuator/health` 200。
