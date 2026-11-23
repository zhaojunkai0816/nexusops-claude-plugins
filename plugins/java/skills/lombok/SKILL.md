---
name: lombok
description: Lombok 注解规范：用注解消重复样板（getter/setter/构造/equals/hashCode/toString/builder/log），出现重复样板先想 Lombok 别手写。当用户要「写 Java 实体/DTO/VO、加 getter setter、加构造器、写 builder、写 toString equals、加日志字段、@Data @Getter @Setter @RequiredArgsConstructor @AllArgsConstructor @NoArgsConstructor @Builder @Slf4j @Value @UtilityClass」，或提到 Lombok、样板代码、手写一堆 getter、@Data、@Builder、构造注入、Slf4j 时使用。 不要用于：对象映射（查 java:mapstruct）、非 Java 语言样板代码。
user-invocable: false
paths:
  - "**/*.java"
---

# lombok —— Lombok 注解规范

> AI 最易犯的错：**手写一堆 getter/setter/构造/toString，旁边项目早用 Lombok 一注解搞定**。本 skill 的核心纪律：**出现重复样板，先想 Lombok 注解，别手写。**
> 关联：
> - 日志注入 `@Slf4j` 见同插件 `java:java-logging`
> - 对象映射用 MapStruct 见 `java:mapstruct`（别用 Lombok 做转换）
> - DDD 四层见 `java:ddd-code-style`
> - web DTO 注释密度见 `java-coding-style` 的 references/java-code-style

## 一、核心纪律：样板 → 注解对照

看到下面这些**手写样板**，立刻换成对应 Lombok 注解：

| 你正在手写 | 换成 | 说明 |
| --- | --- | --- |
| 一堆 `getXxx()`/`setXxx()` | `@Getter` `@Setter`（或 `@Data`） | 类级生成全字段 |
| 无参构造 `Xxx(){}` | `@NoArgsConstructor` | |
| 全参构造 `Xxx(所有字段){}` | `@AllArgsConstructor` | |
| final 字段 / `@NonNull` 字段构造 | `@RequiredArgsConstructor` | **依赖注入规定写法**（构造器注入） |
| `equals`/`hashCode`/`toString` | `@Data`（或 `@EqualsAndHashCode` + `@ToString`） | |
| 链式 `new Xxx().setA(1).setB(2)` | `@Accessors(chain=true)` 或 `@Builder` | |
| builder 模式手写 `XxxBuilder` | `@Builder` | |
| 日志字段 `private static final Logger log = LoggerFactory.getLogger(...)` | `@Slf4j` | 见 java-logging |
| 不可变值对象（全 final + eq/hc/toString） | `@Value` | `@Data` 的不可变版 |
| 工具类（全静态方法、禁实例化） | `@UtilityClass` | 自动字段/方法 static + 私有构造 |

**判定口诀**：手写代码里出现 ≥3 个 `getXxx`/`setXxx`、或一个构造器列了全字段、或一个 `equals` 比字段数还长 → **停，换 Lombok**。

## 二、按场景选注解

| 场景 | 选型 | 要点（坑见三） |
| --- | --- | --- |
| 不可变数据载体（Java 21+，wire/DTO/值快照） | **record 优先** | record 组件即构造器即访问器，Lombok 不用上；Lombok 管 record 表达不了的（见下节判定） |
| 可变 DTO/VO/领域 Entity（纯 Java、无 ORM 懒加载） | `@Data` | 不想全暴露 setter → `@Getter` + 字段级 `@Setter`；Hibernate `@Entity` 禁 `@Data`（坑二） |
| 不可变值对象 / 查询结果快照（record 表达不了时） | `@Value` | `@Data` 的不可变版（全 final 只读）；或 `@Builder` + 全 final |
| Spring 依赖注入（**一律构造器注入**） | `@RequiredArgsConstructor` | 只 final/`@NonNull` 字段进构造；单构造器 Spring 自动注入**不用写 `@Autowired`**，多构造器才在主构造器标；**注入禁用 `@AllArgsConstructor`**（坑四）；框架不支持构造注入的组件（Servlet Filter/Listener、Quartz Job、`@Configurable`）例外，字段注入须就地注释原因 |
| 字段多 / 可选字段多 / 构造意图清晰 | `@Builder` | 必配 `@NoArgsConstructor`+`@AllArgsConstructor`（坑一）；`@Builder.Default` 不生效于无参构造路径（坑六） |
| 日志 | `@Slf4j` | 直接 `log.info(...)`，别手写 `LoggerFactory.getLogger`（规范见 `java:java-logging`） |
| 纯静态工具类 | `@UtilityClass` | 自动字段/方法 static + 私有构造禁实例化 |

复杂泛型 / 链式调用慎用 `val`——类型不显式难审查，返回类型不直观时显式写类型（坑五）。

### record 判定（Java 21+ 项目先过这道）

不可变数据载体**先想 record，再想 `@Value`/`@Data`**——record 是语言级样板消除，组件即访问器、
自带 equals/hashCode/toString，无注解处理器依赖。**Lombok 管 record 表达不了的**：

- 可变（需要 setter / 字段重新赋值）→ `@Data`；
- 继承（extends 别的类，record 不能继承）→ `@Data` / `@Value`；
- JPA `@Entity`（record 与 Hibernate 懒加载不兼容）→ `@Getter` + 手写 equals（坑二）；
- 复杂默认值 / `@Builder.Default` 需求 → `@Builder` 全家桶；
- 带可变集合字段的「半可变」载体 → `@Data`。

纯数据快照（wire DTO、查询结果、命令参数、事件负载）一律 record；拿不准时问一句
「这类的字段会变吗、有继承吗」——都不会就是 record。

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

### 坑二：`@Data` 上 Hibernate `@Entity`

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

**正解**：依赖注入一律构造器注入，用 `@RequiredArgsConstructor`（只 final/`@NonNull` 进构造），**不用** `@AllArgsConstructor` 做注入。`@AllArgsConstructor` 留给值对象/`@Builder` 配套。

### 坑五：`val`/`var` 滥用丢可读性

Lombok `val` 推断局部变量类型。简单场景省事，但**复杂泛型/链式调用**用 `val` 让类型不显式、IDE 跳转/审查困难。

**正解**：局部变量类型明显时可用 `val`；泛型复杂、返回类型不直观时**显式写类型**，别 `val` 一把梭。

### 坑六：`@Builder.Default` 默认值被绕过

`@Builder.Default` 只在 **builder 路径**生效；走 `@NoArgsConstructor` + setter 构造时，默认值**不生效**（字段是原始默认如 null/0）。

**正解**：有 `@Builder.Default` 的字段，若也可能走无参构造 + setter，直接在字段声明处初始化（`private int retry = 3;`），别只靠 `@Builder.Default`。

## 四、和 MapStruct 的边界

- **对象映射用 MapStruct**（见 `java:mapstruct`），**不用** Lombok 做跨对象拷贝。
- Lombok 只负责**单个类**的样板消除（getter/setter/构造/builder/log）；跨类转换是 MapStruct 的活，别混淆。

## 五、机检红线（nexusops-rules，ERROR 拦截）

三条样板红线已升确定性机检（java 插件 hook 编辑即拦 + pre-commit 兜底；CLI ≥ 8.1.0），
命中即改注解、删样板，**不做「两种写法都行」的辩护**：

| 规则 ID | 拦什么 | 修法 |
| --- | --- | --- |
| `java-manual-logger` | 手写 `LoggerFactory.getLogger` 日志字段 | 类标 `@Slf4j`，删字段直用 `log` |
| `java-manual-constructor` | 纯赋值构造器（唯一 public 构造器只做 final 字段一一赋值） | 类标 `@RequiredArgsConstructor`，删构造器；**原 `@param` 语义并入字段 Javadoc**（C2 衔接，见 `java-coding-style`） |
| `java-manual-accessors` | ≥3 个纯样板 getter/setter | 类标 `@Getter`/`@Setter`（或 `@Data`），删样板 |

豁免边界：record、类已标 Lombok 生成注解、构造器带注解/非 public（意图构造器）、字段级
`@Getter`/`@Setter` 已托管、父类字段与带逻辑访问器；测试 fixture 故意手写的走项目豁免清单
（`project.yaml` 的 `nexusops.exemptions.ignore`）。

## Checklist

- [ ] 不可变数据载体（Java 21+）record 优先；Lombok 只用在 record 表达不了的（可变/继承/@Entity/复杂默认值）。
- [ ] 出现重复样板（getter/setter/构造/equals/toString/log）先想 Lombok，未手写。
- [ ] 依赖注入一律构造器（`@RequiredArgsConstructor`），未手写构造、未用 `@AllArgsConstructor` 做注入、未字段注入（框架约束组件除外）；换注解时原 `@param` 注释并入字段 Javadoc。
- [ ] `@Builder` 配了 `@NoArgsConstructor`+`@AllArgsConstructor`，反序列化/JPA newInstance 不会缺构造。
- [ ] Hibernate `@Entity` 未用 `@Data`，equals/hashCode 按业务主键/id 手写。
- [ ] 未用 `@SneakyThrows` 吞受检异常（除非确有理由并在调用处说明）。
- [ ] 工具类用 `@UtilityClass`。
- [ ] 日志用 `@Slf4j`，未手写 LoggerFactory。
