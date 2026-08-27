---
name: java-autoconfigure
description: Spring Boot 自动装配与公共库（starter/base 模块）编写规范：装配姿势三档（默认装配 matchIfMissing / 惰性装配 opt-in / @Enable 注解）、条件守卫铁律（@ConditionalOnClass 只判类路径、装配引用的 Bean 须叠 @ConditionalOnBean、多重守卫、硬依赖不标 optional）、Boot 3 用 AutoConfiguration.imports 注册（不是 spring.factories）、每个提供的 Bean 标 @ConditionalOnMissingBean 给下游覆盖点、EnvironmentPostProcessor 默认值注入、SPI 接口 + Noop 兜底、第三方库封装（@Import 包 auto-config、裸库 vs starter）、库纯净性（不拽 web 栈、平级模块互不依赖）、抽操作接口便于单测。当用户要「写 starter、写公共库 / base 模块、自动装配、@AutoConfiguration、@ConditionalOnClass、@ConditionalOnBean、@ConditionalOnMissingBean、@EnableConfigurationProperties、加依赖即生效、opt-in 惰性装配、封装第三方库、AutoConfiguration.imports 怎么写、下游 Bean 覆盖默认装配、optional 依赖不传递、NoClassDefFoundError 装配失败」，或 review 公共库 / starter 装配代码时使用。不要用于：业务应用内的普通 @Configuration / @Component 配置类（项目内配置不是库）、异常体系与错误响应（查 java:java-error-handling）、DAO 持久层（查 java:mybatis）、Spring Security 过滤器链配置（查项目现状）。
user-invocable: false
---

# java-autoconfigure —— Spring Boot 自动装配与公共库（starter）规范

> 本 skill 讲**把「能力」抽成加依赖即用的公共库模块**怎么写：装配姿势选型、条件守卫、注册与配置、SPI 兜底、第三方封装、纯净性。素材提炼自 nexusops-base 15 个模块的装配实践（含踩坑）。
> **基建类名约定**：下文 `LockAutoConfiguration`/`RedissonAutoConfiguration`/`SpelKeyParser`/`IdempotentUserResolver` 等为 nexusops base 库的类名，其他项目按等价基建替换——agent 运行时 Grep 项目现有 starter/装配类确认，不假设项目有某个类。
> 关联：optional 依赖单条坑见 java-coding-style 的 references/java-pitfalls（本 skill 成体系）；处理器内可选协作者注入（ObjectProvider）见 `java:java-error-handling`；日志规范见 `java:java-logging`。

## 一、什么时候抽公共库模块

- **判定**：一段能力被 ≥2 个服务复用（统一响应、锁、脱敏、文件存取……），且**不含业务规则**——抽成模块，各服务经传递依赖引入。
- **库纯净性（三条红线）**：
  - **不拽业务**：库只认通用契约（如 objectKey），不耦合任何业务实体/表。
  - **不拽多余的栈**：引依赖只引「能力必需」的 artifact。例：非 web 库注册 Jackson 模块用 `@Bean InitializingBean` + `objectMapper.registerModule(...)`，**禁** `Jackson2ObjectMapperBuilderCustomizer`（会把 spring-web 拽进非 web 服务）。
  - **平级模块互不依赖**：能力正交的两个库（如 脱敏 / 加密）平级独立，同需两者时消费方各引——禁互相 import 制造耦合。
- 库内 Bean **不 @Autowired 字段**：Bean 方法直 `new` + 构造参数注入（见八）。

## 二、装配姿势：三档选型

| 档 | 写法 | 语义 | 适合 |
| --- | --- | --- | --- |
| **默认装配** | `@ConditionalOnProperty(prefix = "nexusops.x", name = "enabled", havingValue = "true", matchIfMissing = true)` | 加依赖即生效，显式 `enabled=false` 关 | 无害且预期人人要用的能力（锁、脱敏、日志切面） |
| **惰性装配** | 按配置键触发：`@ConditionalOnProperty(prefix = "rocketmq", name = {"name-server", "producer.group"})` | 没配就不装配，零运行期开销 | 重依赖/可能不接的能力（MQ、SSO）；**条件与第三方 auto-config 的装配条件对齐**，别自家条件比第三方还松 |
| **@Enable 注解** | 宿主启动类标 `@EnableXxx`（内含 `@Import(XxxConfiguration.class)`）+ 显式开关 | 显式声明才开 | 影响面大、要求宿主知情的能力（SSO 引入登录分支） |

- 默认装配也**必须**有总开关（`enabled`），缺省 true——给消费方一条不拆依赖的关闭路径。
- `matchIfMissing` 的语义（缺省启/停）写进类 javadoc，别让消费方猜。
- 关闭后门面 Bean 不存在、消费方注入会失败——**这是预期**（提示未启用），优于静默降级。

## 三、条件守卫（踩坑沉淀的四条铁律）

### 1. 模块级 @ConditionalOnClass 守门

```java
@AutoConfiguration
@ConditionalOnClass({RedissonClient.class, ProceedingJoinPoint.class})   // 类路径无 Redisson/AOP 整模块不装配
@ConditionalOnProperty(prefix = "nexusops.lock", name = "enabled", havingValue = "true", matchIfMissing = true)
public class LockAutoConfiguration { ... }
```

类路径没有该类时整模块跳过，**不触发 `NoClassDefFoundError`**。守卫的类 = 本模块硬依赖的第三方类型。

### 2. @ConditionalOnClass 只判「类在」，判不了「Bean 在」——装配引用的 Bean 须叠 @ConditionalOnBean

**base-mq 踩坑**：`@ConditionalOnClass(RocketMQTemplate.class)` 只说明 jar 在类路径；rocketmq-spring 是**配了 producer.group 才有** `RocketMQTemplate` Bean。纯消费者服务有 jar 无 Bean → 本模块装配引用它的 Bean 时失败。**结论**：装配的 Bean 依赖「别的 auto-config 可能不装配的类型」时，条件不只看类在不在：

```java
@ConditionalOnClass(ClientRegistration.class)      // ① 类路径有 oauth2-client
@ConditionalOnBean(TokenManager.class)             // ② 容器里确实有依赖的 Bean
@ConditionalOnProperty(name = "nexusops.auth.sso.enable", havingValue = "true")  // ③ 显式开关
```

### 3. 多重守卫按需叠加，缺一不可

「不配置就零装配」的能力，守卫要**同时覆盖三类前提**：类在（依赖引了）、Bean 在（依赖装配了）、开关开了（宿主要求）。只有其中一两个都会漏一种「引了依赖但起不来」的组合。

### 4. 装配级硬依赖不标 optional

`<optional>true</optional>` 的依赖**不传递**——下游经传递拿不到 jar，运行期 `ClassNotFoundException`。判据：

- **装配级硬依赖**（本模块 `@Bean` 方法签名/字段直接引用的类型，如 WebMvcConfig 注入拦截器）→ **不标 optional**。
- 仅「用几个类、缺了不崩」的（文档注解、可选指标）→ optional，且配 `@ConditionalOnClass`/`ObjectProvider` 兜底。

## 四、注册与配置绑定（Boot 3）

- **注册文件**：`src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`，一行一个全限定类名，按装配顺序排列（被依赖的在前，如 RedissonAutoConfiguration 在 LockAutoConfiguration 前）。**Boot 3 不再用 spring.factories 注册 auto-config**——那个文件只剩 `EnvironmentPostProcessor` 这类非装配入口在用。
- **注解**：装配类用 `@AutoConfiguration`（不是 `@Configuration`）；纯 `@Import` 触发的入口配置可用 `@Configuration(proxyBeanMethods = false)`（省 CGLIB 代理）。
- **配置绑定**：`@EnableConfigurationProperties(XxxProperties.class)` + `@ConfigurationProperties(prefix = "nexusops.<module>")`；总开关 `enabled` 与业务参数都进 Properties 类，不散落 `@Value`。
- **前缀命名**：`<组织/项目>.<模块>.*`，模块名与 artifactId 对齐，别跨模块抢前缀。

## 五、每个提供的 Bean 标 @ConditionalOnMissingBean

库**提供的每个 Bean 都标** `@ConditionalOnMissingBean(Xxx.class)`——这是给下游的覆盖点：

```java
@Bean
@ConditionalOnMissingBean(SpelKeyParser.class)      // 下游可整体换掉
public SpelKeyParser spelKeyParser() { return new SpelKeyParser(); }

@Bean(destroyMethod = "shutdown")                    // 资源型 Bean 声明销毁钩
@ConditionalOnMissingBean(RedissonClient.class)      // 下游接哨兵/集群时自定义覆盖
public RedissonClient redissonClient(LockProperties properties) { ... }
```

- 资源型 Bean（连接/客户端）**必须** `destroyMethod`（如 Redisson 的 `shutdown`），防泄漏。
- 不标 MissingBean 的 Bean 是「强制实现」——只给真正不允许覆盖的（如切面主链路）留这种硬 Bean，且 javadoc 说明为什么。

## 六、SPI 接口 + Noop 兜底 + 可选协作

- **SPI 三件套**：扩展点接口（如 `IdempotentUserResolver`）+ 默认/Noop 实现（`NoopUserResolver` 恒返 null，依赖不在类路径时兜底）+ 可选配置类（依赖在类路径时 `@ConditionalOnClass` 装配真实实现覆盖 Noop）。宿主也可自定义实现整段替换。
- **可选协作者**用 `ObjectProvider<T>` 注入 + `getIfAvailable()` 判空（不 `@Autowired(required=false)` 那套老写法）——协作者不在时安全跳过，不拽硬依赖。
- **复用 vs 防循环**：兄弟模块已有等价轮子（SpEL 解析器）时，**单向依赖可复用**（idempotent 复用 lock 的 `SpelKeyParser`）；**复用会成环就自带一份**（ratelimit 与 lock 互不依赖，自带 SpEL 解析器）。判据一句话：**依赖方向成环 → 复制，不成环 → 复用**。

## 七、第三方库封装

- **包 auto-config 成「加依赖即用」**：自己的 `@AutoConfiguration` 上 `@Import({ThirdPartyAutoConfiguration.class, ThirdPartyProperties.class})`，把第三方要求的 `@EnableXxx` 吞进库里，消费方不必再标（file-storage 包 x-file-storage 的做法）。
- **裸库 vs starter 取舍**：第三方的 spring-boot-starter 若**锁 Spring Boot 版本**（parent 钉死）或**拽进与项目冲突的传递依赖**（如同时有 Lettuce），改引裸库自己装配（Redisson 裸库避开 starter 的 Boot 3.5.0 版本耦合 + `spring-boot-starter-data-redis` 冲突）。
- **pom 收窄**：只引能力必需的 artifact；可选后端 SDK（云存储各家 SDK）标 optional/provided 不拽入，消费方用哪个显式引哪个。
- 传递进来的第三方内部依赖（如 x-file-storage 带 hutool-core）**不构成「项目可用 hutool」**——本库代码仍禁 import（见 java-coding-style 的 references/util-selection）。

## 八、可测性

- **抽操作接口**：外部交互（锁操作、token 存取）抽 `LockOperator`/`TokenStore` 接口，实现类只做协议适配——单测 mock 接口即可，不起真实中间件。
- **Bean 方法直 new + 构造注入**：装配类不写字段 @Autowired；`@Bean` 方法 `new XxxImpl(依赖...)`——构造期固定依赖，可测、无循环注入风险。

## 验证清单

写/改公共库模块与装配类前逐条勾：

- [ ] 该能力无业务规则、≥2 服务复用，才抽库；平级能力模块互不依赖
- [ ] 装配档位选对：默认（matchIfMissing=true + 总开关）/ 惰性（配置键触发，与第三方装配条件对齐）/ @Enable（显式声明）
- [ ] 模块级 @ConditionalOnClass 守门，硬依赖类全列上
- [ ] 装配引用「别处可能不装配的 Bean」处叠了 @ConditionalOnBean；多重守卫覆盖 类在+Bean 在+开关开
- [ ] 装配级硬依赖没标 optional；可选依赖走 ObjectProvider/@ConditionalOnClass 兜底
- [ ] Boot 3 用 AutoConfiguration.imports 注册，顺序被依赖在前
- [ ] 每个提供的 Bean 标 @ConditionalOnMissingBean；资源型 Bean 有 destroyMethod
- [ ] 配置全进 @ConfigurationProperties，前缀 `项目.模块`，总开关 enabled
- [ ] 扩展点走 SPI 接口 + Noop 兜底；复用兄弟模块轮子前确认依赖不成环
- [ ] 第三方封装：@Import 吞掉 @Enable 要求；starter 有版本耦合/传递冲突时改裸库
- [ ] 外部交互抽了操作接口，Bean 方法直 new 构造注入
