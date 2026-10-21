---
name: lombok
description: Lombok 注解规范：用注解消重复样板（getter/setter/构造/equals/hashCode/toString/builder/log）。当用户要「写 Java 实体/DTO/VO、加 getter setter、加构造器、写 builder、写 toString equals、加日志字段、@Data @Getter @Setter @RequiredArgsConstructor @AllArgsConstructor @NoArgsConstructor @Builder @Slf4j @Value @UtilityClass」，或提到 Lombok、样板代码、手写一堆 getter、@Data、@Builder、构造注入、Slf4j 时使用。核心纪律——出现重复样板先想 Lombok 注解，别手写；同时避坑（@Data 不上 Hibernate 实体、@Builder 配 @AllArgsConstructor/@NoArgsConstructor、@SneakyThrows 不吞受检异常）。 不要用于：对象映射（查 java:mapstruct）、非 Java 语言样板代码。
user-invocable: false
paths:
  - "**/*.java"
---

# lombok —— Lombok 注解规范

> AI 最易犯的错：**手写一堆 getter/setter/构造/toString，旁边项目早用 Lombok 一注解搞定**。本 skill 的核心纪律：**出现重复样板，先想 Lombok 注解，别手写。**
> 关联：日志注入 `@Slf4j` 见同插件 `java:java-logging`；对象映射用 MapStruct 见 `java:mapstruct`（别用 Lombok 做转换）；DDD 四层见 `java:ddd-code-style`；web DTO 注释密度见 `java-coding-style` 的 references/java-code-style。

## 一、核心纪律：样板 → 注解对照

看到下面这些**手写样板**，立刻换成对应 Lombok 注解：

| 你正在手写 | 换成 | 说明 |
| --- | --- | --- |
| 一堆 `getXxx()`/`setXxx()` | `@Getter` `@Setter`（或 `@Data`） | 类级生成全字段 |
| 无参构造 `Xxx(){}` | `@NoArgsConstructor` | |
| 全参构造 `Xxx(所有字段){}` | `@AllArgsConstructor` | |
| final 字段 / `@NonNull` 字段构造 | `@RequiredArgsConstructor` | **构造注入首选** |
| `equals`/`hashCode`/`toString` | `@Data`（或 `@EqualsAndHashCode` + `@ToString`） | |
| 链式 `new Xxx().setA(1).setB(2)` | `@Accessors(chain=true)` 或 `@Builder` | |
| builder 模式手写 `XxxBuilder` | `@Builder` | |
| 日志字段 `private static final Logger log = LoggerFactory.getLogger(...)` | `@Slf4j` | 见 java-logging |
| 不可变值对象（全 final + eq/hc/toString） | `@Value` | `@Data` 的不可变版 |
| 工具类（全静态方法、禁实例化） | `@UtilityClass` | 自动字段/方法 static + 私有构造 |

**判定口诀**：手写代码里出现 ≥3 个 `getXxx`/`setXxx`、或一个构造器列了全字段、或一个 `equals` 比字段数还长 → **停，换 Lombok**。

## 二、按场景选注解

### 1. 可变 DTO/VO/Entity（最常见）→ `@Data`

```java
@Data
public class TagVo {
    private Long id;
    private String name;
}
// 等价于手写 getXxx/setXxx/equals/hashCode/toString/canEqual/RequiredArgsConstructor
```

- DTO/VO/领域 Entity（纯 Java、无 ORM 懒加载）首选 `@Data`。
- 不想全暴露 setter → 只标需要的字段，或用 `@Getter` + 字段级 `@Setter`。

### 2. 不可变值对象 → `@Value` 或 `@Builder` + 全 final

```java
@Value
public class Money {
    long amount;
    String currency;
}
// 全字段 final + 只读 getter + equals/hashCode/toString + AllArgsConstructor
```

- 值对象、查询结果快照用 `@Value`（天然不可变）。

### 3. 构造注入（Spring 依赖）→ `@RequiredArgsConstructor`

```java
@Service
@RequiredArgsConstructor
public class TagBizServiceImpl implements TagBizService {
    private final TagDomainService tagDomainService;   // final 字段自动进构造
    private final TagRepository tagRepository;
}
```

- **final 字段 / `@NonNull` 字段**进构造。Spring 单构造器自动注入，**不用写 `@Autowired`**。
- 这是 Spring 后端**首选注入方式**——比字段注入可测、比手写构造器省样板。AI 易错成手写 `public TagBizServiceImpl(TagDomainService ...){...}`，换成 `@RequiredArgsConstructor`。
- 多个构造器时才需在主构造器标 `@Autowired`，单构造器别加。

### 4. Builder → `@Builder`（配好构造器，见避坑一）

```java
@Builder
@RequiredArgsConstructor
public class TagEntity {
    private final Long id;
    private final String name;
}
// 用：TagEntity.builder().id(1L).name("x").build();
```

- 字段多、可选字段多、想清晰表达"构造意图"时用 `@Builder`。
- **必看避坑一**：`@Builder` 单独用会生成包级私有全参构造，序列化/反射 newInstance 会炸——配 `@AllArgsConstructor` + `@NoArgsConstructor`。

### 5. 日志 → `@Slf4j`

```java
@Slf4j
@Service
public class XxxService {
    public void doSomething() {
        log.info("处理 xxx, id={}", id);   // 直接用 log，别手写 LoggerFactory
    }
}
```

- 详见 `java:java-logging`。**别**手写 `private static final Logger log = LoggerFactory.getLogger(Xxx.class);`，一个 `@Slf4j` 搞定。

### 6. 工具类 → `@UtilityClass`

```java
@UtilityClass
public class StringMaskUtil {
    public String mask(String s) { ... }   // 自动变 static
}
// 自动：字段/方法变 static + 私有构造（禁实例化）
```

- 纯静态工具类用 `@UtilityClass`，别手写 `private XxxUtil(){}` + 给每个方法加 `static`。

## 三、避坑（每条都让代码炸过）

### 坑一：`@Builder` 单用，丢了无参/全参构造

`@Builder` **只生成包级私有的全参构造**。单独标 `@Builder` 的类：
- 框架反射调无参构造（Jackson 反序列化、JPA `newInstance`、Spring 某些路径）→ **报错找不到构造**。
- 序列化框架拿不到 public 构造 → 反序列化失败。

**正解**：`@Builder` 必配 `@AllArgsConstructor` + `@NoArgsConstructor`（顺序：NoArgsConstructor 在前）：
```java
@Builder
@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
public class TagCreateRequest {
    private String name;
}
```

> PO/持久化类（JPA/MyBatis）需要无参构造时尤其要配 `@NoArgsConstructor`，别让 `@Builder` 把无参构造吃掉。

### 坑二：`@Data` 上 Hibernate `@Entity` → 懒加载栈溢出 / equals 死循环

`@Data` 生成的 `equals`/`hashCode` 会**触达所有字段**，对 Hibernate 实体：
- 懒加载关联字段被 `equals` 触发 → `LazyInitializationException`，或双向关联 `equals` 互相调用 → **栈溢出**。
- `@Data` 还给 setter，破坏 JPA 实体不可变约束。

**正解**：Hibernate `@Entity` **不用 `@Data`**。只用 `@Getter`（+ 必要字段 `@Setter`），`equals`/`hashCode` 按**业务主键**手写或按 id（注意 id 未生成时 null 的处理）：
```java
@Entity
@Getter
public class AccountPo {
    @Id private Long id;
    private String code;
    // 不用 @Data：懒加载关联被 equals 触达会炸
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof AccountPo p)) return false;
        return id != null && id.equals(p.id);   // 按 id，未持久化(id=null)时严格按实例
    }
    @Override
    public int hashCode() { return id == null ? 0 : id.hashCode(); }
}
```

> MyBatis 的纯 PO（无关联懒加载）用 `@Data` 一般没事，但**有关联对象字段时同上**——别让 equals 触达懒加载。拿不准按 infra 层惯例（见 `java:ddd-code-style` 的 references/mybatis-plus）。

### 坑三：`@SneakyThrows` 吞受检异常 → 调用方不知道要处理

`@SneakyThrows` 把受检异常假装抛出、绕过 `throws` 声明。调用方**看不到**要 catch/throws，异常处理链断裂，运行时炸了难定位。

**正解**：除非确有理由（实现不允许 throws 的接口、且异常已被上层统一兜底），**不用** `@SneakyThrows`。正常 `throws` 声明受检异常，或包成业务异常抛（见项目业务异常类）。

### 坑四：`@AllArgsConstructor` + 字段注入混用 → 注入顺序/可空混乱

`@AllArgsConstructor` 生成**所有字段**（含非依赖字段）的构造，做依赖注入时把无关字段也塞进构造，参数列表长、顺序脆弱、可空字段难处理。

**正解**：依赖注入用 `@RequiredArgsConstructor`（只 final/`@NonNull` 进构造），**不用** `@AllArgsConstructor` 做注入。`@AllArgsConstructor` 留给值对象/`@Builder` 配套。

### 坑五：`val`/`var` 滥用丢可读性

Lombok `val` 推断局部变量类型。简单场景省事，但**复杂泛型/链式调用**用 `val` 让类型不显式、IDE 跳转/审查困难。

**正解**：局部变量类型明显时可用 `val`；泛型复杂、返回类型不直观时**显式写类型**，别 `val` 一把梭。

### 坑六：`@Builder.Default` 初始化被 `@NoArgsConstructor` 路径绕过

`@Builder.Default` 只在 **builder 路径**生效；走 `@NoArgsConstructor` + setter 构造时，默认值**不生效**（字段是原始默认如 null/0）。

**正解**：有 `@Builder.Default` 的字段，若也可能走无参构造 + setter，直接在字段声明处初始化（`private int retry = 3;`），别只靠 `@Builder.Default`。

## 四、反模式

- ❌ 手写 ≥3 个 getter/setter → ✅ `@Getter` `@Setter` 或 `@Data`。
- ❌ 手写全参构造列全字段做注入 → ✅ `@RequiredArgsConstructor`（只 final 进构造）。
- ❌ 手写 `XxxBuilder` 内部类 → ✅ `@Builder`（并配 `@NoArgsConstructor`+`@AllArgsConstructor`）。
- ❌ 手写 `LoggerFactory.getLogger(...)` → ✅ `@Slf4j`。
- ❌ 工具类手写 `private 构造` + 每方法加 `static` → ✅ `@UtilityClass`。
- ❌ `@Data` 上 Hibernate `@Entity`（懒加载炸/栈溢出）→ ✅ `@Getter` + 按 id 手写 equals/hashCode。
- ❌ `@Builder` 单用丢了无参构造（反序列化/JPA newInstance 炸）→ ✅ 配 `@NoArgsConstructor`+`@AllArgsConstructor`。
- ❌ `@SneakyThrows` 吞受检异常 → ✅ 正常 `throws` 或包业务异常。

## 五、和 MapStruct 的边界

- **对象映射用 MapStruct**（见 `java:mapstruct`），**不用** Lombok 做跨对象拷贝。
- Lombok 只负责**单个类**的样板消除（getter/setter/构造/builder/log）；跨类转换是 MapStruct 的活，别混淆。

## Checklist

- [ ] 出现重复样板（getter/setter/构造/equals/toString/log）先想 Lombok，未手写。
- [ ] 构造注入用 `@RequiredArgsConstructor`，未手写构造、未用 `@AllArgsConstructor` 注入。
- [ ] `@Builder` 配了 `@NoArgsConstructor`+`@AllArgsConstructor`，反序列化/JPA newInstance 不会缺构造。
- [ ] Hibernate `@Entity` 未用 `@Data`，equals/hashCode 按业务主键/id 手写。
- [ ] 未用 `@SneakyThrows` 吞受检异常（除非确有理由并在调用处说明）。
- [ ] 工具类用 `@UtilityClass`。
- [ ] 日志用 `@Slf4j`，未手写 LoggerFactory。
