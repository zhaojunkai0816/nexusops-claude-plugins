# 自动装配模板（自建指南）

> 从零写一个公共库模块的可抄骨架：装配类、注册文件、配置绑定、默认值注入、SPI 兜底、第三方封装。类名/包名按项目改，结构照办。配套 SKILL.md 的决策依据使用。

## 〇、模块骨架总览

```text
<module>/
├── pom.xml                                              # 只引能力必需 artifact，可选后端 optional
└── src/main/
    ├── java/.../
    │   ├── XxxAutoConfiguration.java                    # 装配类（@AutoConfiguration）
    │   ├── config/XxxProperties.java                    # @ConfigurationProperties
    │   ├── config/XxxDefaultEnvironmentPostProcessor.java  # 默认值注入（需要「零配置开箱」时）
    │   └── spi/XxxExtension.java + NoopXxxExtension.java   # 扩展点 + Noop 兜底（有扩展点时）
    └── resources/META-INF/spring/
        └── org.springframework.boot.autoconfigure.AutoConfiguration.imports   # Boot 3/4 注册
```

## 一、装配类骨架（四守卫 + MissingBean 全家）

```java
/**
 * 分布式锁自动装配。
 *
 * 总开关 nexusops.lock.enabled=true（缺省启用）。类路径无 Redisson 时整模块
 * 不装配（@ConditionalOnClass 守卫），不触发 NoClassDefFoundError。
 */
@Slf4j
@AutoConfiguration                                                          // ① Boot 3/4 装配注解，不是 @Configuration
@ConditionalOnClass({RedissonClient.class, ProceedingJoinPoint.class})      // ② 硬依赖类全列上
@ConditionalOnProperty(prefix = "nexusops.lock", name = "enabled",
        havingValue = "true", matchIfMissing = true)                        // ③ 默认装配档 + 总开关
@EnableConfigurationProperties(LockProperties.class)                        // ④ 配置绑定
public class LockAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean(SpelKeyParser.class)                          // 提供的每个 Bean 都给覆盖点
    public SpelKeyParser spelKeyParser() {
        return new SpelKeyParser();                                         // 直 new，不写字段 @Autowired
    }

    @Bean
    @ConditionalOnMissingBean(LockOperator.class)
    public LockOperator redissonLockOperator(RedissonClient redissonClient) {
        return new RedissonLockOperator(redissonClient);                    // 抽了接口，单测可 mock
    }

    @Bean
    @ConditionalOnMissingBean(DistributedLockAspect.class)
    public DistributedLockAspect distributedLockAspect(LockProperties properties,
                                                       SpelKeyParser spelKeyParser,
                                                       LockOperator lockOperator) {
        return new DistributedLockAspect(properties.getKeyPrefix(), spelKeyParser, lockOperator);
    }
}
```

依赖「别处装配的客户端」时单独一个装配类（先注册），**资源型 Bean 带 destroyMethod**：

```java
@AutoConfiguration
@ConditionalOnClass(RedissonClient.class)
@ConditionalOnProperty(prefix = "nexusops.lock", name = "enabled", havingValue = "true", matchIfMissing = true)
@EnableConfigurationProperties(LockProperties.class)
public class RedissonAutoConfiguration {

    /** 裸库自装配（非 starter）：无 Spring Boot 版本耦合；下游可自定义覆盖。 */
    @Bean(destroyMethod = "shutdown")                                       // 连接型 Bean 必须声明销毁钩
    @ConditionalOnMissingBean(RedissonClient.class)
    public RedissonClient redissonClient(LockProperties properties) {
        LockProperties.Redis redis = properties.getRedis();
        Config config = new Config();
        config.useSingleServer()
                .setAddress("redis://" + redis.getHost() + ":" + redis.getPort())
                .setPassword(redis.getPassword())
                .setDatabase(redis.getDatabase());
        return Redisson.create(config);
    }
}
```

## 二、注册文件（Boot 3/4，不是 spring.factories）

`src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`：

```text
com.example.lock.config.RedissonAutoConfiguration
com.example.lock.config.LockAutoConfiguration
```

- 一行一个全限定类名，无逗号。
- **顺序 = 装配顺序**，被依赖的在前（Redisson 客户端先于锁操作）。
- `spring.factories` 只剩非装配入口在用（如 EnvironmentPostProcessor，见四）。

## 三、配置绑定

```java
@Getter
@Setter
@ConfigurationProperties(prefix = "nexusops.lock")   // 前缀 = 项目.模块，与 artifactId 对齐
public class LockProperties {

    /** 总开关，缺省启用。 */
    private boolean enabled = true;

    /** Redis key 前缀，多模块共用实例时隔离键空间。 */
    private String keyPrefix = "lock:";

    /** Redis 连接参数（独立于 cache 的连接，避免与 Lettuce 耦合）。 */
    private Redis redis = new Redis();

    @Getter
    @Setter
    public static class Redis {
        private String host = "127.0.0.1";
        private int port = 6379;
        private String password = "";
        private int database = 0;
    }
}
```

配置项语义（尤其缺省值与 `matchIfMissing` 行为）写 javadoc——消费方读配置文件猜语义是坑源。

## 四、EnvironmentPostProcessor：零配置开箱的默认值注入

「加依赖即能用」且第三方配置项较多时，context 初始化前注入一份默认配置，**消费方显式配了就不注入**（尊重消费者）：

```java
public class FileStorageDefaultEnvironmentPostProcessor implements EnvironmentPostProcessor {

    private static final String PROPERTY_SOURCE_NAME = "xxxFileStorageDefaults";  // 命名便于排查来源

    @Override
    public void postProcessEnvironment(ConfigurableEnvironment environment, SpringApplication application) {
        if (!isEnabled(environment)) { return; }                       // 总开关关了不注入
        if (environment.containsProperty("dromara.x-file-storage.default-platform")) {
            return;                                                    // 消费者已显式配置：不注入
        }
        if (hasAnyPlatformConfig(environment)) { return; }             // 配了任意平台列表：不注入
        environment.getPropertySources()
                .addFirst(new MapPropertySource(PROPERTY_SOURCE_NAME, defaultLocalConfig()));
    }

    private Map<String, Object> defaultLocalConfig() {
        Map<String, Object> map = new HashMap<>();
        map.put("dromara.x-file-storage.default-platform", "local");
        map.put("dromara.x-file-storage.local-plus[0].platform", "local");
        // …… 其余默认项
        return map;
    }
}
```

注册走 `META-INF/spring.factories`（EnvironmentPostProcessor 不是 auto-config，不走 imports）：

```properties
org.springframework.boot.env.EnvironmentPostProcessor=\
com.example.filestorage.config.FileStorageDefaultEnvironmentPostProcessor
```

## 五、SPI 扩展点三件套

```java
/** 扩展点接口：宿主可整段替换的自定义位。 */
public interface IdempotentUserResolver {
    /** 取当前用户标识；无用户上下文返回 null（调用方跳过用户维度）。 */
    String resolveUserId();
}

/** Noop 兜底：依赖（security）不在类路径时也拿得到 Bean，功能降级不崩。 */
public class NoopUserResolver implements IdempotentUserResolver {
    @Override
    public String resolveUserId() { return null; }
}
```

装配时 Noop 兜底 + 可选配置类覆盖（依赖在类路径才有）：

```java
@Bean
@ConditionalOnMissingBean(IdempotentUserResolver.class)
public IdempotentUserResolver idempotentUserResolver() {
    return new NoopUserResolver();                    // 默认 Noop
}

// security 在类路径时的可选配置类（单独 @Configuration + @ConditionalOnClass）：
@Bean
@ConditionalOnMissingBean(IdempotentUserResolver.class)
public IdempotentUserResolver securityUserResolver() {
    return new SecurityContextUserResolver();         // 从 SecurityContext 取真实 userId
}
```

可选协作者（非扩展点、只求「在就用」）走 `ObjectProvider`：

```java
public GlobalExceptionHandler(ObjectProvider<ExceptionCounterMetrics> metricsProvider) {
    this.metricsProvider = metricsProvider;
}
// 用时：
ExceptionCounterMetrics metrics = metricsProvider.getIfAvailable();
if (metrics != null) { metrics.record(e); }           // 不在类路径：安全跳过
```

## 六、第三方库封装：@Import 吞掉 @Enable

```java
/**
 * 用 @AutoConfiguration 包第三方的 @EnableXxx（实为 @Import({第三方 auto-config, 第三方 properties})），
 * 让下游「加依赖即生效」，不要求下游手动标 @Enable。
 */
@AutoConfiguration
@ConditionalOnProperty(prefix = "nexusops.file-storage", name = "enabled",
        havingValue = "true", matchIfMissing = true)
@EnableConfigurationProperties(FileStorageProperties.class)
@Import({FileStorageAutoConfiguration.class, SpringFileStorageProperties.class})   // 第三方的两个入口
public class NexusopsFileStorageAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean(FileStorageTemplate.class)
    public FileStorageTemplate fileStorageTemplate(FileStorageService fileStorageService,
                                                    FileStorageProperties properties) {
        return new FileStorageTemplate(fileStorageService, properties);
    }
}
```

starter 有版本耦合/传递冲突时改**裸库自装配**（判据见 SKILL.md 七）。

## 七、惰性装配（按配置键触发，与第三方装配条件对齐）

```java
/**
 * 仅当 rocketmq.name-server 与 rocketmq.producer.group 都配置时激活——
 * 与 rocketmq-spring 自己装配 RocketMQTemplate 的条件对齐。
 * 未配置则本模块全惰性，不影响未接入消息的服务启动。
 */
@Configuration
@ConditionalOnProperty(prefix = "rocketmq", name = {"name-server", "producer.group"})
public class RocketMqConfig {

    @Bean
    public MessageQueueSender messageQueueSender(RocketMQTemplate rocketMQTemplate) {
        return new RocketMqMessageQueueSender(rocketMQTemplate);   // 门面 Bean：业务侧注入接口，屏蔽底层
    }
}
```

## 八、@Enable 注解入口（影响面大的能力显式开）

```java
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
@Import(SsoConfiguration.class)                       // 宿主标 @EnableSso 即导入装配入口
public @interface EnableSso { }

@Configuration(proxyBeanMethods = false)              // 纯 @Import 入口：省 CGLIB 代理
@EnableConfigurationProperties(SsoProperties.class)
@ConditionalOnClass(ClientRegistration.class)        // 三重守卫缺一不可（类在 + Bean 在 + 开关开）
@ConditionalOnBean(TokenManager.class)
@ConditionalOnProperty(name = "nexusops.auth.sso.enable", havingValue = "true")  // 缺省 false：显式开
public class SsoConfiguration { }
```
