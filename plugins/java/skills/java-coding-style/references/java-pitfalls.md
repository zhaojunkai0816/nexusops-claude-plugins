# Java 后端通用踩坑（反模式清单）

> java-coding-style skill 的踩坑 reference：AI 写 Java 后端易踩的陷阱，每条 **❌ 错误 → ✅ 正确 → 为什么**。

> 通用（去项目特化）：项目专属类（如某 base 包的异常构造、特定权限注解、特定缓存类、特定 TypeHandler）不在本文件，agent 运行时 Grep 项目现状按既有模式写。

> 关联：
> - 枚举设计见 [enum-convention.md](enum-convention.md)
> - 工具类选用见 [util-selection.md](util-selection.md)
> - 对象映射见 `java:mapstruct` skill
> - 命名 / 注释见 [java-code-style.md](java-code-style.md)
> - 校验（含自定义注解、@Validated 用法）见 `java:java-validation`
> - 日志（含 MQ 消费者禁抛）见 `java:java-logging`
> - 单测写法见 `java:junit`

> 本文件是跨项目公共陷阱骨架，项目专属陷阱（特定类/模块/约定）由 `/project:new` 探索代码库提取填实到项目 `.claude/rules/known-bad-patterns.md`，不在此。

## Spring Boot 3/4 / jakarta：包名与依赖迁移

### javax → jakarta

- ❌ `import javax.validation.constraints.NotNull;` / `javax.servlet.*`
- ✅ `import jakarta.validation.constraints.NotNull;`
- **为什么**：Spring Boot 3 起切到 jakarta 命名空间，`javax.*` 包不存在，编译直接报错（Boot 4 延续）。

### Boot 4：starter 换名

- ❌ 新项目继续写 `spring-boot-starter-web` / `spring-boot-starter-json` / `spring-boot-starter-aop`
- ✅ `spring-boot-starter-webmvc` / `spring-boot-starter-jackson` / `spring-boot-starter-aspectj`
- **为什么**：Boot 4 模块化时统一改名，旧名只是 deprecated 别名；新代码用旧名会把迁移债留给下一次升级。

### Boot 4：Jackson 3 包名与 API 断层

- ❌ 沿用 `com.fasterxml.jackson.databind.ObjectMapper` 及按 Jackson 2 API 写的序列化器
- ✅ Boot 4 默认 Jackson 3：核心包在 `tools.jackson.databind.*`（具体类路径以 Jackson 3 javadoc 为准）；注解仍在 `com.fasterxml.jackson.annotation`；Jackson 定制器换代 `Jackson2ObjectMapperBuilderCustomizer` → `JsonMapperBuilderCustomizer`
- **为什么**：Jackson 3 是跨大版本迁移，`ObjectMapper` 自定义 Bean、多态序列化器、`RedisSerializer` 都要逐个验；混引 Jackson 2 兼容模块会代际错位。
- 关联：序列化约定见 `java:java-api-design`，文档注解纪律见 `java:java-api-doc`；Redis 序列化器/模板双代对照见 `java:redis-cache`（references/redis-cache-legacy.md）。

### Boot 4 / Framework 7：HTTP 客户端换代

- ❌ 新代码用 `RestTemplate` / `RestTemplateBuilder` / `RestTemplateCustomizer`，集成测试用 `TestRestTemplate`
- ✅ 同步调用统一 `RestClient`（注入 `RestClient.Builder`），集成测试用 `RestTestClient`
- **为什么**：RestTemplate 全家在 Framework 7.1 正式 `@Deprecated`、Boot 4.2 同步废弃配套设施，移除排在 Framework 8.0——新代码用 = 下次大版本的迁移债。

### Boot 4：MyBatis-Plus 包路径迁移

- ❌ `import com.baomidou.mybatisplus.extension.service.IService;` / `ServiceImpl`
- ✅ 3.5.17+：`com.baomidou.mybatisplus.spring.service.IService` / `...service.impl.ServiceImpl`
- **为什么**：boot4 starter 随包路径重构，旧路径无兼容类，编译直接失败；依赖也要换 `mybatis-plus-spring-boot4-starter`（boot3 starter 在 Boot 4 不装配）。

## Spring Boot 3/4 / jakarta：校验与文档

### 禁类级 @Validated（参数校验用方法参数级 @Valid）

- ❌ Controller 类上标 `@Validated`（想触发 page 的 `@Min` 等方法级校验）
- ✅ GET 对象绑定：方法参数标 `@Valid`（`page(@Valid XxxQueryRequest req)`），触发 `BindException` → 400 + 10001；POST `@RequestBody`：方法参数标 `@Valid`/`@Validated`，触发 `MethodArgumentNotValidException`
- **为什么**：类级 `@Validated` 会让该类所有方法的 `@RequestParam`/`@PathVariable` 都走 `ConstraintViolationException`，范围误伤、语义错位（GET 对象绑定的字段级校验应走 `BindException` 带字段错误 map）。
  - 项目惯例：校验一律在**方法参数级**标 `@Valid`（`@RequestBody` 可叠 `@Validated`），项目的全局异常处理器（按项目实际类名，如 `GlobalExceptionHandler`）已处理 `BindException`（GET 绑定）与 `MethodArgumentNotValidException`（POST body），统一返业务错误码 + 字段错误（错误码按项目实际）。

### junit4 死配置，实际用 JUnit Jupiter

- ❌ `import org.junit.Test;` / `import org.junit.runner.RunWith;`（JUnit 4，受父 pom 里 junit4 版本属性死配置误导，按项目实际）
- ✅ `import org.junit.jupiter.api.Test;` / `@ExtendWith(MockitoExtension.class)`（JUnit Jupiter，经 `spring-boot-starter-test` 引入）
- **为什么**：Boot 4.1 的 `spring-boot-starter-test` 默认带 JUnit Jupiter 6（BOM 管 `junit-jupiter.version` 6.0.3）；Boot 3 存量项目带 5.x，两者包名与写法一致。pom 那个 junit4 版本属性是模板残留、无依赖引用。引 junit4 的 `@Test` 默认不被 surefire 执行（需加 vintage-engine 才识别）。单测写法见 `java:junit`（JUnit Jupiter 写法原子 skill）。

### 禁手写防御性校验，用项目自定义校验注解（若有）

- ❌ Request 字段手写 `@Pattern` 校验手机号/身份证；Controller/Service 里手写 `if (!Arrays.asList(0,1,2).contains(gender))` 校验枚举；散落各处手写密码强度正则
- ✅ web 层入参用项目自定义校验注解（示例 `@Phone`/`@IdCard`/`@Gender`/`@EnumValue(enumClass = XxxEnum.class)`/`@Password`/`@Url`/`@DateTime`/`@NoSpaces`/`@LongRange`/`@Distinct`，按项目实际注解；邮箱用内置 `@Email`）。详见 `java:java-validation`
- **为什么**：手写正则易漏边界（身份证漏校验码、手机号漏第二位 3-9）、枚举新增要改多处、散落难维护；项目自定义注解已覆盖边界（`@IdCard` 走 GB 11643 三步校验、`@EnumValue` 反射读 `getCode()` 自适应 Integer/String）。
  - 枚举入参一律标 `@EnumValue`，与 Jackson `@JsonCreator` 两道闸（防御深度）。
  - 注：`@EnumValue` 若只有 `enumClass()` 属性、无 `value()`，**必须显式写 `@EnumValue(enumClass = Xxx.class)`**，简写 `@EnumValue(Xxx.class)` 编译不过（按项目实际注解 API）。

### springfox 注解混入 Boot 3/4（起不来/文档空白）

- ❌ Controller/模型标 `@Api`/`@ApiOperation`/`@ApiModel`，或引 `springfox-swagger2`/`springfox-boot-starter`
- ✅ 统一 OpenAPI3 注解 `@Tag`/`@Operation`/`@Schema` + `springdoc-openapi-starter-webmvc-ui`（Boot 4）
- **为什么**：springfox 是 Boot 2 时代的 swagger 实现，Boot 3/4（jakarta）下停止维护起不来（同 javax→jakarta 断层）；两套注解并存时扫描器只认一套，另一套是死注解。文档注解纪律见 `java:java-api-doc`。

### 生产忘关文档页（接口清单泄漏）

- ❌ prod profile 没关文档，swagger-ui / `/v3/api-docs` 生产可匿名访问
- ✅ prod 双开关：`springdoc.api-docs.enabled: false` + `springdoc.swagger-ui.enabled: false`。文档只在 dev/local 开
- **为什么**：文档页等价于把全部接口路径/参数结构递给攻击者侦察；只关 UI 会留下可直读的 JSON 契约。配置口径见 `java:java-api-doc`。

## 持久化（MyBatis-Plus）

### 禁用 saveOrUpdate

- ❌ 一个 `service.saveOrUpdate(entity)` 同时处理新增和更新
- ✅ create（`save()`/`insert()`）与 update（`updateById()`）在 domain/infra/biz/web **全层拆开**，权限码 `add`/`edit` 精确对应
- **为什么**：混用导致权限边界模糊、审计不清。标签 upsert 是唯一例外。

### 清空字段须 lambdaUpdate 显式 set null

- ❌ `entity.setField(null); service.updateById(entity);`（以为清空了字段，实际 NOT_NULL 策略跳过 null，字段原值保留）
- ✅ `lambdaUpdate().eq(归属字段).isNull(回收站).set(Po::getField, null).update();` 显式 `.set(字段, null)` 绕过 NOT_NULL 策略；DDL `NOT NULL` 列须同步放开 NULL 或置语义值（如 `0`/`ORIGINAL`），否则约束报错
- **为什么**：MyBatis-Plus 默认 `FieldStrategy.NOT_NULL`，`updateById` 跳过 null 字段 → 字段未被清空；即便不跳过，`NOT NULL` 列写 null 也触发约束。"断开引用清空字段"场景（如软删后清 originId）必踩。参考项目内已有清空字段的 repo impl（按项目实际类名与字段）。

### 加密 TypeHandler + XML 动态 SQL：必须显式 typeHandler

> 体系见 `java:java-sensitive-data`。
- ❌ MyBatis XML `<if>` 里 `#{phone}` 不带 typeHandler → 写明文、绕过 `@TableField(typeHandler=EncryptTypeHandler.class)`
- ✅ XML 动态 SQL 显式 `#{phone, typeHandler=EncryptTypeHandler}`；推荐用 MyBatis-Plus LambdaQueryWrapper / MP API（TypeHandler 自动生效）。MP `MetaObjectHandler` 自动填充不冲突（填审计字段，不碰加密列）
- **为什么**：`@TableField(typeHandler=...)` 只对 MP 自动生成的 SQL 生效，手写 XML 不带 typeHandler 走默认 StringHandler 写明文。具体 TypeHandler 类名按项目实际。

## 设计 / 编码约定

### 业务枚举必须 code+label

- ❌ `public enum Status { ACTIVE, INACTIVE }` + DB/JSON 存 `name()`
- ✅ 枚举带 `code` + `label` 双字段，DB/JSON 用 code（如 `"ACTIVE"`），前端展示用 label
- **为什么**：`name()` 耦合代码标识，重命名即灾难；code 稳定可演进、label 可读。镜像项目内已有的 `code`+`label` 枚举做法（按项目实际类名）。枚举设计详见 [enum-convention.md](enum-convention.md)。

### 业务代码不做数据清理

- ❌ 应用内 `@Scheduled` 清理过期数据 / purge 逻辑写进 Mapper / Service
- ✅ 业务代码只管业务；数据保留 / 清理 / purge 策略归 DBA，Mapper 不写清理 SQL
- **为什么**：清理是运维决策（保留多久、是否归档），混入应用致职责不清、策略难统一调整。

## 注释规范

### 注释禁单行 / 禁行尾

- ❌ `/** 单行 javadoc */`（含字段级，如 `/** Redis 命名空间 */`）/ `int x = 1; // 初始化`
- ✅ javadoc 一律多行，**无论类/方法/字段**，`/**` 与 `*/` 各自独占一行：
  ```java
  /**
   * Redis 命名空间
   */
  private static final String NAMESPACE = "acl";
  ```
  方法内单行注释在被注释语句**上方另起一行**用 `//`，多行用 `/* */`
- **为什么**：仓内强惯例；3 层 javadoc 规范。单行 `/** xxx */` 在字段上最易被误用，必须拒绝。命名 / 注释详见 [java-code-style.md](java-code-style.md)。
- **扫描边界（grep 统计时排除，勿误改）**：
  - javadoc `<pre>` 示例块内的 `//`（行首 ` * `）——是文档示例代码，非真实注释。
  - 字符串字面量内的 `//`（如 `System.out.println("   // ...")`）——不是注释。
  - builder / 流式链里的对齐行尾注释（如 `DateTimeFormatterBuilder` 每个 `appendValue` 后跟字段说明）——仍属违规需改，但改法是「整块字段说明整合到链上方一两行注释」，而非逐调用挪上去（避免膨胀）。
  - 已是多行的 javadoc（`/**` 单独行、`*/` 单独行）与空 `/** */` 不在单行 javadoc 统计内。

### 注释复述代码 / 签名（零增量）

- ❌ `catch` 里的 `// 继续尝试下一个格式`（`catch (DateTimeParseException ignored)` 变量名已自明）/ `@param name 名称`、`@param code 编码` / javadoc 首句只是方法名的中文直译（`/** 获取用户列表。 */` 挂在 `getUserList()` 上）/ 类 javadoc 写「对应 user_organization_rel 表」（`@TableName` 已声明）/ 字段 javadoc 只写「主键 ID」「用户 ID」（字段名与 `@TableField` 已表达）
- ✅ 注释写代码看不出来的信息：空 catch 靠 `ignored` 变量名自明（不写注释），确要写就写兜底契约（「全部格式失败后统一抛格式异常」）；`@param` 写格式 / 值域 / 单位 / 可空性及空值语义；方法注释写边界与失败语义；ORM 字段只写来源表（`（iam_user.id）`）、值域（`1=是，0=否`）、约束
- **为什么**：复述型注释维护时先烂——代码改了注释忘改，比没有更误导。门禁只查「有没有」（C 门），评审查「有没有增量」（S4 / S7 / S8，条文见 [java-comment-standard.md](java-comment-standard.md) §二）；ORM 注解同文由 `java-orm-doc-duplicate` / `java-orm-doc-boilerplate` 机检。

## 序列化约定

### Snowflake ID 序列化 String

- ❌ Vo 用 `Long id` 直接 Jackson 序列化（输出 JSON number，前端丢精度）
- ✅ 全局 Long → String 序列化（`@JsonSerialize` 或 Jackson 全局模块）；前端 id 类型用 `string`，URL 参数 / 比较 / key 直接用 string
- **为什么**：19 位雪花 ID 超 JS `Number.MAX_SAFE_INTEGER`（2^53），前端 `Number` 截断后 id 不匹配。后端 Long 序列化是**已知债**（项目里已有的同款 Long id 字段），新增 id 类字段应一开始就 String 序列化，避免同款债。

## 分层 / 模块依赖

### 模块依赖单向，禁循环

- ❌ 底层模块（base / foundation）引用上层模块（common / business）的类
- ✅ 跨层调用迁调用方到上层侧，底层不依赖上层
- **为什么**：Maven 模块依赖单向（底层是被依赖方），反向引用会循环依赖、编译失败。底层要保持无业务语义。DDD 分层详见 `java:ddd-code-style`。

### DDD 四层 pom 照抄调用链（domain→infra 成环，P0）

- ❌ 多模块项目把 pom 依赖照调用链写成 `web→biz→domain→infra`（domain 模块依赖 infra 模块、infra 零依赖）
- ✅ 编译依赖：web→biz→domain、**infra→domain**（infra 实现 domain 的 Repository 接口必须依赖它）；web（启动模块）依赖 biz+domain+infra 组装；domain 零兄弟依赖
- **为什么**：「domain 调 infra」是运行时经接口的调用方向，不是编译依赖方向——RepositoryImpl 在 infra `implements` domain 的接口，infra 看不见 domain 就编译不过，补依赖又与 domain→infra 成环。两个方向的完整正误对照见 `java:ddd-code-style` 的 references/module-dependency.md。

## Spring / WebFlux / 网关

### 网关 WebFlux 必须排除 tomcat-embed-core

- ❌ 网关只设 `spring.main.web-application-type=reactive`
- ✅ pom 排除 `tomcat-embed-core` + 设 `web-application-type=reactive`
- **为什么**：不排除会触发 `ServletWebServerFactory` 致 Tomcat 启动、WebFlux 路由失效（仅设 reactive 不够）。

### path 变量提取常量名

- ❌ `HandlerMapping.URI_TEMPLATE_ATTRIBUTES`（凭记忆写错）
- ✅ `HandlerMapping.URI_TEMPLATE_VARIABLES_ATTRIBUTE`（IDE 自动补全）
- **为什么**：常量名长易记错；`PathContainer` 在 `org.springframework.http.server`（非 `web.util.pattern`）。框架常量一律 IDE 补全，别凭记忆。

## 工具选择

### 禁用 hutool：commons-lang3 / Spring CollectionUtils

- ❌ `import cn.hutool.core.util.StrUtil;` / `cn.hutool.core.collection.CollectionUtil;`，或 pom 引 `hutool-all`
- ✅ 字符串判空/trim 用 `org.apache.commons.lang3.StringUtils`（`isBlank`/`isNotBlank`/`trim` 与 hutool 语义一致、null-safe）；集合判空用 `org.springframework.util.CollectionUtils.isEmpty`
- **为什么**：commons-lang3 已覆盖字符串场景；其只有数组的 `ArrayUtils`、无集合版 `CollectionUtils`，故集合判空走 Spring 自带（零新增依赖）。hutool 是大而全工具包，引入即拉入 JWT/加密/HTTP 等无关能力，违背工具最小化。工具类选用详见 [util-selection.md](util-selection.md)。

## MQ

### MQ 消费者禁抛业务异常

- ❌ `onMessage` 里 `Long.parseLong(userId)` 等解析/校验失败直接抛异常
- ✅ try-catch 跳过非法数据 + 记 warn 日志，合法项正常处理；全非法则跳过不抛
- **为什么**：RocketMQ 消费者抛异常触发默认 16 次重试后进死信，单条非法数据拖垮整批。参考项目内已有 MQ 消费者实现（按项目实际类名）。日志规范见 `java:java-logging`。

## Java 语言 / 编译

### 重载方法传 null 字面量歧义

- ❌ `someUtil.destination(topic, null)` 当存在 `destination(String,String)` 与 `destination(String,MessageSendOptions)` 两重载时
- ✅ 强转类型：`destination(topic, (MessageSendOptions) null)`；或用类型化变量传入
- **为什么**：null 字面量同时匹配多个引用类型重载，编译器报「引用不明确」。生产代码参数多为类型化变量（不歧义），测试或直接传 null 字面量时易踩。

### Jackson BeanSerializerModifier：assignSerializer

> 体系见 `java:java-sensitive-data`。
- ❌ `writer.assignSerializer(new DesensitizeSerializer(strategy))` 当 `DesensitizeSerializer extends JsonSerializer<String>` → 编译报"无法转换为 JsonSerializer<Object>"
- ✅ 两点：① `assignSerializer` **返回 void**、原地改写 writer（不是 builder 风格），先 `assignSerializer` 再 `set` 回列表；② 形参是 `JsonSerializer<Object>`，自定义 `JsonSerializer<String>` 要 `@SuppressWarnings("rawtypes") (JsonSerializer) cast` raw 转换（Jackson 惯例，运行期只 writeString 不依赖协变）
- **为什么**：`BeanPropertyWriter.assignSerializer` 签名 `void` 且要 `JsonSerializer<Object>`；不 raw 转换泛型编译不过。具体序列化器类名按项目实际。

### 脱敏 ThreadLocal：必须 API 封闭 try-finally

> 体系见 `java:java-sensitive-data`。
- ❌ `DesensitizeContext` 暴露 `set/remove` 给外部，业务忘了 finally 清理 → Tomcat 线程池复用、后续请求误判"跳过脱敏"致数据泄漏
- ✅ 只暴露 `runWithoutDesensitize(Runnable)` / `(Supplier<T>)`，内部 `try { set(TRUE); task.run(); } finally { remove(); }` 强制清零；**不**暴露 set/remove
- **为什么**：ThreadLocal 泄漏是开关类最危险的坑，API 封闭从源头杜绝。具体类名按项目实际。

## Spring Boot 装配

### optional 依赖不传递 + 须叠 @ConditionalOnBean

> 体系见 `java:java-autoconfigure`。
- ❌ 模块 A 依赖模块 B 标 `<optional>true</optional>`，而 A 的配置类构造注入了 B 的 Bean → 下游经传递拿不到 B 的 jar → 启动 `ClassNotFoundException`
- ❌ 只标 `@ConditionalOnClass(X.class)` 就装配依赖 X 的 Bean → 类路径有 X 的 jar 但未满足装配条件（如 X 的 Bean 惰性装配、缺配置项不创建）→ 注入不存在的 Bean 失败启动
- ✅ ① 装配级硬依赖（配置类注入 Bean）的模块依赖**不标 optional**（必依赖传递）；仅"用几个类、缺了不崩"的才 optional。② 装配 Bean 时条件不只看类在不在，要看 Bean 在不在：`@ConditionalOnClass(X.class)` + `@ConditionalOnBean(X.class)` 叠加，类在且 Bean 在才装配
- **为什么**：`optional` 依赖不传递给下游；`@ConditionalOnClass` 只判断类在类路径（jar 在），不判断容器里有没有 Bean——惰性装配的 Bean 有 jar 无 Bean 时会踩坑。两种坑都导致"类在/Bean 不在"的装配失败。具体类名/模块名按项目实际。写公共库/starter 的完整装配规范（姿势三档/守卫铁律/注册/SPI）见 `java:java-autoconfigure`。

### 幂等防连点：RBucket.trySet、mock 用 doReturn

> 体系见 `java:java-concurrency-guard`。
- ❌ 防用户连点重复提交用 `@DistributedLock`（方法结束 `finally` 释锁 + watchdog 续期）——第一次返回后锁立刻释放，连点的第二次能立即拿锁再次落库，防不住
- ✅ 幂等用 Redisson `RBucket.trySet(value, ttl, unit)`（= Redis `SET NX EX`，**无 watchdog、TTL 内不主动释放、到期自然失效**），写固定 TTL token、方法结束不释。防超卖用 lock、防连点用 idempotent（两包互补，需同时防可两注解叠加）
- ❌ 测试 mock `RBucket<String> bucket` 时 `when(redissonClient.getBucket(k)).thenReturn(bucket)` 编译报「RBucket<String> 无法转换为 RBucket<Object>」——`getBucket` 返回 `RBucket<Object>`，泛型不协变
- ✅ 用 `doReturn(bucket).when(redissonClient).getBucket(k)` 绕过编译期类型检查（`doReturn` 形参是 Object）
- **为什么**：lock 是短持有锁防并发、idempotent 是长持有 token 防抖动，语义不同不可互相替代（`RLock` 方法返回即释防不住「返回后立即二次提交」）。具体存储类名按项目实际。

## Maven / 构建

### ecj 病桩 class 污染 target/classes（"bean 找不到但源码明明有"）

- ❌ 报 `required a bean of type 'XxxConverter' that could not be found`，源码 / MapStruct 生成的 `.java` / `target/classes` 里的 `.class` 都看着正常，就直接怀疑 ComponentScan / MapperScan 配置、去改注解包路径
- ✅ 先用 `javap -v target/classes/.../XxxImpl.class | grep -iE 'Unresolved|MissingTypes|InconsistentHierarchy|cannot be resolved'` 查 **ecj 病桩标记**：三标记任一命中 = 这个 class 是 Eclipse 编译器(ecj)编译失败时产出的占位 class（方法体是 `ldc "Unresolved compilation problem..."` 抛 Error、带 `@Component` 但类型层级断裂）。
  - 这种 case 下 `mvn package` 增量编译跳过它、把脏 class 打进 jar，Spring 注册时类型不匹配 → bean 找不到。
- ✅ 修复：`mvn clean compile -pl <模块> -am`（强制 javac + mapstruct-processor 重新生成正常 impl）→ `javap -v` 验证无三标记 → 重新部署。**`clean` 是关键**，不 clean 增量编译跳过脏 class
- ✅ 防复发：项目部署脚本在 package 前必调 clean（重试+rm -rf 兜底+失败 die，按项目实际脚本），走脚本的构建 = clean 已自动做；真正风险是绕过脚本用 IDE 直接 Build Image（用 IDE ecj 增量编译的脏 target/classes 打包），故构建镜像一律走项目部署脚本，无需改脚本
- **为什么**：IDE 的 ecj 增量编译在类型未解析时仍生成带 `@Component` 的占位 class 写进 `target/classes`，绕过脚本的 clean 直接 `docker build` 会把脏 class 打进 jar。难诊断因为源码正常、`.java` 正常、`.class` 文件存在且带注解——只有反编译看常量池才发现是病桩。典型场景：某 Controller 注入 MapStruct converter 失败、容器 crash-loop，根因是镜像构建绕过了脚本（脚本已防）；走部署脚本重新部署即修。
- **补充新根因（非 IDE，Maven build 本身随机）**：即使走部署脚本（clean 已做），`mvn package` 仍偶发产出坏桩——根因有二：
  - ① **worktree 含完整子模块 pom 副本污染 Maven reactor**（Maven 扫到导致类解析歧义）→ 删 worktree 缓解。
  - ② **maven-compiler-plugin 3.11.0 + MapStruct 编译竞态**（generated-sources 与主源码编译顺序不保证，主源码未编译完时 MapStruct 已生成坏桩）→ 随机复现，**重试 build 可解**（`for i in 1..5; do mvn package; javap 查 stub; 好则 break; done`）。
  - 根治建议：父 pom maven-compiler-plugin 加 `<proc>full</proc>` 强制注解处理与编译顺序。
  - 诊断：`javap -v target/classes/.../*Impl.class | grep -cE 'Error|Unresolved'`，>0 即坏桩。

## Checklist（编码中即时对照）

- [ ] `import` 全 `jakarta.*` 非 `javax.*`（Spring Boot 3/4）。
- [ ] 校验在**方法参数级**标 `@Valid`，未在类上标 `@Validated`；枚举入参标了项目自定义注解（如 `@EnumValue`），未手写。
- [ ] 单测引 `org.junit.jupiter`（JUnit Jupiter 6），未引 junit4 的 `org.junit.Test`。
- [ ] 未用 `saveOrUpdate`，create / update 拆开；清空字段用 `lambdaUpdate().set(字段, null)`，未靠 `updateById` + setField(null)；XML 加密列显式带 typeHandler。
- [ ] 枚举带 code + label，未存 `name()`。
- [ ] javadoc 多行（`/**` `*/` 各占一行），无单行 `/** */`、无行尾 `//`。
- [ ] Long id 类字段 String 序列化，未直出 JSON number。
- [ ] 底层模块未引用上层模块（无循环依赖）；数据清理 / purge 未写进业务代码（Mapper 空）。
- [ ] 网关 WebFlux 排除了 `tomcat-embed-core`。
- [ ] 框架常量 IDE 补全未凭记忆；传 null 字面量已强转类型。
- [ ] 字符串判空用 commons-lang3 `StringUtils`、集合判空用 Spring `CollectionUtils`，未引 hutool。
- [ ] MQ 消费者非法数据 try-catch 跳过 + warn，未抛业务异常。
- [ ] 脱敏 ThreadLocal 用 `runWithoutDesensitize` 封闭，未暴露 set/remove。
- [ ] 装配级硬依赖未标 optional；惰性 Bean 装配叠了 `@ConditionalOnBean`；幂等防连点用 `RBucket.trySet` 未用 `RLock`。
- [ ] "bean 找不到但源码正常" 先 `javap -v` 查 ecj 病桩标记，未急着改 ComponentScan。
