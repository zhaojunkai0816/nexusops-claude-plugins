---
name: junit
description: 给后端 Java 写 JUnit5 单元测试。当用户要「给 DomainService/BizService 写单测/测 Java 服务/加单元测试/JUnit5/Mockito/AssertJ/单测怎么写」，或提到 *ServiceImplTest.java、@ExtendWith(MockitoExtension、@InjectMocks、@Nested、@DisplayName、assertThat、assertThatThrownBy 时使用。不要用于：覆盖率统计（查 jacoco:jacoco）、覆盖率补测闭环与测试分层边界（查 autotest:autotest-loop）、TDD 流程纪律（查 tdd:tdd-method）、接口/E2E 测试（查 autotest:pytest-api-autotest / autotest:playwright-ui-autotest）；web 控制器单测的边界与 infra 仓储集成测试归属，查 autotest:autotest-loop 的 testing-layer-boundaries，不在本 skill。
user-invocable: false
paths:
  - "**/*.java"
---

# junit -- JUnit5 单元测试写法

## 这个 skill 解决什么

指导为后端 Java 的 **domain（纯 Java 领域服务）** 与 **biz（编排服务）** 写**纯单元测试**（不起 Spring 容器）。覆盖率查 `jacoco` 插件。

## 技术栈（别踩 junit4 的坑）

| 组件 | 用什么 | 备注 |
| --- | --- | --- |
| 测试框架 | **JUnit 5 (Jupiter)** | `org.junit.jupiter.api.Test` 等，经 `spring-boot-starter-test` 引入 |
| Mock | **Mockito 5** + `MockitoExtension` | `@ExtendWith(MockitoExtension.class)` + `@Mock` / `@InjectMocks` |
| 断言 | **AssertJ**（服务测试）+ JUnit5 assertions（工具测试） | `assertThat(...)` 链式，可读性优于 `assertEquals` |
| 测试 JVM | **与编译目标同款（基线 21）** | 见下「Mockito JDK 兼容」——测试 JVM 高于 Mockito 适配版本时 mock 普通类会失败 |

> ⚠️ 若项目父 pom 残留 `junit.version` 4.x 死配置（历史模板，无依赖引用），**永远引 JUnit 5**，不要 `import org.junit.Test`（那是 4）。

## 范围：测什么 / 不测什么

| 测 | 不测 |
| --- | --- |
| domain 领域服务 `*DomainServiceImpl`（可标 `@Service`，直接 `new` 测，不启动容器） | web 控制器（零业务逻辑，走接口测试） |
| biz 编排服务 `*BizServiceImpl`（mock 掉 domain 服务） | infra 仓储实现（依赖 MyBatis-Plus 等，走集成测试） |
| base-core 纯工具类（`StringUtils` / `CollectionUtils` / `ApiResult` 等） | Entity / DTO / VO（纯数据载体，无逻辑） |
| 工具类的纯函数 + 边界（null / 空 / 空白） | Mapper（联查 SQL 走集成测试；数据清理归 DBA） |

**判定标准**：能在进程内 `new` 出来 + 调用、不依赖 Spring 容器 / 数据库 / HTTP → 单测。需要容器或外部依赖 → 集成测试。

> domain 层是**首选单测目标**：依赖以构造器注入（Repository），`@Service` 不影响直接 `new` 出来测，无需启动 Spring 容器。biz 层 mock 掉 domain 服务即可。

## 分层策略

| 层 | 单测? | 怎么测 |
| --- | --- | --- |
| domain | ✅ 首选 | mock Repository 接口，测业务规则 + 异常抛出 |
| biz | ✅ | mock DomainService，测编排 / 事务 / 权限码映射 |
| web | ❌ | 零业务逻辑，靠接口测试覆盖 |
| infrastructure | ❌ | RepositoryImpl 依赖持久层框架，走集成测试 |
| feign | ❌ | 声明式客户端，靠对方服务集成验证 |

## 写法约定

- **类命名**：`XxxServiceImplTest`（镜像被测类），放 `src/test/java/<同包>/`。
- **方法命名**：`method_whenCondition_result`（如 `save_whenNameExists_throwsBizException`）或 `method_returnsX`。中文 `@DisplayName` 描述语义。
- **用例带需求 ID**：非显然用例在 `@DisplayName` 末尾或方法 Javadoc 写完整需求 ID（如 `@DisplayName("未读不可删（ORDER-003-AC5）")`）；禁裸 `AC5` / `§4.1` / 过程语言（二轮 / 拍板 / 待确认）。
- **`@Nested` 按方法分组**：一个被测方法一个内部类，类名用方法名（`class Save`、`class FindById`）。
- **`@BeforeEach` 造测试数据**：用 Entity 的 builder 造真实对象，**不 mock 值对象**。
- **AssertJ 优先**：`assertThat(result).isNotNull()`、`assertThatThrownBy(...).isInstanceOf(项目业务异常类.class).hasMessageContaining("...")`。
- **`verify` 验证交互**：尤其 `verify(repo, never()).save(any())`（异常路径不应落库）。
- **禁 `@SpringBootTest`**：起容器是集成测试，慢且非单测。服务测试只用 `@ExtendWith(MockitoExtension.class)`。

## 范式一：服务测试（domain / biz，Mockito + AssertJ）

> 以下为示例，`TagEntity`/`TagRepository`/`SecurityScope`/`BizException` 等类名按项目实际实体/仓储/枚举/业务异常类替换。

```java
@ExtendWith(MockitoExtension.class)
@DisplayName("标签领域服务")
class TagDomainServiceImplTest {

    @Mock
    private TagRepository tagRepository;

    @InjectMocks
    private TagDomainServiceImpl tagDomainService;

    private TagEntity testTag;

    @BeforeEach
    void setUp() {
        testTag = TagEntity.builder()
                .id(1L).scope(SecurityScope.SYSTEM).businessType("functional_test")
                .name("测试标签").color("#FF5733").sortOrder(1)
                .build();
    }

    @Nested
    @DisplayName("保存标签")
    class Save {

        @Test
        @DisplayName("名称不存在时正常保存")
        void save_whenNameNotExists_succeeds() {
            when(tagRepository.existsByName("functional_test", SecurityScope.SYSTEM, null, "测试标签"))
                    .thenReturn(false);
            when(tagRepository.save(any(TagEntity.class))).thenReturn(testTag);

            TagEntity result = tagDomainService.save(testTag);

            assertThat(result).isNotNull();
            assertThat(result.getName()).isEqualTo("测试标签");
            verify(tagRepository).save(testTag);
        }

        @Test
        @DisplayName("名称已存在时抛出异常且不落库")
        void save_whenNameExists_throwsBizException() {
            when(tagRepository.existsByName(any(), any(), any(), anyString())).thenReturn(true);

            assertThatThrownBy(() -> tagDomainService.save(testTag))
                    .isInstanceOf(BizException.class)
                    .hasMessageContaining("标签名称已存在");

            verify(tagRepository, never()).save(any());
        }
    }
}
```

## 范式二：纯工具测试（base-core，JUnit5 断言 + 边界铺满）

```java
@DisplayName("StringUtils 单元测试")
class StringUtilsTest {

    @Test
    @DisplayName("isBlank 对 null/空/空白返回 true")
    void testIsBlank() {
        assertTrue(StringUtils.isBlank(null));
        assertTrue(StringUtils.isBlank(""));
        assertTrue(StringUtils.isBlank(" "));
        assertTrue(StringUtils.isBlank("\t\n\r "));
        assertFalse(StringUtils.isBlank("abc"));
    }
}
```

> 工具类测试要点：**边界铺满**（null / 空串 / 空白 / 正常 / 含空白），一个方法一个 `@Test`，不必 `@Nested`。无 mock、无 Spring。

## 范式三：契约回归（独立算期望值）

测一侧**独立计算**期望值，**禁复用被测模块的私有实现**（否则"代码验证自己"，永远 pass，掩盖 bug）。例：测 `StringUtils.join`，期望值由本测试用 `String.join` 或手算，不调被测的内部拼接逻辑。

## Mockito 严格模式要点

`MockitoExtension` 默认**严格**（`Strictness.STRICT_STUBS`）：

- **未使用的 stub 会报 `UnnecessaryStubbingException`**。只 stub 当前用例用到的；`setUp` 里的通用 stub 若某用例不用，改用 `lenient().when(...)` 或下沉到具体用例。
- **参数未匹配会报错**。`when(...)` 用精确参数值；要宽匹配用 `any()` / `anyString()` / `anyLong()` 等。

## Mockito JDK 兼容（mock 普通类失败的坑）

Mockito 的 inline mock maker（byte-buddy）**在高版本 JDK 上 mock 普通具体类会失败**——报 `Could not modify all classes [..., class java.lang.Object]` / `Mockito cannot mock this class`，用例整批 Error（非 Failure）。这是环境问题（测试 JVM 版本高于 Mockito 适配版本），与被测代码无关。

### 根因

测试 JVM 用了比项目编译目标更高的 JDK（如本机 `mvn` 默认拉 Homebrew 最新 JDK，高于项目编译目标 21）。surefire fork 的测试 JVM 跑高版本，byte-buddy 还没适配，mock 具体类（需 instrument 字节码）失败；**mock 接口不失败**（接口无需 instrument 具体类）。

### 首选解法：被 mock 依赖走接口（治本）

让被 mock 的依赖是**接口**（DDD port.in / port.out，依赖注入面向接口），Mockito mock 接口不需 byte-buddy instrument 具体类——**高版本 JDK 下也能 mock**。

- biz 间依赖、biz→domain 依赖一律走接口，既符合 DDD 分层（见 `java:ddd-code-style`），又规避 mock 工具与 JDK 版本耦合。
- 这是**双向收益**：架构上依赖倒置 + 测试上 mock 友好，优先用此解法。

### 兜底解法：切到与编译目标一致的 JDK 跑测试（治标）

若被 mock 的依赖暂时是具体类无法改接口，跑测试前显式切到与编译目标一致的 JDK（基线 21）：

```bash
export JAVA_HOME=<JDK21 路径>   # mvn -v 确认与项目 <java.version> 同款
mvn -q -Dtest=<TestClass> test
```

> 跑测作用域：内环只跑受影响测试类（`-Dtest=<Class1,Class2>`，多模块加 `-pl <模块> -am`）；全量 `mvn test` 只在交付基线/公共契约/影响面不可判/CI 时跑。`mvn verify`/`mvn clean` 不是内环 Gate3。

或用项目的 task / maven toolchain / `.mvn/jvm.config` 固定测试 JDK，不依赖 shell `JAVA_HOME`。

### 跨版本编译残留坑

高版本 JDK 编译过的 `.class` 残留后，切回编译目标 JDK 增量编译可能报「找不到符号」（getCode 等）——`mvn clean compile` 强制重编即解。

## Checklist

- [ ] `XxxServiceImplTest` 镜像被测类，放 `src/test/java/<同包>/`。
- [ ] `@ExtendWith(MockitoExtension.class)` + `@Mock` / `@InjectMocks`，**无 `@SpringBootTest`**。
- [ ] `@Nested` 按方法分组，方法名 `method_when_result`，中文 `@DisplayName`。
- [ ] 非显然用例带完整需求 ID（`@DisplayName` 尾注或 Javadoc），无裸 `AC5` / `§4.1` / 过程语言。
- [ ] AssertJ 断言；异常用 `assertThatThrownBy` + `isInstanceOf(项目业务异常类.class)`。
- [ ] 异常路径 `verify(repo, never())` 验证不落库。
- [ ] 只 stub 用到的（严格模式）；值对象用 builder 造真实对象，不 mock。
- [ ] 引的是 `org.junit.jupiter.api.Test`（JUnit 5），**不是** `org.junit.Test`（4）。
- [ ] 被 mock 的依赖是接口（DDD port），非具体类——规避 mock 工具与测试 JVM 版本耦合；若暂为具体类，跑测试前切到与编译目标一致的 JDK。

## 相关

- 覆盖率：`jacoco` 插件
- DDD 分层（被 mock 依赖走接口的架构依据）：`java:ddd-code-style`
- Java 风格（测试类命名/注释同生产代码）：`java:java-coding-style` 的 references/java-code-style
