---
name: java-autoconfigure
description: "Spring Boot 自动装配与公共库（starter/base 模块）编写规范。当用户要「写 starter、公共库/base 模块、@AutoConfiguration、@ConditionalOnClass、加依赖即生效、opt-in 惰性装配、封装第三方库、AutoConfiguration.imports、optional 依赖不传递、NoClassDefFoundError 装配失败」，或 review 公共库/starter 装配代码时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# Spring Boot 自动装配与公共库规范

> 基建类名约定：`LockAutoConfiguration`、`RedissonAutoConfiguration`、`SpelKeyParser`、`IdempotentUserResolver` 是团队 base 库的类名，其他项目按等价基建替换。agent 运行时先 Grep 项目现有的 starter 和装配类，确认已经有什么，不假设项目有某个类。

## 一、什么时候抽公共库模块

一段能力被两个以上服务复用（统一响应、锁、脱敏、文件存取等），而且不含业务规则，才抽成模块，各服务经传递依赖引入。

库要保持纯净，有三条红线：

- 不拽业务。库只认通用契约（比如 objectKey），不耦合任何业务实体或表。
- 不拽多余的栈。引依赖只引能力必需的 artifact。比如非 web 库注册 Jackson 模块时，用 `@Bean InitializingBean` 调 `registerModule(...)`；禁 `JsonMapperBuilderCustomizer`，它会把 spring-web 拽进非 web 服务。
- 平级模块互不依赖。能力正交的两个库（脱敏、加密）平级独立，同需两者时消费方各引，禁互相 import 制造耦合。

库内的 Bean 不用 `@Autowired` 字段注入，Bean 方法直接 `new` 加构造参数注入，见第八节。

## 二、装配姿势三档

| 档 | 语义 | 适合 |
| --- | --- | --- |
| 默认装配 | 加依赖即生效，`enabled=false` 关 | 无害且预期人人要用的能力（锁、脱敏、日志切面） |
| 惰性装配 | 按配置键触发，没配就不装配 | 重依赖、可能不接的能力（MQ、SSO） |
| @Enable 注解 | 宿主启动类显式声明才开 | 影响面大、要求宿主知情的能力（SSO 登录分支） |

```java
// 默认装配
@ConditionalOnProperty(prefix = "nexusops.x", name = "enabled", havingValue = "true", matchIfMissing = true)
// 惰性装配
@ConditionalOnProperty(prefix = "rocketmq", name = {"name-server", "producer.group"})
// @Enable 注解
@EnableXxx // 内含 @Import
```

- 惰性装配的条件要和第三方 auto-config 的装配条件对齐，别自家条件比第三方还松。
- 默认装配也必须有总开关（`enabled`，缺省 true），给消费方一条不拆依赖的关闭路径。
- `matchIfMissing` 的语义（缺省启还是缺省停）写进类 javadoc，别让消费方猜。
- 关闭后门面 Bean 不存在、消费方注入会失败，这是预期行为，提示未启用，优于静默降级。
- 决定自建模块时，必读 [autoconfigure-templates.md](references/autoconfigure-templates.md)，里面有模块骨架和四守卫装配类骨架。项目已有等价 starter 时，不加载该文件，也不复用模板。

## 三、条件守卫的四条铁律

### 1. 模块级 @ConditionalOnClass 守门

```java
@AutoConfiguration
@ConditionalOnClass({RedissonClient.class, ProceedingJoinPoint.class})   // 类路径无 Redisson/AOP 整模块不装配
@ConditionalOnProperty(prefix = "nexusops.lock", name = "enabled", havingValue = "true", matchIfMissing = true)
public class LockAutoConfiguration { ... }
```

类路径没有这个类时整模块跳过，不触发 `NoClassDefFoundError`。守卫的类就是本模块硬依赖的第三方类型。

### 2. 类在不等于 Bean 在，引用 Bean 要叠 @ConditionalOnBean

这是 base-mq 踩过的坑：`@ConditionalOnClass(RocketMQTemplate.class)` 只说明 jar 在类路径，可 rocketmq-spring 是配了 `producer.group` 才有 `RocketMQTemplate` Bean。纯消费者服务有 jar 没 Bean，本模块装配引用它的 Bean 时就失败。

所以装配的 Bean 依赖「别的 auto-config 可能不装配的类型」时，条件不能只看类在不在：

```java
@ConditionalOnClass(ClientRegistration.class)      // ① 类路径有 oauth2-client
@ConditionalOnBean(TokenManager.class)             // ② 容器里确实有依赖的 Bean
@ConditionalOnProperty(name = "nexusops.auth.sso.enable", havingValue = "true")  // ③ 显式开关
```

### 3. 多重守卫按需叠加，缺一不可

「不配置就零装配」的能力，守卫要同时覆盖三类前提：类在（依赖引了）、Bean 在（依赖装配了）、开关开了（宿主要求）。只有其中一两个，都会漏一种「引了依赖但起不来」的组合。

### 4. 装配级硬依赖不标 optional

装配级硬依赖是本模块 `@Bean` 方法签名或字段直接引用的类型（比如 WebMvcConfig 注入拦截器）。它标成 optional 的后果是下游经传递拿不到 jar，运行期 `ClassNotFoundException`。只有「用几个类、缺了不崩」的（文档注解、可选指标）才标 optional，而且配 `@ConditionalOnClass` 或 `ObjectProvider` 兜底。

## 四、注册与配置绑定

- 注册文件在 `src/main/resources/META-INF/spring/` 下，一行一个全限定类名，文件名固定为 `org.springframework.boot.autoconfigure.AutoConfiguration.imports`。按装配顺序排列，被依赖的在前，比如 RedissonAutoConfiguration 在 LockAutoConfiguration 前面。装配不走 spring.factories，那里只剩 `EnvironmentPostProcessor` 这类非装配入口在用。
- 装配类用 `@AutoConfiguration`，不是 `@Configuration`。纯 `@Import` 触发的入口配置可以用 `@Configuration(proxyBeanMethods = false)` 省 CGLIB 代理。
- 配置绑定用 `@EnableConfigurationProperties(XxxProperties.class)`，属性类标 `@ConfigurationProperties(prefix = "nexusops.<module>")`。总开关 `enabled` 和业务参数都进 Properties 类，不散落 `@Value`。
- 前缀命名用 `<组织/项目>.<模块>.*`，模块名和 artifactId 对齐，别跨模块抢前缀。

## 五、每个提供的 Bean 标 @ConditionalOnMissingBean

库提供的每个 Bean 都标 `@ConditionalOnMissingBean(Xxx.class)`，这是给下游的覆盖点：

```java
@Bean
@ConditionalOnMissingBean(SpelKeyParser.class)      // 下游可整体换掉
public SpelKeyParser spelKeyParser() { return new SpelKeyParser(); }

@Bean(destroyMethod = "shutdown")                    // 资源型 Bean 声明销毁钩
@ConditionalOnMissingBean(RedissonClient.class)      // 下游接哨兵/集群时自定义覆盖
public RedissonClient redissonClient(LockProperties properties) { ... }
```

- 资源型 Bean（连接、客户端）必须声明 `destroyMethod`（比如 Redisson 的 `shutdown`），防泄漏。
- 不标 MissingBean 的 Bean 是「强制实现」，只给真正不允许覆盖的（比如切面主链路）留这种硬 Bean，并在 javadoc 说明缘由。

## 六、SPI 接口、Noop 兜底与可选协作

- SPI 三件套：扩展点接口（比如 `IdempotentUserResolver`）、默认或 Noop 实现、可选配置类。`NoopUserResolver` 恒返 null，依赖不在类路径时兜底。可选配置类在依赖在类路径时用 `@ConditionalOnClass` 装配真实实现，覆盖 Noop。
- 可选协作者用 `ObjectProvider<T>` 注入，加 `getIfAvailable()` 判空，不用 `@Autowired(required=false)` 老写法。协作者不在时安全跳过，不拽硬依赖。
- 复用还是复制，看依赖方向。兄弟模块已有等价轮子（SpEL 解析器）时，单向依赖可以复用（idempotent 复用 lock 的 `SpelKeyParser`）；复用会成环就自带一份（ratelimit 和 lock 互不依赖，各自带 SpEL 解析器）。判据一句话：依赖方向成环就复制，不成环就复用。

## 七、第三方库封装

- 把 auto-config 包成「加依赖即用」：在自己的 `@AutoConfiguration` 上 `@Import` 第三方类，把第三方要求的 `@EnableXxx` 吞进库里，消费方不必再标（file-storage 包 x-file-storage 就是这么做的）。
- 裸库还是 starter，要取舍。第三方的 starter 如果锁死 Spring Boot 版本（parent 钉死）或拽进冲突的传递依赖，就改引裸库自己装配。冲突例：同时有 Lettuce。Redisson 裸库就是为了避开 starter 的 Boot 版本耦合和 data-redis 冲突。
- pom 要收窄，只引能力必需的 artifact，可选后端 SDK（云存储各家 SDK）标 optional 或 provided，不拽入。消费方用哪个显式引哪个。
- 传递进来的第三方内部依赖（比如 x-file-storage 带 hutool-core）不构成「项目可用 hutool」，本库代码仍禁 import。

## 八、可测性

- 抽操作接口：外部交互（锁操作、token 存取）抽成 `LockOperator`、`TokenStore` 接口，实现类只做协议适配。单测 mock 接口即可，不起真实中间件。
- Bean 方法直 new 加构造注入：装配类不写字段 `@Autowired`，`@Bean` 方法 `new XxxImpl(依赖...)`。构造期固定依赖，可测、无循环注入风险。

## 收尾门

写或改公共库模块与装配类后，只查正文推不出或最易漏的几项：

- 档位三选一落对了。
- 守卫覆盖三前提：类在、Bean 在、开关开。
- 注册文件 `AutoConfiguration.imports` 就位，被依赖的装配类排在前面。
- 每个提供的 Bean 标了 `@ConditionalOnMissingBean`，资源型 Bean 带 `destroyMethod`。
- 配置全进 Properties 类，扩展点三件套齐了。

## 失败 fallback

| 现象 | 动作 |
| --- | --- |
| 第三方 starter 版本冲突或不存在 | 改裸库自装配，见第七节 |
| 类路径有 jar 无 Bean | 叠 `@ConditionalOnBean`，见第三节 |
| 配置键未生效 | 查 Properties 前缀和 `matchIfMissing` 语义 |

输入需求或现有 starter，产出模块骨架、imports 文件、Properties 和单测。
