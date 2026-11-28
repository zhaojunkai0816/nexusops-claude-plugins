---
name: java-validation
description: "Java 校验注解使用规范。web 层入参校验优先用项目校验注解包（若有）+ jakarta 内置注解，禁手写防御性正则/枚举校验。当用户要「给 Request/Vo/QO 字段加校验、用 jakarta validation、@Valid/@EnumValue/@Phone/@IdCard、校验注解怎么选、null 放行、分组校验」，或提到校验注解、参数校验、ValidationGroups 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# Java 校验注解使用规范（jakarta validation + 项目校验注解包）

> 项目有校验注解包（手机号 / 身份证 / 枚举 / 密码等语义注解，agent 运行时 Grep 项目现状确认）→ web 层入参校验优先用包注解；无包 → 直接用 jakarta 内置注解（`@Pattern` / `@Size` / `@Email` 等）+ 枚举 `fromCode` 兜底。两态共同红线：禁手写防御性正则 / 枚举校验。

> 关联规则：
>
> - 命名注释见 `java:java-coding-style` 的 references/java-code-style
> - 校验失败如何返回 400（`MethodArgumentNotValidException` / `BindException` 双路转换）见 `java:java-error-handling`
> - 手写校验反模式见 `java:java-coding-style` 的 references/java-pitfalls

## 一、适用范围：仅 web 层入参

| 层 | 用 jakarta validation | 说明 |
| --- | --- | --- |
| web（Request / Vo / QO） | 用，本规范 | Controller 方法参数标 `@Valid`，触发字段注解校验，失败由全局异常处理器返 400（码见项目异常处理器现状，Grep `@RestControllerAdvice`） |
| domain / biz | 不用 | 领域校验走业务代码（抛业务异常），不经 jakarta validation |
| infra | 不用 | 仓储层不校验入参 |

> 项目校验注解包一般经项目 web 基建引入，web 层自动可用，无需各自改 pom。

## 二、注解速查

| 注解 | 校什么 | 用法 |
| --- | --- | --- |
| @EnumValue | 枚举入参合法性（Integer / String code 自适应，反射读 `getCode()`，回退 `name()`） | `@EnumValue(enumClass = WorkspaceStatus.class) Integer status` |
| @Password | 密码强度（四档 NONE / WEAK / MEDIUM / STRONG，可覆盖长度） | `@Password(strength=STRONG)` |
| @Phone | 中国大陆手机号 | `@Phone String phone` |
| @Gender | 性别 Integer 0/1/2 | `@Gender Integer gender` |
| @IdCard | 18 位身份证号（GB 11643：行政区划码 + 生日 + 校验码） | `@IdCard String idCard` |
| @Url | URL + 协议白名单（默认 http / https） | `@Url(schemes={"https"})` |
| @DateTime | 日期字符串格式（STRICT 解析，拒非法日期） | `@DateTime("uuuu-MM-dd")` |
| @NoSpaces | 禁含空白字符（username / code 等） | `@NoSpaces String username` |
| @LongRange | 数值区间（比 `@Min`+`@Max` 直观） | `@LongRange(min=1, max=100)` |
| @Distinct | 集合元素唯一（tags / 权限码） | `@Distinct List<String> codes` |

内置注解（非空三件套 `@NotNull` / `@NotBlank` / `@NotEmpty`、`@Size`、`@Pattern`、`@Email`、`@Positive*`、`@Min` / `@Max`）按语义直接用，不造等价注解。

易漏点：集合元素级联校验须 `@Valid` + `List<@Valid T>`（jakarta 原生支持），只在外层标 `@Valid` 不够。

## 三、@EnumValue 一律标（防御深度）

不管枚举是否实现了 `@JsonCreator`（反序列化拒非法值），web 层枚举入参一律标 `@EnumValue`：

- 两道闸：Jackson 反序列化拒绝 + 校验注解拒绝，单点失效不致非法值穿透。
- `@EnumValue` 的失败消息会列出合法值集合，比 Jackson 的反序列化报错更友好（统一 400 + 10001 + 字段错误）。

```java
@EnumValue(enumClass = WorkspaceStatus.class)
private Integer status;

@EnumValue(enumClass = WorkitemStatusEnum.class)
private String type;
```

> 枚举本身的 `@JsonCreator` / `fromCode` 仍保留（领域层解析用），`@EnumValue` 是 web 层的额外防御，不互斥。

## 四、null 放行原则（项目校验注解包所有注解）

本包注解对 `null` 一律放行（`isValid` 返回 true），非空校验交给 `@NotNull` / `@NotBlank`：

```java
@NotBlank
@Phone
private String phone;   // null 由 @NotBlank 拦，非空时 @Phone 校验格式
```

> 单一职责：格式 / 值域注解只管「填了就须合法」，必填与否另由非空注解决定，不要让格式注解兼任必填校验。

## 五、分组校验：用 ValidationGroups

新增 / 更新 / 删除同一 DTO 复用时，按「禁类级 `@Validated`、用方法参数级 `@Validated`」约定，方法参数级标 `@Validated(ValidationGroups.Create.class)`，字段注解配 `groups`：

```java
@NotNull(groups = ValidationGroups.Update.class)
private Long id;
```

- 项目无 `ValidationGroups` 时，在项目 web 基建内自定义 `Create` / `Update` / `Delete` 分组接口。
- 本包注解与内置注解的 `groups` 属性同样支持。
- 易漏坑：Bean Validation 的 groups 不随 `@Valid` 级联传递，嵌套对象按 Default 组校验。
  - 跨组级联须 `@ConvertGroup(from = Default.class, to = ValidationGroups.Update.class)`。
  - 漏了它，Update 场景嵌套对象的分组注解全部静默不生效。

## Checklist（新增 / 改动 Request 字段时）

- [ ] 先查项目校验注解包速查表，有语义注解就用（手机号 / 身份证 / 枚举 / 密码 / 性别 / URL / 日期等）。
- [ ] 枚举入参一律标 `@EnumValue`（若有，不管枚举有无 `@JsonCreator`）。
- [ ] 必填另叠 `@NotNull` / `@NotBlank`，格式注解不兼任必填（null 放行原则）。
- [ ] 集合元素级联用 `List<@Valid T>`，只标外层不校验元素。
- [ ] Controller 方法参数标 `@Valid`，未在类级标 `@Validated`。
- [ ] 分组级联到嵌套对象时加了 `@ConvertGroup`。
- [ ] 没有手写防御性正则 / 手写枚举 contains 校验。
