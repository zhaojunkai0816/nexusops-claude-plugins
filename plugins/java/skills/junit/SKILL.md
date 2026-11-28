---
name: junit
description: "给后端 Java 写 JUnit（Jupiter）单元测试（Boot 4.1 默认 JUnit 6）。当用户要「给 DomainService/BizService 写单测/测 Java 服务/加单元测试/JUnit6/JUnit5/Mockito/AssertJ/单测怎么写」，或提到 *ServiceImplTest.java、@ExtendWith(MockitoExtension、@InjectMocks、@Nested、@DisplayName、assertThat、assertThatThrownBy 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# junit —— JUnit（Jupiter）单元测试写法

为后端 Java 的 domain（纯 Java 领域服务）与 biz（编排服务）写纯单元测试，不起 Spring 容器。覆盖率查 `jacoco` 插件。

## 技术栈

| 组件 | 用什么 | 备注 |
| --- | --- | --- |
| 测试框架 | JUnit Jupiter 6（Boot 4.1 BOM 管 6.0.3） | 5.x 测试源码直接可用 |
| Mock | Mockito 5.23 + `MockitoExtension` | Boot BOM 管版本 |
| 断言 | AssertJ 3.27（服务测试）+ Jupiter assertions（工具测试） |  |
| 测试 JVM | 与编译目标同款（基线 25） | 高于 Mockito 适配版本时 mock 普通类会失败，见 JDK 兼容节 |

> 版本交给 Boot BOM（`junit-jupiter.version`），子模块不钉版。父 pom 残留 `junit.version` 4.x 死配置（历史模板，无依赖引用）也永远引 JUnit Jupiter，禁 `import org.junit.Test`。Vintage 引擎只用于执行存量 JUnit 4 用例。

## 范围：测什么 / 不测什么

| 对象 | 单测 | 怎么测 |
| --- | --- | --- |
| domain 领域服务 `*DomainServiceImpl`（可标 `@Service`） | 首选 | 直接 new 测，不启动容器；mock Repository 接口，测业务规则 + 异常抛出 |
| biz 编排服务 `*BizServiceImpl` | 测 | mock 掉 domain 服务，测编排 / 事务 / 权限码映射 |
| base-core 纯工具类（`StringUtils` / `ApiResult` 等） | 测 | 纯函数 + 边界铺满（null / 空 / 空白），范式二 |
| web 控制器 | 不测 | 零业务逻辑，走接口测试 |
| infrastructure 仓储实现（RepositoryImpl） | 不测 | 依赖 MyBatis-Plus 等持久层框架，走集成测试 |
| Mapper | 不测 | 联查 SQL 走集成测试；数据清理归 DBA |
| feign | 不测 | 声明式客户端，靠对方服务集成验证 |
| Entity / DTO / VO | 不测 | 纯数据载体，无逻辑 |

判定标准：能在进程内 `new` 出来 + 调用、不依赖 Spring 容器 / 数据库 / HTTP → 单测。需要容器或外部依赖 → 集成测试。

## 写法约定

- 类命名 `XxxServiceImplTest`（镜像被测类），放 `src/test/java/<同包>/`。
- 方法命名 `method_whenCondition_result` 或 `method_returnsX`，中文 `@DisplayName` 描述语义。
  - 如 `save_whenNameExists_throwsBizException`。
- 用例带需求 ID：非显然用例在 `@DisplayName` 末尾或方法 Javadoc 写完整需求 ID。
  - 如 `@DisplayName("未读不可删（ORDER-003-AC5）")`。
  - 禁裸 `AC5` / `§4.1` / 过程语言（二轮 / 拍板 / 待确认）。
- `@Nested` 按方法分组：一个被测方法一个内部类，类名用方法名（`class Save`、`class FindById`）。
- `@BeforeEach` 造测试数据：用 Entity 的 builder 造真实对象，禁 mock 值对象。
- AssertJ 优先：`assertThat(result).isNotNull()`。
  - 异常用 `assertThatThrownBy(...).isInstanceOf(项目业务异常类.class).hasMessageContaining("...")`。
- `verify` 验证交互：尤其 `verify(repo, never()).save(any())`（异常路径不应落库）。
- 禁 `@SpringBootTest`：起容器是集成测试。服务测试只用 `@ExtendWith(MockitoExtension.class)`。

## 范式一：服务测试（domain / biz，Mockito + AssertJ）

> 以下为示例，`TagEntity` / `TagRepository` / `BizException` 等类名按项目实际替换。

```java
@ExtendWith(MockitoExtension.class)
@DisplayName("标签领域服务")
class TagDomainServiceImplTest {

    @Mock
    private TagRepository tagRepository;

    @InjectMocks
    private TagDomainServiceImpl tagDomainService;

    private TagEntity testTag;   // @BeforeEach 里经 builder 造真实对象，不 mock 值对象

    @Nested
    @DisplayName("保存标签")
    class Save {

        @Test
        @DisplayName("名称已存在时抛出异常且不落库")
        void save_whenNameExists_throwsBizException() {
            when(tagRepository.existsByName(any(), any(), any(), anyString())).thenReturn(true);

            assertThatThrownBy(() -> tagDomainService.save(testTag))
                    .isInstanceOf(BizException.class)
                    .hasMessageContaining("标签名称已存在");

            verify(tagRepository, never()).save(any());   // 异常路径验证不落库
        }
    }
}
```

## 范式二：纯工具测试（base-core，JUnit Jupiter 断言 + 边界铺满）

不 mock、不 Spring，JUnit Jupiter 原生 `assertTrue` / `assertFalse` 直写；一个方法一个 `@Test`，不必 `@Nested`。要点是边界铺满：null / 空串 / 空白 / 正常 / 含空白各一态（例：`isBlank` 测 `null`、`""`、`" "`、`"\t\n\r "`、`"abc"` 五态）。

## 范式三：契约回归（独立算期望值）

测一侧独立计算期望值，禁复用被测模块的私有实现。例：测 `StringUtils.join`，期望值由本测试用 `String.join` 或手算，不调被测的内部拼接逻辑。

## Mockito 严格模式要点

`MockitoExtension` 默认严格（`Strictness.STRICT_STUBS`）：

- 只 stub 当前用例用到的。
  - `setUp` 里的通用 stub 某用例不用时，改 `lenient().when(...)` 或下沉到具体用例。
- `when(...)` 用精确参数值，宽匹配才用 `any()` / `anyString()` / `anyLong()`。

## Mockito JDK 兼容（mock 普通类失败的坑）

症状：mock 普通具体类整批 Error（非 Failure），报 `Could not modify all classes [..., class java.lang.Object]`；mock 接口不失败。环境问题：测试 JVM 高于 Mockito 适配版本，与被测代码无关。

首选解法（治本）：被 mock 的依赖走接口。biz 间、biz→domain 依赖一律接口（DDD port.in / port.out），架构依据见 `java:ddd-code-style`。

兜底解法（治标）：被 mock 的依赖暂时是具体类无法改接口时，跑测试前显式切到与编译目标一致的 JDK（基线 25）：

```bash
export JAVA_HOME=<JDK25 路径>   # mvn -v 确认与项目 <java.version> 同款
mvn -q -Dtest=<TestClass> test
```

> 跑测作用域：内环只跑受影响测试类（`-Dtest=<Class1,Class2>`，多模块加 `-pl <模块> -am`）；全量 `mvn test` 只在交付基线 / 公共契约 / 影响面不可判 / CI 时跑。`mvn verify` / `mvn clean` 不是内环 Gate3。

或用项目的 task / maven toolchain / `.mvn/jvm.config` 固定测试 JDK，不依赖 shell `JAVA_HOME`。

跨版本编译残留坑：高版本 JDK 编译过的 `.class` 残留后，切回编译目标 JDK 增量编译可能报「找不到符号」，`mvn clean compile` 强制重编即解。

## Checklist

- [ ] 服务测试无 `@SpringBootTest`，只用 `@ExtendWith(MockitoExtension.class)`。
- [ ] 非显然用例带完整需求 ID（`@DisplayName` 尾注或 Javadoc），无裸 `AC5` / 过程语言。
- [ ] 异常路径 `verify(repo, never())` 验证不落库。
- [ ] 只 stub 当前用例用到的（严格模式）。
- [ ] 值对象用 builder 造真实对象，不 mock。
- [ ] 被 mock 的依赖走接口（DDD port）。
- [ ] 暂为具体类时，跑测试前切到与编译目标一致的 JDK。

## 相关

- 覆盖率：`jacoco` 插件
- Java 风格（测试类命名 / 注释同生产代码）：`java:java-coding-style` 的 references/java-code-style
