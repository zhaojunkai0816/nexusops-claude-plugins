# Java 代码风格规范

## 命名约定

- DTO 全拼不缩写：请求 `XxxRequest`、响应 `XxxResponse`（web 层亦可用 `XxxVo`），禁 `XxxReq` / `XxxResp`；普通 DTO 用 `XxxDTO`。
- Controller 一文件一类：一个 `.java` 只放一个 Controller。
- 实体与持久化命名：实体 `XxxEntity`（非 `Xxx`）、持久化 `XxxPo`、分页参数 `pageNum` / `pageSize`。
- 集合复数：`tenants`、`members`，禁 `tenantList`、`memberArrayList`。
- 枚举类型字段必须逐项注释，说明每个数据项用途；错误码枚举的项注释只写码值语义 / 默认用户文案 / 归属段，禁写 story / ADR / 领域内部决策（形态见 `java:java-error-handling`）。

机器可查的注释门（C1–C10）与 Maven 接入见 [`java-comment-standard.md`](java-comment-standard.md)；本文件讲语义与追踪号纪律（S1–S8）。

## 注释的追踪号（需求溯源怎么进代码）

追踪号是「指针」不是「说明」，注释必须自包含，删掉编号后信息不能变少。

- 一行即可：常规业务注释一行写完；引用需求写完整 ID（`ORDER-003-AC5`），不写裸 `AC5`，不写 URL（无可访问的文档站点时链接是死链）。
- 编号必须可解析：项目有统一需求编号体系（全局唯一、有登记索引）时用尾注引用，编号来自登记索引，禁自造局部编号（`story-xxx` 文件名、孤立 `AC2`、`§4.1` 章节号都不能跨文件解析）。
- 内容在前，编号在后：编号不能代替机制 / 约束说明，只挂编号的注释视为不完整。
- 限粒度：只标在非显然的业务规则、不变量、关键决策处（类 / 方法级），不逐字段堆编号，满屏即噪声。
- 编号生命周期：ID 在需求文档 frontmatter 定义、永不复用；文件改名不动 ID；索引由脚本生成；配套校验脚本查死引用与孤儿需求，在 Gate2 / CI 跑。
- 禁过程痕迹：「二轮」「拍板」「评审 P2-2」「待确认点」不进注释，那是过程记录不是持久知识。
- ADR / 不变量编号只能作尾注：必须同时写出决策内容（如「明文不落库：current_value 存掩码、密文走 secret_value。ADR-0008 L1」），编号不单独承载信息。
- 共享契约模块从严：错误码枚举、公共 DTO、跨域契约只放契约信息与可解析需求尾注（详见 `java:java-error-handling`）。
- 严重度：默认 P1（review 提醒，不硬拦）；共享契约模块外溢域知识按 `java:java-error-handling` 的检查项作审查门对照。

正例：

```java
// 已引用项只能停用：删除会让历史数据引用悬空，停用后新填写不可选（ORDER-003-AC5）。
```

```java
/** 同步失败原因词表：外部采集不可达 / 凭证失效 / 报表格式变更 / 解析失败，落库取 code。 */
```

反例：

```java
// 字典项删除前置判定(story-dict-item-manage AC5)。
```

## @param / @return 描述纪律（不与签名互译）

`@param` / `@return` 是机器门 C10 强制项，但描述不得只复述参数名 / 类型（S4）。描述写签名看不出来的信息：格式、值域、单位、可空性及空值语义。

- 反例：`@param name 名称`、`@param code 编码`，删掉描述读者一点不亏，纯属过门。
- 正例：参数有约束就写进描述：

```java
/**
 * ……
 * @param fiscal 年度，四位数字；null 时按当前年度
 * @param msg   展示给用户的错误描述，空串时用默认文案
 * @return 解析结果；格式不支持时返回 null，由调用方兜底
 */
```

- 判据：描述删掉后读签名的人是否丢信息；只复述名称 = 丢不了 = 不合格。

## web 层注释密度（不与 @Schema / @Operation 重复）

> 前置铁律：Request / Vo 类与字段必标 `@Schema(description=...)`（写法见 `java:java-api-doc`）。本节只解决 @Schema 与 javadoc 并存时的去重，未标 @Schema 不构成豁免。

web 层 DTO 字段已用 `@Schema(description=...)` 表达语义，字段级 javadoc 不再重复；Controller 方法 `@Operation(summary=...)` 已承担文档摘要，方法 javadoc 首句不与 summary 同文。

- 反例：字段 javadoc 只是把 `@Schema` 描述抄一遍；方法 javadoc 首句只是 summary 原文，同文即双份维护。
- 正例：字段 / 方法 javadoc 写文档注解没有的实现约束与标注取舍（校验注解的防御意图、null 放行语义、上限取舍依据、幂等约束、失败路径）：

```java
/**
 * 空间编码。组织内唯一，常作 URL 标识；
 * 禁含空白字符，防空格致 URL / 匹配异常。
 */
@NoSpaces
@Size(max = 50)
@Schema(description = "空间编码")
private String code;
```

- Controller 正例形态：javadoc 首句写 summary 放不下的语义（如「修改计划。仅未审批单可改，主表字段不动只更新明细」），summary 保持调用方视角短语；`@param` / `@return` 照常保留。
- 类级 javadoc 保留：说明 DTO 职责与设计意图（如「状态变更走 /status 接口，本接口不 set status 以免绕过状态机」），不与 `@Schema` 重复。
- 判定：字段 / 方法 javadoc 删掉后信息一点不少（都在文档注解里）则删；删掉会丢约束取舍则留。

> 适用范围：web 层 DTO 字段与 Controller 方法摘要；domain / biz / infra 的实体、Service、枚举仍按原注释规范（枚举字段必注释、3 层 javadoc）。

## ORM 注释密度

持久化对象（Po / Entity）的 `@TableName` / `@TableField` / `@TableId` 已是表列映射的声明层，javadoc 不再复述映射关系：

- 反例：类 javadoc 写「对应 user_organization_rel 表」；字段 javadoc 只写「主键 ID」「用户 ID」「创建时间」。
- 正例：写注解没有的增量，来源表（`（iam_user.id）`）、值域（`1=是，0=否`）、单位、格式、约束、存储取舍。
- 判定同 web 层：删掉后信息一点不少则删；删掉会丢来源 / 值域 / 约束则留。

机检：`java-orm-doc-duplicate`（类表名 / 字段列名同文，ERROR）+ `java-orm-doc-boilerplate`（纯标签词，WARN 启发式），需 CLI ≥ 8.5.0。
