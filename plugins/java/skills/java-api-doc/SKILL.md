---
name: java-api-doc
description: "Java 后端接口文档规范（springdoc / OpenAPI3，Spring Boot 4.1）。当用户要「加 swagger、springdoc、接口文档、接口在文档里不显示、@Tag、@Operation、@Schema、swagger-ui、OpenAPI 注解、生产要不要开 swagger、文档怎么配、联调调接口带 token」，或 review 接口文档注解时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# java-api-doc —— 接口文档规范（springdoc / OpenAPI3）

REST 契约怎么设计（URL / 方法语义 / 分页 / 错误码）见 `java:java-api-design`，本 skill 只管文档怎么出。先 Grep pom 确认实际栈：没配文档基建时按 [`references/java-api-doc-templates.md`](references/java-api-doc-templates.md) 自建，已有基建跳过模板、只对齐下面的注解纪律与配置项。

## 一、栈与版本红线

- 唯一基线：Boot 4 + springdoc 3.x，引 `springdoc-openapi-starter-webmvc-ui`（3.2.0，父 pom 统一管）。
- 注解来自 `io.swagger.core.v3:swagger-annotations-jakarta`，springdoc 传递引入，子模块不写注解版本号。
- UI 地址 `/swagger-ui/index.html`，JSON 契约 `/v3/api-docs`。
- 禁 springdoc 2.x 上 Boot 4：2.x 是 Boot 3 线，报 `NoSuchMethodError` / `NoClassDefFoundError`。
- 禁旧接口文档 starter 上 Boot 4：无 Boot 4 版本，存量项目迁移时一并删除。
- 禁混 springfox 2.x 系（`@Api` / `@ApiOperation` / `@ApiModel` / `@EnableSwagger2`）。
- springfox 在 Boot 3 / 4 下停止维护起不来，同 javax→jakarta 断层。
- 新代码一律 `@Tag` / `@Operation` / `@Schema`，不新混两套注解。
- 接手 Boot 2 老项目认得出老栈、按老栈延续，不在老项目里新混 OpenAPI3 注解。
- 两套并存时文档扫描器只认一套，另一套是死代码。
- 存量 Boot 3 项目升级时一并切 springdoc，不新增、不延续其他接口文档 starter。

## 二、注解纪律：文档是给调用方看的

- Controller 类必标 `@Tag(name = "中文业务域")`：name 写业务语义（如「组织上下文切换」），不是类名英文直译。
- 接口方法必标 `@Operation(summary = "...")`。
  - summary 面向调用方写「做什么 + 什么语义」（如「切换组织上下文，注明重签 token」），不抄方法名。
  - javadoc 与 `@Operation` 并存不冲突：javadoc 给读代码的人，`@Operation` 给看文档的人。
- Request / Vo 类与字段必标 `@Schema(description = "...")`：description 写语义 + 边界。
  - null 语义写进描述（如「父组织 ID：建集团传 null，建下属组织传父组织 ID」）。
  - 枚举字段写清取值含义（「1 App / 2 小程序」）。
- 简单参数（@RequestParam / @PathVariable）：summary 已表意清楚可不标 `@Parameter`。
  - 有歧义（单位 / 格式 / 边界）才标，不为标而标。
- 内部端点标 `@Hidden`：actuator 转发、内部回调、管理端点不上文档。
- 统一响应包装不逐方法 `@ApiResponse` 重复声明：错误响应由全局异常处理器统一出（两层机制见 `java:java-error-handling`）。
- 必标纪律（类 `@Tag`、方法 `@Operation`、Request / Vo `@Schema`）由 lint `java-controller-doc` 拦截。

## 三、配置与收口

- 默认 OpenAPI Bean 由 base 类 starter 提供（标题聚合 spring.application.name + profile）。
  - `@ConditionalOnMissingBean(OpenAPI.class)` 留下游覆盖点，装配守卫见 `java:java-autoconfigure`。
  - 项目要自定义 Info / SecurityScheme 时自己声明 OpenAPI Bean 即盖掉默认。
  - 禁每个业务项目各写一份全量 SwaggerConfig。
- `springdoc.packages-to-scan` 扫业务包：不配会把第三方 starter 的端点一并扫进文档。
- 需要登录态调试的接口配 Bearer SecurityScheme（OpenAPI Bean 里 `components().addSecuritySchemes`）。
  - Authorize 页签粘一次 token 全局生效，不用每个接口手贴 Authorization 头。
  - 姿势见 [`java-api-doc-templates.md`](references/java-api-doc-templates.md) 的 Bearer 节。
- 生产屏蔽双开关，缺一不可：
  - `springdoc.api-docs.enabled: false`（关 JSON）。
  - `springdoc.swagger-ui.enabled: false`（关 UI）。
  - 只关 UI 会留下可被直接读取的 JSON 契约，只在 dev / local profile 开文档。
  - 生产暴露文档 = 递接口清单给攻击者。

## 四、防漂移与信息泄漏

- 改字段 / 删参数同步改 `@Schema` / `@Operation`：字段动 description 一起动。
  - 文档说谎比没文档更糟（联调按文档传参 400 是典型事故源）。
- `@Schema` 不写真实敏感样例值：手机号 / 身份证示例用掩码样例（`138****0000`），不把测试环境真值贴进 description。
  - 样例值会进文档页与 JSON 契约（见 `java:java-sensitive-data`）。
- Long 雪花 ID 转 String 是 Jackson 序列化层的事（全局配置 / `@JsonSerialize`），别在文档注解上做序列化补偿。
  - 序列化约定见 `java:java-api-design`。
  - Boot 4 默认 Jackson 3，自定义序列化器迁移见 `project:project-scaffold`。

## 五、需求追踪号与 OpenAPI（没有文档站点时）

没有可访问的文档站点就不挂任何链接（`externalDocs` 指过去是死链，`x-requirement-id` 没有消费方也不用加）：

- Java 注释（Javadoc / 行内）：一行即可，写「内容 + 完整需求 ID」。
  - ID 写全（`ORDER-003-AC5`）不写裸 `AC5`，不写 URL。
  - 如 `// 已引用项只能停用：删除会让历史引用悬空（ORDER-003-AC5）。`
- OpenAPI 注解（`@Operation` / `@Schema` / `@Parameter`）：description 只写调用方需要的业务语义。
  - 写字段是什么、null 含义、取值边界，不写需求 ID、不写链接。
  - 调用方解析不了，文档重组后还会变成死引用。
  - 需求锚点留在同一方法的 Javadoc 上。
- 例外（可选）：团队希望在 Swagger 里能搜到需求号时，只在 `@Operation.description` 末尾加纯文本 `（需求 ORDER-003-AC5）`。
  - 不做链接不加扩展，默认不加。

## 验证清单

写 / 改接口、review Controller 前逐条勾：

- [ ] 依赖树无 springdoc 2.x、旧 starter、springfox 残留（`mvn dependency:tree` 命中即返工）。
- [ ] 生产 profile 的 `springdoc.api-docs.enabled` 与 `springdoc.swagger-ui.enabled` 均关闭。
- [ ] 改动字段的 diff 里 `@Schema` / `@Operation` 已同步，示例值无真实敏感数据。
