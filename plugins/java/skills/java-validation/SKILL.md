---
name: java-validation
description: "Java 校验注解使用规范。当用户要「给 Request/Vo/QO 字段加校验、用 jakarta validation、@Valid/@EnumValue/@Phone/@IdCard、校验注解怎么选、null 放行、分组校验」，或提到校验注解、参数校验、ValidationGroups 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# Java 校验注解使用规范

项目有校验注解包（手机号、身份证、枚举、密码等语义注解，Grep 确认）就用包注解；没有包就用 jakarta 内置注解（`@Pattern`、`@Size`、`@Email` 等）加枚举 `fromCode` 兜底。两种都禁手写防御性正则或枚举校验。校验失败返 400 的双路转换（`MethodArgumentNotValidException`、`BindException`）由全局异常处理器统一处理。

## 一、适用范围：只用 web 层入参

| 层 | 用 jakarta validation | 说明 |
| --- | --- | --- |
| web（Request、Vo、QO） | 用，本规范 | Controller 方法参数标 `@Valid` |
| domain、biz | 不用 | 领域校验走业务代码，抛业务异常，不经 jakarta validation |
| infra | 不用 | 仓储层不校验入参 |

校验失败由全局异常处理器返 400，码见项目异常处理器现状，Grep `@RestControllerAdvice` 确认。项目校验注解包一般经项目 web 基建引入，web 层自动可用，无需各自改 pom。

## 二、注解速查

| 注解 | 校什么 | 用法 |
| --- | --- | --- |
| @EnumValue | 枚举入参合法性，Integer 或 String code 自适应，反射读 `getCode()`，回退 `name()` | `@EnumValue(WorkspaceStatus.class) Integer status` |
| @Password | 密码强度，四档 NONE、WEAK、MEDIUM、STRONG，可覆盖长度 | `@Password(PasswordStrength.STRONG)` |
| @Phone | 中国大陆手机号 | `@Phone String phone` |
| @Gender | 性别 Integer 0、1、2 | `@Gender Integer gender` |
| @IdCard | 18 位身份证号（GB 11643） | `@IdCard String idCard` |
| @Url | URL 加协议白名单，默认 http、https | `@Url(protocols={"https"})` |
| @DateTime | 日期字符串格式，STRICT 解析 | `@DateTime("uuuu-MM-dd")` |
| @NoSpaces | 禁含空白字符 | `@NoSpaces String username` |
| @LongRange | 数值区间，比 `@Min` 加 `@Max` 直观 | `@LongRange(min=1, max=100)` |
| @Distinct | 集合元素唯一 | `@Distinct List<String> codes` |

内置注解（非空三件套 `@NotNull`、`@NotBlank`、`@NotEmpty`，以及 `@Size`、`@Pattern`、`@Email`、`@Positive*`、`@Min`、`@Max`）按语义直接用，不造等价注解。

有一个易漏点：集合元素级联校验要用 `@Valid` 加 `List<@Valid T>`，这是 jakarta 原生支持的，只在外层标 `@Valid` 不够。

## 三、@EnumValue 一律标，做防御深度

不管枚举有没有实现 `@JsonCreator`（反序列化拒非法值），web 层枚举入参一律标 `@EnumValue`：

- 这样有两道闸：Jackson 反序列化拒绝一次，校验注解再拒绝一次，单点失效也不至于让非法值穿透。
- `@EnumValue` 的失败消息会列出合法值集合，比 Jackson 的反序列化报错更友好，统一 400 加 10001 加字段错误。

```java
@EnumValue(WorkspaceStatus.class)
private Integer status;

@EnumValue(WorkitemStatusEnum.class)
private String type;
```

枚举本身的 `@JsonCreator`、`fromCode` 仍保留（领域层解析用），`@EnumValue` 是 web 层的额外防御，两者不互斥。

## 四、null 放行原则

本包所有注解对 `null` 一律放行（`isValid` 返回 true），非空校验交给 `@NotNull`、`@NotBlank`：

```java
@NotBlank
@Phone
private String phone;   // null 由 @NotBlank 拦，非空时 @Phone 校验格式
```

这是单一职责：格式和值域注解只管「填了就须合法」，必填与否另由非空注解决定，不让格式注解兼任必填校验。

## 五、分组校验：用 ValidationGroups

新增、更新、删除复用同一个 DTO 时，按「禁类级 `@Validated`、用方法参数级 `@Validated`」的约定，在方法参数上标 `@Validated(ValidationGroups.Create.class)`，字段注解配 `groups`：

```java
@NotNull(groups = ValidationGroups.Update.class)
private Long id;
```

- 项目没有 `ValidationGroups` 时，在项目 web 基建内自定义 `Create`、`Update`、`Delete` 分组接口。
- 本包注解和内置注解的 `groups` 属性同样支持。
- 有一个易漏坑：Bean Validation 的 groups 不随 `@Valid` 级联传递，嵌套对象按 Default 组校验。跨组级联必须用 `@ConvertGroup(from = Default.class, to = ValidationGroups.Update.class)`，漏了它，Update 场景下嵌套对象的分组注解会全部静默不生效。

## 验证清单

新增或改动 Request 字段时逐条勾：

- [ ] 枚举入参字段已标 `@EnumValue`，不论枚举有无 `@JsonCreator`。
- [ ] 集合字段已写 `List<@Valid T>` 元素级联。
- [ ] 嵌套对象按分组校验处已标 `@ConvertGroup`。
