# Java 后端通用踩坑（反模式清单）

> 跨项目公共陷阱骨架。项目专属类（base 包异常构造、特定权限注解、特定缓存类、TypeHandler）不在本文件，agent 运行时 Grep 项目现状按既有模式写；项目专属陷阱由 `/project:new` 探索提取到项目 `.claude/rules/known-bad-patterns.md`。

## Spring Boot 3/4 / jakarta：包名与依赖迁移

### javax 换 jakarta

- 反例：`import javax.validation.constraints.NotNull;`、`javax.servlet.*`。
- 正例：`import jakarta.validation.constraints.NotNull;`。
- 踩坑：Boot 3/4 无 `javax.*` 命名空间，编译直接报错。

### Boot 4 starter 换名

- 反例：新项目继续写 `spring-boot-starter-web` / `-json` / `-aop`。
- 正例：`spring-boot-starter-webmvc` / `-jackson` / `-aspectj`。
- 踩坑：旧名只是 deprecated 别名，新代码用旧名即迁移债。

### Boot 4：Jackson 3 包名与 API 断层

- 反例：沿用 `com.fasterxml.jackson.databind.ObjectMapper` 及按 Jackson 2 API 写的序列化器。
- 正例：Boot 4 默认 Jackson 3，核心包在 `tools.jackson.databind.*`（具体类路径以 Jackson 3 javadoc 为准）；注解仍在 `com.fasterxml.jackson.annotation`；定制器换代 `Jackson2ObjectMapperBuilderCustomizer` → `JsonMapperBuilderCustomizer`。
- 踩坑：跨大版本迁移，`ObjectMapper` 自定义 Bean、多态序列化器、`RedisSerializer` 要逐个验；混引 Jackson 2 兼容模块会代际错位。
- 关联：序列化约定见 `java:java-api-design`；Redis 序列化器双代对照见 `java:redis-cache`（references/redis-cache-legacy.md）。

### Boot 4 / Framework 7：HTTP 客户端换代

- 反例：新代码用 `RestTemplate` / `RestTemplateBuilder` / `RestTemplateCustomizer`，集成测试用 `TestRestTemplate`。
- 正例：同步调用统一 `RestClient`（注入 `RestClient.Builder`），集成测试用 `RestTestClient`。
- 踩坑：RestTemplate 全家在 Framework 7.1 正式废弃，Boot 4.2 同步废弃配套设施，移除排在 Framework 8.0；新代码用即迁移债。

### Boot 4：MyBatis-Plus 包路径迁移

- 反例：`import com.baomidou.mybatisplus.extension.service.IService;`、`ServiceImpl`。
- 正例：3.5.17+ 用 `com.baomidou.mybatisplus.spring.service.IService` 与 `...service.impl.ServiceImpl`；依赖换 `mybatis-plus-spring-boot4-starter`。
- 踩坑：boot4 starter 随包路径重构，旧路径无兼容类，编译直接失败；boot3 starter 在 Boot 4 不装配。

## 校验与文档

### 禁类级 @Validated，参数校验用方法参数级 @Valid

- 反例：Controller 类上标 `@Validated`，想触发 `@RequestParam` 的 `@Min` 等方法级校验。
- 正例：GET 对象绑定在方法参数标 `@Valid`（`page(@Valid XxxQueryRequest req)`），走 `BindException` 返 400 + 字段错误；POST `@RequestBody` 在方法参数标 `@Valid` / `@Validated`，走 `MethodArgumentNotValidException`。
- 踩坑：类级 `@Validated` 会让该类所有方法的 `@RequestParam` / `@PathVariable` 都走 `ConstraintViolationException`，范围误伤、语义错位。
- 项目惯例：校验一律方法参数级标 `@Valid`（`@RequestBody` 可叠 `@Validated`）；全局异常处理器按项目实际类名 Grep（如 `GlobalExceptionHandler`），已统一返业务错误码 + 字段错误。

### junit4 是死配置，实际用 JUnit Jupiter

- 反例：`import org.junit.Test;`、`@RunWith`（受父 pom junit4 版本属性误导，按项目实际）。
- 正例：`import org.junit.jupiter.api.Test;`、`@ExtendWith(MockitoExtension.class)`（经 `spring-boot-starter-test` 引入）。
- 踩坑：junit4 的 `@Test` 默认不被 surefire 执行（需 vintage-engine 才识别）；pom 里的 junit4 版本属性是模板残留、无依赖引用。写法见 `java:junit`。

### 禁手写防御性校验，用项目自定义校验注解（若有）

- 反例：Request 字段手写 `@Pattern` 校验手机号 / 身份证；Service 里手写 `if (!Arrays.asList(0,1,2).contains(gender))`；散落手写密码强度正则。
- 正例：web 层入参用项目自定义注解（`@Phone` / `@IdCard` / `@Gender` / `@EnumValue(enumClass = XxxEnum.class)` / `@Password` / `@Url` / `@DateTime` / `@NoSpaces` / `@LongRange` / `@Distinct`，按项目实际；邮箱用内置 `@Email`）。详见 `java:java-validation`。
- 踩坑：手写正则漏边界（身份证漏校验码、手机号漏第二位 3-9）、枚举新增要改多处；项目注解已覆盖边界（`@IdCard` 走 GB 11643 三步校验、`@EnumValue` 反射读 `getCode()` 自适应 Integer / String）。
- 枚举入参一律标 `@EnumValue`，与 Jackson `@JsonCreator` 两道闸（防御深度）。
- 注：`@EnumValue` 若只有 `enumClass()` 属性、无 `value()`，必须显式写 `@EnumValue(enumClass = Xxx.class)`，简写编译不过（按项目实际注解 API）。

### springfox 注解混入 Boot 3/4

- 反例：Controller / 模型标 `@Api` / `@ApiOperation` / `@ApiModel`，或引 `springfox-swagger2` / `springfox-boot-starter`。
- 正例：统一 OpenAPI3 注解 `@Tag` / `@Operation` / `@Schema` + `springdoc-openapi-starter-webmvc-ui`（Boot 4）。
- 踩坑：springfox 在 jakarta 下停止维护起不来；两套注解并存时扫描器只认一套，另一套是死注解。文档注解纪律见 `java:java-api-doc`。

### 生产忘关文档页（接口清单泄漏）

- 反例：prod profile 没关文档，swagger-ui 与 `/v3/api-docs` 生产可匿名访问。
- 正例：prod 双开关 `springdoc.api-docs.enabled: false` + `springdoc.swagger-ui.enabled: false`，文档只在 dev / local 开。
- 踩坑：文档页等价于把全部接口路径与参数结构递给攻击者侦察；只关 UI 会留下可直读的 JSON 契约。配置口径见 `java:java-api-doc`。

## 持久化（MyBatis-Plus）

### 禁用 saveOrUpdate

- 反例：一个 `service.saveOrUpdate(entity)` 同时处理新增和更新。
- 正例：create 与 update 在 domain / infra / biz / web 全层拆开，权限码 `add` / `edit` 精确对应。
- 踩坑：混用致权限边界模糊、审计不清；标签 upsert 是唯一例外。

### 清空字段须 lambdaUpdate 显式 set null

- 反例：`entity.setField(null); service.updateById(entity);`，以为清空了字段，实际 NOT_NULL 策略跳过 null，字段原值保留。
- 正例：`lambdaUpdate().eq(归属字段).isNull(回收站).set(Po::getField, null).update();` 显式绕过 NOT_NULL 策略；DDL `NOT NULL` 列同步放开 NULL 或置语义值（如 `0` / `ORIGINAL`）。
- 踩坑：MyBatis-Plus 默认 `FieldStrategy.NOT_NULL`，「断开引用清空字段」场景（软删后清 originId）必踩。参考项目内已有清空字段的 repo impl（按项目实际类名与字段）。

### 加密 TypeHandler + XML 动态 SQL：必须显式 typeHandler

> 体系见 `java:java-sensitive-data`。

- 反例：XML `<if>` 里 `#{phone}` 不带 typeHandler，写明文、绕过 `@TableField(typeHandler=EncryptTypeHandler.class)`。
- 正例：XML 动态 SQL 显式 `#{phone, typeHandler=EncryptTypeHandler}`；推荐走 MyBatis-Plus LambdaQueryWrapper（TypeHandler 自动生效）。`MetaObjectHandler` 自动填充不冲突（填审计字段，不碰加密列）。
- 踩坑：`@TableField(typeHandler=...)` 只对 MP 自动生成的 SQL 生效，手写 XML 不带则走默认 StringHandler 写明文。类名按项目实际。

## 设计 / 编码约定

### 业务枚举必须 code+label

- 反例：`public enum Status { ACTIVE, INACTIVE }` 裸枚举，DB / JSON 存 `name()`。
- 踩坑：`name()` 耦合代码标识，重命名即灾难。结构与边界转换见 [enum-convention.md](enum-convention.md)。

### 业务代码不做数据清理

- 反例：应用内 `@Scheduled` 清理过期数据、purge 逻辑写进 Mapper / Service。
- 正例：业务代码只管业务；数据保留 / 清理策略归 DBA，Mapper 不写清理 SQL。
- 踩坑：保留多久、是否归档是运维决策，不归应用管。

## 注释规范

### 注释禁单行 / 禁行尾

- 反例：`/** 单行 javadoc */`（含字段级）、`int x = 1; // 初始化`。
- 正例：javadoc 一律多行，`/**` 与 `*/` 各自独占一行；方法内单行注释在被注释语句上方另起一行用 `//`，多行用 `/* */`：

```java
/**
 * Redis 命名空间
 */
private static final String NAMESPACE = "acl";
```

- 踩坑：仓内强惯例；单行 `/** xxx */` 在字段上最易被误用。命名注释详见 [java-code-style.md](java-code-style.md)。
- 扫描边界（grep 统计时排除，勿误改）：
  - javadoc `<pre>` 示例块内的 `//`：文档示例代码，非真实注释。
  - 字符串字面量内的 `//`：不是注释。
  - builder / 流式链里的对齐行尾注释：仍属违规，但改法是整块字段说明整合到链上方一两行注释，不逐调用挪上去。
  - 已是多行的 javadoc 与空 `/** */` 不在单行统计内。

### 注释复述代码 / 签名（零增量）

- 反例：`catch` 里写 `// 继续尝试下一个格式`（变量名 `ignored` 已自明）；`@param name 名称`；javadoc 首句只是方法名中文直译；类 javadoc 写「对应 xxx 表」；字段 javadoc 只写「主键 ID」。
- 正例：注释写代码看不出来的信息。空 catch 靠变量名自明不写注释，确要写就写兜底契约；`@param` 写格式 / 值域 / 单位 / 可空性及空值语义；方法注释写边界与失败语义；ORM 字段只写来源表、值域、约束。
- 踩坑：门禁只查「有没有」（C 门），评审查「有没有增量」（S4 / S7 / S8，条文见 [java-comment-standard.md](java-comment-standard.md)）。

## 序列化约定

### Snowflake ID 序列化 String

- 反例：Vo 用 `Long id` 直接 Jackson 序列化，输出 JSON number，前端丢精度。
- 正例：全局 Long → String 序列化（`@JsonSerialize` 或 Jackson 全局模块）；前端 id 类型用 `string`，URL 参数与比较直接用 string。
- 踩坑：19 位雪花 ID 超 JS `Number.MAX_SAFE_INTEGER`（2^53），前端 Number 截断后 id 不匹配。存量 Long id 字段是已知债，新增 id 类字段一开始就 String 序列化。

## 分层 / 模块依赖

### 模块依赖单向，禁循环

- 反例：底层模块（base / foundation）引用上层模块（common / business）的类。
- 正例：跨层调用迁调用方到上层侧，底层不依赖上层、保持无业务语义。
- 踩坑：Maven 模块依赖单向，反向引用循环依赖、编译失败。DDD 分层详见 `java:ddd-code-style`。

### DDD 四层 pom 照抄调用链（domain→infra 成环，P0）

- 反例：多模块 pom 照调用链写 `web→biz→domain→infra`（domain 依赖 infra、infra 零依赖）。
- 正例：编译依赖 web→biz→domain、infra→domain（infra 实现 domain 的 Repository 接口必须依赖它）；web 启动模块依赖 biz+domain+infra 组装；domain 零兄弟依赖。
- 踩坑：「domain 调 infra」是运行时经接口的调用方向，不是编译依赖方向。完整正误对照见 `java:ddd-code-style` 的 references/module-dependency.md。

## Spring / WebFlux / 网关

### 网关 WebFlux 必须排除 tomcat-embed-core

- 反例：只设 `spring.main.web-application-type=reactive`。
- 正例：pom 排除 `tomcat-embed-core` + 设 `web-application-type=reactive`。
- 踩坑：不排除会触发 `ServletWebServerFactory` 起 Tomcat，WebFlux 路由失效。

### path 变量提取常量名

- 反例：`HandlerMapping.URI_TEMPLATE_ATTRIBUTES`（凭记忆写错）。
- 正例：`HandlerMapping.URI_TEMPLATE_VARIABLES_ATTRIBUTE`（IDE 自动补全）。
- 踩坑：常量名长易记错；`PathContainer` 在 `org.springframework.http.server`。框架常量一律 IDE 补全。

## 工具选择

### 禁用 hutool

- 反例：`import cn.hutool.core.util.StrUtil;`，或 pom 引 `hutool-all`。
- 踩坑：引入即拉入 JWT / 加密 / HTTP 等无关能力，违背工具最小化。替身与选用优先级见 [util-selection.md](util-selection.md)。

## MQ

### MQ 消费者禁抛业务异常

- 反例：`onMessage` 里 `Long.parseLong(userId)` 等解析 / 校验失败直接抛异常。
- 正例：try-catch 跳过非法数据并记 warn 日志，合法项正常处理；全非法则整批跳过不抛。
- 踩坑：RocketMQ 消费者抛异常触发默认 16 次重试后进死信，单条非法数据拖垮整批。日志规范见 `java:java-logging`。

## Java 语言 / 编译

### 重载方法传 null 字面量歧义

- 反例：`someUtil.destination(topic, null)`，同时存在 `destination(String,String)` 与 `destination(String,MessageSendOptions)` 两重载。
- 正例：强转 `destination(topic, (MessageSendOptions) null)`，或用类型化变量传入。
- 踩坑：null 字面量同时匹配多个引用类型重载，编译器报「引用不明确」；测试或直接传 null 字面量时易踩。

### Jackson BeanSerializerModifier：assignSerializer

> 体系见 `java:java-sensitive-data`。

- 反例：`writer.assignSerializer(new DesensitizeSerializer(strategy))`，当 `DesensitizeSerializer extends JsonSerializer<String>` 时编译报无法转换为 `JsonSerializer<Object>`。
- 正例：`assignSerializer` 返回 void、原地改写 writer，先改再 set 回列表；形参是 `JsonSerializer<Object>`，自定义 `JsonSerializer<String>` 要 raw 转换（Jackson 惯例，运行期只 writeString 不依赖协变）。
- 踩坑：`BeanPropertyWriter.assignSerializer` 签名 void 且要 `JsonSerializer<Object>`，不 raw 转换泛型编译不过。序列化器类名按项目实际。

### 脱敏 ThreadLocal：必须 API 封闭 try-finally

> 体系见 `java:java-sensitive-data`。

- 反例：上下文类暴露 `set` / `remove` 给外部，业务忘 finally 清理。
- 正例：只暴露 `runWithoutDesensitize(Runnable)` / `(Supplier<T>)`，内部 try-finally 强制清零，不暴露 set / remove。
- 踩坑：Tomcat 线程池复用，ThreadLocal 泄漏后后续请求误判「跳过脱敏」致数据泄漏；API 封闭从源头杜绝。类名按项目实际。

## Spring Boot 装配

### optional 依赖不传递 + 须叠 @ConditionalOnBean

> 体系见 `java:java-autoconfigure`。

- 反例一：模块 A 依赖 B 标 `<optional>true</optional>`，而 A 的配置类构造注入 B 的 Bean，下游经传递拿不到 B 的 jar，启动 `ClassNotFoundException`。
- 反例二：只标 `@ConditionalOnClass(X.class)` 就装配依赖 X 的 Bean；类路径有 X 的 jar 但 Bean 惰性装配或缺配置项未创建，注入失败启动。
- 正例：装配级硬依赖（配置类注入 Bean）不标 optional；「用几个类、缺了不崩」的才 optional。装配条件叠 `@ConditionalOnClass(X.class)` + `@ConditionalOnBean(X.class)`，类在且 Bean 在才装配。
- 踩坑：optional 不传递；`@ConditionalOnClass` 只判类在类路径，不判容器里有没有 Bean。完整装配规范见 `java:java-autoconfigure`。

### 幂等防连点：RBucket.trySet、mock 用 doReturn

> 体系见 `java:java-concurrency-guard`。

- 反例：防连点重复提交用 `@DistributedLock`（方法结束 finally 释锁 + watchdog 续期）。第一次返回后锁立刻释放，连点的第二次能立即拿锁再次落库，防不住。
- 正例：幂等用 Redisson `RBucket.trySet(value, ttl, unit)`（即 Redis `SET NX EX`，无 watchdog、TTL 内不主动释放、到期自然失效），写固定 TTL token、方法结束不释。防超卖用 lock、防连点用 idempotent，需同时防可两注解叠加。
- mock 陷阱：`when(redissonClient.getBucket(k)).thenReturn(bucket)` 编译报「RBucket<String> 无法转换为 RBucket<Object>」（泛型不协变）；用 `doReturn(bucket).when(redissonClient).getBucket(k)` 绕过编译期类型检查。

## Maven / 构建

### ecj 病桩 class 污染 target/classes（bean 找不到但源码明明有）

- 症状：报 `required a bean of type 'XxxConverter' that could not be found`，源码、MapStruct 生成的 `.java`、target 里的 `.class` 都看着正常。
- 先查病桩再改配置，别直接怀疑 ComponentScan / MapperScan：

```bash
javap -v target/classes/.../XxxImpl.class | grep -iE 'Unresolved|MissingTypes|InconsistentHierarchy|cannot be resolved'
```

- 三标记任一命中 = Eclipse 编译器（ecj）编译失败产出的占位 class（方法体抛 Error、带 `@Component` 但类型层级断裂）。`mvn package` 增量编译会跳过它并把脏 class 打进 jar，Spring 注册时类型不匹配。
- 修复：`mvn clean compile -pl <模块> -am`（强制 javac 与 mapstruct-processor 重新生成正常 impl），再 `javap -v` 验证无三标记，重新部署。clean 是关键，不 clean 增量编译跳过脏 class。
- 防复发：构建镜像一律走项目部署脚本（package 前必调 clean，按项目实际脚本）；真正风险是绕过脚本用 IDE 直接 Build Image。
- 补充新根因（走脚本仍偶发坏桩，Maven 侧随机）：
  - worktree 含完整子模块 pom 副本污染 Maven reactor（类解析歧义），删 worktree 缓解。
  - maven-compiler-plugin 3.11.0 + MapStruct 编译竞态（generated-sources 与主源码编译顺序不保证），重试 build 可解；根治是父 pom 加 `<proc>full</proc>` 强制注解处理顺序。
  - 诊断命令：`javap -v target/classes/.../*Impl.class | grep -cE 'Error|Unresolved'`，大于 0 即坏桩。
