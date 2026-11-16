---
name: java-api-doc
description: Java 后端接口文档规范（springdoc / OpenAPI3，Boot 4；兼容存量 Knife4j）。当用户要「加 swagger、springdoc、knife4j、接口文档、接口在文档里不显示、@Tag、@Operation、@Schema、doc.html、swagger-ui、OpenAPI 注解、生产要不要开 swagger、文档怎么配、联调调接口带 token」，或 review 接口文档注解时使用。不要用于：REST 契约设计（查 java:java-api-design）、SwaggerConfig 与 starter 装配守卫（查 java:java-autoconfigure）、敏感字段脱敏加密（查 java:java-sensitive-data）、全局异常与错误响应（查 java:java-error-handling）。
user-invocable: false
paths:
  - "**/*.java"
---

# java-api-doc —— 接口文档规范（springdoc / OpenAPI3）

> 本 skill 讲**接口文档怎么出**：注解怎么标、配置怎么收口、生产怎么关、文档怎么不漂移。REST 契约怎么设计（URL/方法语义/分页/错误码）不在此，见 `java:java-api-design`。
> **栈约定**：新项目（Spring Boot 4.1）统一 **springdoc-openapi 3.x** + `springdoc-openapi-starter-webmvc-ui`，注解用 `io.swagger.v3` 的 `@Tag`/`@Operation`/`@Schema`；存量 Boot 3 项目沿用 Knife4j 4.x（`knife4j-openapi3-jakarta-spring-boot-starter`），**不在老项目现场换栈**。agent 运行时 Grep pom 确认实际栈（springfox 2.x 老项目见一的红线）；没配文档基建时按 [`references/java-api-doc-templates.md`](references/java-api-doc-templates.md) 模板自建。
> 关联：默认 OpenAPI Bean 的装配守卫写法见 `java:java-autoconfigure`；@Schema 描述不泄敏感样例的体系背景见 `java:java-sensitive-data`；统一响应包装与错误码见 `java:java-error-handling`。

## 一、栈与版本红线

- **Boot 4 / springdoc 3.x 线（新基线）**：引 `springdoc-openapi-starter-webmvc-ui`（**3.2.0**，父 pom 统一管）；文档注解来自 `io.swagger.core.v3:swagger-annotations-jakarta`，由 springdoc 传递引入，**子模块不写注解版本号**。UI 地址 `/swagger-ui/index.html`，JSON 契约 `/v3/api-docs`。
- **Boot 3 / Knife4j 4.x 线（存量）**：`knife4j-openapi3-jakarta-spring-boot-starter` 4.5.0 + `swagger-annotations` 2.2.19，UI `/doc.html`。版本跟 knife4j 兼容矩阵走，别单独追新。
- **禁 springdoc 2.x 上 Boot 4**：2.x 是 Boot 3 线，Boot 4 下会出现 `NoSuchMethodError` / `NoClassDefFoundError`；同理 Knife4j 4.x 无 Boot 4 版本，Boot 4 项目不要再引。
- **禁混 springfox 2.x 系**：`@Api`/`@ApiOperation`/`@ApiModel`/`@ApiParam`/`@EnableSwagger2`/`springfox-swagger2` 是 Boot 2 时代 springfox 的注解，Boot 3/4 下 springfox 停止维护、起不来（同 javax→jakarta 的断层）。新代码一律 `@Tag`/`@Operation`/`@Schema`；接手 Boot 2 老项目认得出老栈、按老栈延续，**不在老项目里新混 OpenAPI3 注解**（两套并存文档扫描器只认一套，另一套是死代码）。

## 二、注解纪律：文档是给调用方看的

- **Controller 类必标 `@Tag(name = "中文业务域")`**——name 是文档页的分组名，写业务语义（如「组织上下文切换」），不是类名英文直译。
- **接口方法必标 `@Operation(summary = "...")`**——summary 面向调用方写「做什么 + 什么语义」（如「切换组织上下文（重签 token）」），**不抄方法名**。javadoc 与 @Operation 并存不冲突：javadoc 给读代码的人，@Operation 给看文档的人。
- **Request/Vo 类与字段必标 `@Schema(description = "...")`**——description 写语义 + 边界，**null 语义写进描述**（如「父组织 ID（建集团传 null，建下属组织传父组织 ID）」），枚举字段写清取值含义（「1 App / 2 小程序」）。
- 简单参数（@RequestParam/@PathVariable）：summary 已表意清楚可不标 `@Parameter`，有歧义（单位/格式/边界）才标——不为标而标。
- **内部端点标 `@Hidden`**：actuator 转发、内部回调、管理端点不上文档。
- **统一响应包装不逐方法 `@ApiResponse` 重复声明**——错误响应由全局异常处理器统一出（两层机制见 `java:java-error-handling`），包装结构已体现在返回类型里，每方法罗列业务错误码是噪声。

## 三、配置与收口

- **默认 OpenAPI Bean 由 base 类 starter 提供**（标题聚合 spring.application.name + profile），`@ConditionalOnMissingBean(OpenAPI.class)` 留下游覆盖点——项目要自定义 Info/SecurityScheme 时自己声明 OpenAPI Bean 即盖掉默认（装配守卫写法见 `java:java-autoconfigure`）。**禁**每个业务项目各写一份全量 SwaggerConfig。
- **`springdoc.packages-to-scan` 扫业务包**——不配会把第三方 starter 的端点一并扫进文档。
- **需要登录态调试的接口配 Bearer SecurityScheme**（OpenAPI Bean 里 `components().addSecuritySchemes`）——`/swagger-ui/index.html` 的 Authorize 页签粘一次 token 全局生效，不用每个接口手贴 Authorization 头（姿势见 references 模板二）。
- **生产屏蔽双开关，缺一不可**：`springdoc.api-docs.enabled: false`（关 `/v3/api-docs` JSON）+ `springdoc.swagger-ui.enabled: false`（关 UI）。只关 UI 会留下可被直接读取的 JSON 契约；只在 dev/local profile 开文档——**生产暴露文档 = 递接口清单给攻击者**（信息泄漏面控制，与敏感数据同源的道理）。
- **存量 Knife4j 项目**：保持 `knife4j.production: true` + `springdoc.swagger-ui.enabled: false` 双开关；迁 Boot 4 时随依赖替换一起改（见 `project:update` 的迁移矩阵）。

## 四、防漂移与信息泄漏

- **改字段/删参数同步改 `@Schema`/`@Operation`**——文档说谎比没文档更糟（联调按文档传参 400 是典型事故源），字段动 description 一起动。
- **`@Schema` 不写真实敏感样例值**——手机号/身份证等示例用掩码样例（`138****0000`），不把测试环境真值贴进 description（样例值会进文档页与 `/v3/api-docs` JSON，扩大敏感数据暴露面，见 `java:java-sensitive-data`）。
- Long 雪花 ID 转 String（前端精度丢失）是 **Jackson 序列化层**的事（全局配置/`@JsonSerialize`），与 `@Schema` 无关——别在文档注解上做序列化补偿（序列化约定见 `java:java-api-design`；Boot 4 默认 Jackson 3，自定义序列化器迁移见 `project:update`）。

## 五、需求追踪号与 OpenAPI（没有文档站点时）

**没有可访问的文档站点 → 不挂任何链接**（`externalDocs` 指过去是死链，`x-requirement-id` 没有消费方也不用加）。规则收成两条：

- **Java 注释（Javadoc / 行内）**：一行即可，写「内容 + 完整需求 ID」——ID 写全（`ORDER-003-AC5`），不写裸 `AC5`；不写 URL / 链接。如 `// 已引用项只能停用：删除会让历史引用悬空（ORDER-003-AC5）。`
- **OpenAPI 注解（`@Operation` / `@Schema` / `@Parameter`）**：description 只写调用方需要的业务语义（字段是什么、null 含义、取值边界），**不写需求 ID、不写链接**——调用方解析不了，文档重组后还会变成死引用。需求锚点留在同一方法的 Javadoc 上。
- **例外（可选）**：若团队希望 Swagger 里能搜到需求号，只在 `@Operation.description` 末尾加纯文本 `（需求 ORDER-003-AC5）`，不做链接、不加扩展；默认不加。

## 验证清单

写/改接口、review Controller 前逐条勾：

- [ ] 栈没混：新项目 springdoc 3.x（无 knife4j 依赖），存量 Boot 3 项目 Knife4j 4.x；无 springfox 残留（@Api/@ApiOperation/@ApiModel/@EnableSwagger2）
- [ ] Controller 类标了 @Tag（中文业务域）；每个接口方法标了 @Operation（summary=业务语义，非方法名）
- [ ] Request/Vo 类与字段标了 @Schema；null 语义/取值边界写进了 description
- [ ] 内部端点标了 @Hidden；没逐方法堆 @ApiResponse
- [ ] packages-to-scan 配了业务包；生产 profile 关了 api-docs + swagger-ui 双开关
- [ ] 需登录态调试的接口有 Bearer SecurityScheme（或按项目现状说明为何不配）
- [ ] 改字段同步改了文档注解；@Schema 里没有真实敏感样例值
- [ ] @Schema / @Parameter / @Operation 描述无需求 ID 与链接（除非团队显式要求纯文本尾注）