# Java 代码风格规范

## 命名约定

- DTO 全拼不缩写：请求 `XxxRequest`、响应 `XxxResponse`（web 层亦可用 `XxxVo`），禁 `XxxReq` / `XxxResp`；普通 DTO 用 `XxxDTO`。
- Controller 一文件一类：一个 `.java` 只放一个 Controller。
- 实体与持久化命名：实体 `XxxEntity`（非 `Xxx`）、持久化 `XxxPo`、分页参数 `pageNum` / `pageSize`。
- 集合复数：`tenants`、`members`，禁 `tenantList`、`memberArrayList`。
- 枚举类型字段必须逐项注释，说明每个数据项用途；错误码枚举的项注释只写码值语义 / 默认用户文案 / 归属段，禁写 story / ADR / 领域内部决策（形态见 `java:java-error-handling`）。

机器可查的注释门（C1–C10）与 Maven 接入见 [`java-comment-standard.md`](java-comment-standard.md)；本文件讲语义与追踪号纪律（S1–S8）。C 门只保「有没有、格式对不对」，注释内容质量（S1–S8）由 code-review 门与评审承担。

## 业务枚举设计约定（数字 code + 边界转换）

> 通用（去项目特化）：具体枚举 code 取值不在本节，按项目实际。

业务枚举（有持久化 / 跨层传输语义的，如状态 / 类型 / 级别）用**数字 code**，不用 `name()` / `ordinal()`。

结构：

```java
public enum OrderStatus {
    PENDING(1, "待支付"), PAID(2, "已支付"), SHIPPED(3, "已发货"),
    COMPLETED(4, "已完成"), CANCELLED(5, "已取消");
    private final int code;
    private final String label;
    OrderStatus(int code, String label) { this.code = code; this.label = label; }
    public int getCode() { return code; }
    public String getLabel() { return label; }
    public static OrderStatus fromCode(Integer code) { /* null 语义由调用方定 */ }
}
```

- `code` + `label` 双字段 + `getCode()` / `getLabel()` + `fromCode(Integer)`（静态工厂）。
- `fromCode` 的 null 语义由调用方决定：查询入参 null → 不过滤（返回 null）；DB 解析 null → 兜底默认值。

反向禁用（必须 code + label）：

- 反例：`public enum Status { ACTIVE, INACTIVE }` 裸枚举，DB / JSON 存 `name()`；用 `ordinal()` 持久化或传输。
- 正例：必须带 `code` + `label`，DB / JSON 用 code，前端展示用 label。
- 踩坑：`name()` 耦合代码标识，重命名即灾难（DB 存的 `ACTIVE` 改名后对不上）；`ordinal()` 依赖声明顺序，重排即错。

边界转换约定（核心）：

| 边界 | 入 / 出 | 用什么 |
| --- | --- | --- |
| DB（PO 枚举列） | 存 `Integer` | Repository 存取走 `getCode()` / `fromCode()`，**禁 `.name()`** |
| web Request 枚举字段 | `Integer` 入参 | `Integer` + `@EnumValue(X.class)`（反射读 `getCode()`，详见 java-validation skill） |
| web Vo 枚举字段 | `Integer` 出参 | Converter 显式 `getCode()`（见 `java:mapstruct` skill 的 enum↔Integer 段，禁依赖默认 ordinal） |
| 代码内部（domain ↔ domain） | 枚举引用直传 | 不经转换 |

判定：进 DB / 出 API / 进测试断言都取 code，代码内部传枚举引用本身。

> 枚举经 MapStruct 跨层映射（domain↔Vo / Entity↔Po）的 ordinal 陷阱 + default method 写法，见 `java:mapstruct` skill。

## 工具类选用约定（优先成熟实现，非必要不自造）

> 通用（去项目特化）：项目具体 util 名单不在本节，agent 运行时 Grep 项目现状。

选用优先级。新增工具能力前，按优先级查现成的，找到就不自建：

| 优先级 | 包 | 典型场景 |
| --- | --- | --- |
| 1 | JDK `java.util` / `java.time` / `java.util.stream` | 集合 / 时间 / 流操作 |
| 2 | Spring `org.springframework.util.*` | `CollectionUtils.isEmpty`、`StringUtils` |
| 3 | Apache Commons（`commons-lang3` / `commons-collections4`） | `StringUtils`（更全）、集合工具 |
| 4 | 项目已有（base / util 包） | 项目聚合工具 |

何时可自建。仅项目特定业务模型 / 格式约定 / facade 聚合才自建：

- 业务格式约定（traceId 生成规则、标准日期格式常量）。
- facade 聚合（封装第三方库如 EasyExcel / yauaa 的统一入口）。
- 业务模型工具（项目特有的 JSONB / 扩展属性解析）。

纯重复的（与社区库 1:1）迁移删除。

反向禁用：

- 反例：引入大而全的工具包（如 hutool）做字符串 / 集合判空。
- 正例：字符串判空 / trim 用 `org.apache.commons.lang3.StringUtils`（`isBlank` / `isNotBlank` / `trim`，null-safe）；集合判空用 `org.springframework.util.CollectionUtils.isEmpty`（commons-lang3 只有数组版 `ArrayUtils`，集合判空走 Spring 零新增依赖）。
- 踩坑：大而全工具包引入 JWT / 加密 / HTTP 等无关能力，违背工具最小化。
- 反例：跨服务 / 跨模块抄一份逐字相同的通用工具，公共包改了下游不跟，维护面翻倍。
- 正例：通用工具先 Grep 公共包 / base 有无同名，有就用、别自建。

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

`@param` / `@return` 不再由 C10 强制覆盖全部参数（缺标签放行）；写则必须有增量，描述不得只复述参数名 / 类型（S4 / S7）。描述写签名看不出来的信息：格式、值域、单位、可空性及空值语义。机器只查「写了的是否非空、参数名对齐」（C9），增量判断归 code-review 门与评审。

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

- Controller 正例形态：javadoc 首句写 summary 放不下的语义（如「修改计划。仅未审批单可改，主表字段不动只更新明细」），summary 保持调用方视角短语；`@param` / `@return` 有格式 / 值域 / 可空性等增量时写。
- 类级 javadoc 保留：说明 DTO 职责与设计意图（如「状态变更走 /status 接口，本接口不 set status 以免绕过状态机」），不与 `@Schema` 重复。
- 判定：字段 / 方法 javadoc 删掉后信息一点不少（都在文档注解里）则删；删掉会丢约束取舍则留。

> 适用范围：web 层 DTO 字段与 Controller 方法摘要；domain / biz / infra 的实体、Service、枚举仍按原注释规范（枚举字段必注释、3 层 javadoc）。

## ORM 注释密度

持久化对象（Po / Entity）的 `@TableName` / `@TableField` / `@TableId` 已声明表名与列名映射，字段 javadoc 不再逐字复述注解内容：

- 保留一句简明中文说明：Po / 实体没有 `@Schema`，字段 javadoc 是该字段唯一文档，不因短就删成裸字段。
- 不写注解已表达的：列名映射（`@TableField("is_admin")` 旁不再写「is_admin 列」）、`@TableId` 的类型、审计字段的填充注解。
- 该补的增量照写：来源表、值域、可空与清空语义、存储取舍（如「与 key 同生共灭」）、单位。

机检：`java-orm-doc-duplicate`（类表名 / 字段列名同文，ERROR）+ `java-orm-doc-boilerplate`（纯标签词，WARN 启发式），需 CLI ≥ 8.5.0。
