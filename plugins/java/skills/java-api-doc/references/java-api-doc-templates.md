# 接口文档自建模板（依赖 / OpenAPI Bean / SecurityScheme / yml / 注解样例）

> 项目还没配文档基建（Grep pom 无 `springdoc`/`knife4j` 命中）时按本模板自建。已有基建的项目只对齐注解纪律与配置项，不重复引依赖。类名/包名/业务名按项目改，联系人写团队占位不硬编码个人信息。
> 新项目走 springdoc 3.x（Boot 4）；存量 Boot 3 项目保持 Knife4j 4.x，只对齐注解与配置。

## 〇、依赖与版本（父 pom 统一管）

**新项目（Boot 4，springdoc 3.x）**——父 pom properties + dependencyManagement：

```xml
<properties>
    <springdoc.version>3.2.0</springdoc.version>
</properties>

<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>org.springdoc</groupId>
            <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
            <version>${springdoc.version}</version>
        </dependency>
    </dependencies>
</dependencyManagement>
```

web 模块引 starter（版本号交给父 pom，不重复写）：

```xml
<dependency>
    <groupId>org.springdoc</groupId>
    <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
</dependency>
```

- 文档注解 `io.swagger.core.v3:swagger-annotations-jakarta` 由 springdoc 传递引入，不单独声明。
- 只需 JSON 契约（不要 UI）时改 `springdoc-openapi-starter-webmvc-api`。

**存量项目（Boot 3，Knife4j 4.x）**：`knife4j-openapi3-jakarta-spring-boot-starter` 4.5.0 + `swagger-annotations` 2.2.19，父 pom 统一管；UI 地址 `/doc.html`。不新增该依赖，随项目迁移 Boot 4 时一并替换。

> **禁**引 springfox（`springfox-swagger2`/`springfox-boot-starter`）——Boot 3/4 起不来，注解体系也不同（SKILL.md 一）。

## 一、OpenAPI Bean（base 类 starter 默认 Bean 口径）

公共库/starter 收口时照此口径（装配规范与条件守卫铁律见 `java:java-autoconfigure`）：

```java
@Slf4j
@AutoConfiguration
// 文档关了（springdoc.swagger-ui.enabled=false）整个配置不装配——生产零残留
@ConditionalOnProperty(name = {"springdoc.swagger-ui.enabled"}, havingValue = "true", matchIfMissing = true)
// 只给「没自己配 OpenAPI Bean」的项目兜底——下游声明自己的 OpenAPI Bean 即覆盖默认（覆盖点）
@ConditionalOnMissingBean(OpenAPI.class)
public class SwaggerConfig {

    @Value("${spring.application.name}")
    private String name;

    @Value("${spring.profiles.active:dev}")
    private String profile;

    @Bean
    public OpenAPI projectOpenApi() {
        return new OpenAPI()
                .info(new Info()
                        // 聚合应用名 + 环境进标题，多环境文档页一眼分清
                        .title(name + " API 文档（" + profile + "）")
                        .description(name + " 项目 API 文档。")
                        .contact(new Contact().name("team")));
    }
}
```

要点：

- **两个条件守卫缺一不可**：`@ConditionalOnProperty` 管环境开关（生产关文档即不装配），`@ConditionalOnMissingBean` 管下游覆盖点（多重守卫见 java-autoconfigure）。
- 可加 `@PostConstruct` 打印访问地址（springdoc：`/swagger-ui/index.html`；存量 Knife4j：`/doc.html`），`log.debug` 级别。

## 二、下游定制：Bearer SecurityScheme（联调免手贴 token）

需要登录态调试的项目，自声明 OpenAPI Bean（盖掉默认）加 SecurityScheme——Swagger UI 的 Authorize 页签粘一次 token 全局生效，不用每接口手贴 Authorization 头：

```java
@Bean
public OpenAPI openApi() {
    return new OpenAPI()
            .info(new Info().title("项目 API 文档"))
            .components(new Components()
                    .addSecuritySchemes("Authorization",
                            new SecurityScheme()
                                    .type(SecurityScheme.Type.APIKEY)
                                    .in(SecurityScheme.In.HEADER)
                                    .name("Authorization")))
            .addSecurityItem(new SecurityRequirement().addList("Authorization"));
}
```

> 免登录的项目不配，不为配而配。多模块按业务分组可加 `GroupedOpenApi`（`group()` + `pathsToMatch()`），按需。

## 三、yml 配置（dev 开 / prod 关）

dev/local profile：

```yaml
springdoc:
  swagger-ui:
    enabled: true
    path: /swagger-ui.html
    tags-sorter: alpha
    operations-sorter: alpha
    doc-expansion: full
    try-it-out-enabled: true
    url: /v3/api-docs
  # 只扫业务包——不配会把第三方 starter 的端点一并扫进文档
  packages-to-scan: <项目根包>
```

prod profile（**双开关缺一不可**）：

```yaml
springdoc:
  api-docs:
    enabled: false      # 关 /v3/api-docs JSON 契约
  swagger-ui:
    enabled: false      # 关 UI，连带默认 SwaggerConfig 不装配（@ConditionalOnProperty）
```

- 只关 UI 会留下可被直接读取的 `/v3/api-docs` JSON；**生产暴露文档 = 递接口清单给攻击者**。
- 存量 Knife4j 项目：保留 `knife4j.production: true` + `springdoc.swagger-ui.enabled: false`，迁 Boot 4 时改为上面的 springdoc 双开关。

## 四、注解样例（Controller / Request）

```java
@Tag(name = "订单管理")   // 文档分组名：中文业务域，不是类名直译
@RestController
@RequestMapping("/orders")
@RequiredArgsConstructor
public class OrderController {

    /**
     * javadoc 给读代码的人；@Operation 给看文档的人——并存不冲突。
     */
    @Operation(summary = "创建订单（幂等，带 Idempotency-Key 重复提交返回原单）")
    @PostMapping
    public ApiResult<OrderVo> create(@Valid @RequestBody OrderCreateRequest request) {
        return ApiResult.success(orderBizService.create(request));
    }

    @Operation(summary = "分页查订单")
    @GetMapping
    public ApiResult<PageResult<OrderVo>> page(OrderPageRequest request) {
        return ApiResult.success(orderBizService.page(request));
    }

    @Hidden   // 内部回调不上文档
    @PostMapping("/internal/sync")
    public ApiResult<Void> internalSync() {
        return ApiResult.success(orderBizService.internalSync());
    }
}
```

```java
@Schema(description = "创建订单请求")
public class OrderCreateRequest {

    @Schema(description = "收货地址 ID")
    private Long addressId;

    @Schema(description = "期望送达时间（ISO-8601，null 表示尽快送达）")   // null 语义写进描述
    private LocalDateTime expectArriveTime;

    @Schema(description = "订单来源：1 App / 2 小程序 / 3 后台代录")   // 枚举取值写清含义
    private Integer source;
}
```

> 敏感字段样例值用掩码（`138****0000`），真实值不进 @Schema（SKILL.md 四；敏感数据体系见 `java:java-sensitive-data`）。

## 五、红线清单

- **禁混 springfox 系**注解（`@Api`/`@ApiOperation`/`@ApiModel`/`@EnableSwagger2`）与依赖——Boot 3/4 起不来，两套并存另一套是死注解。
- **Boot 4 不引 Knife4j 4.x、不引 springdoc 2.x**；新项目 springdoc 3.x，存量 Boot 3 项目保持 Knife4j。
- 版本父 pom 统一管；注解版本由 springdoc 传递，子模块不写版本号。
- Controller 类必 `@Tag`、接口方法必 `@Operation`、Request/Vo 必 `@Schema`（java 插件 lint J15 B 档拦截）。
- `packages-to-scan` 必配业务包，不扫第三方端点。
- 生产双开关：`springdoc.api-docs.enabled: false` + `springdoc.swagger-ui.enabled: false`，缺一即泄漏。
- `@Schema`/`@Operation` 不写真实敏感样例值；改字段同步改文档注解。
- 统一响应包装不逐方法 `@ApiResponse`；内部端点 `@Hidden`。