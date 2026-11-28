# Java 代码风格规范

## 命名约定

- **DTO 全拼不缩写**：请求 `XxxRequest`、响应 `XxxResponse`（web 层亦可用 `XxxVo`），禁 `XxxReq`/`XxxResp`；普通 DTO 用 `XxxDTO`。
- **Controller 一文件一类**：一个 `.java` 只放一个 Controller。
- **实体/持久化命名**：实体 `XxxEntity`（非 `Xxx`）、持久化 `XxxPo`、分页参数 `pageNum`/`pageSize`。
- **集合复数**：`tenants`/`members`，禁 `tenantList`/`memberArrayList`。
- **布尔前缀**：`isActive`/`hasPermission`/`canDelete`，禁裸 `active`/`permission`。
- **常量全大写下划线**：`MAX_LENGTH`/`DEFAULT_PREFIX`，禁 `maxLength`。

---

> 机器可查的注释门（C1–C10：类型 / 方法 / 字段 Javadoc、`@param` / `@return`、禁单行、禁行尾、摘要句号）与 Maven 接入见 [`java-comment-standard.md`](java-comment-standard.md)；本节讲语义与追踪号纪律（S1–S8）。

请不要使用行尾注释:方法内部单行注释，在被注释语句上方另起一行，使用//注释。方法内部多行注释使用/* */注释。注意与代码对齐。

必须符合lowerCamelCase命名风格：方法名、参数名、成员变量、局部变量都统一使用lowerCamelCase，必须遵从驼峰形式。

所有的枚举类型字段必须要有注释，说明每个数据项的用途。错误码枚举的项注释另有边界：只写码值语义 / 默认用户文案 / 归属段，禁写 story / ADR / 领域内部决策（形态见 `java:java-error-handling` §四）。

---

## 注释的追踪号（需求溯源怎么进代码）

代码注释的读者是**改这段代码的人**。追踪号是「指针」，不是「说明」——注释必须自包含，**删掉编号后信息不能变少**。

- **一行即可**：常规业务注释一行写完，不必展开长段落；引用需求写完整 ID（`ORDER-003-AC5`），不写裸 `AC5`，不写 URL / 链接（没有可访问的文档站点时，链接是死链）。

- **允许需求追踪号，但必须可解析**：项目有统一需求编号体系（全局唯一、有登记索引）时，注释用**尾注**引用。编号必须来自登记索引，**禁自造局部编号**——`story-xxx` 文件名、孤立的 `AC2` / `BR-3`、`§4.1` 章节号都不能跨文件解析（同一个 `AC2` 在几十个 story 里重复，grep 回来无法定位）。
- **内容在前，编号在后**：编号不能代替机制 / 约束说明；只挂编号的注释视为不完整。
- **限粒度**：只标在非显然的业务规则、不变量、关键决策处（类 / 方法级），不逐字段、不逐 getter 堆编号——追踪号满屏即噪声，且没人维护。
- **编号的生命周期**：ID 在需求文档 frontmatter 定义、永不复用；文件改名不动 ID；索引由脚本生成；配套校验脚本查「死引用 / 孤儿需求」，在 Gate2 / CI 跑。
- **禁过程痕迹**：「二轮」「拍板」「评审 P2-2」「待确认点」「某角色拍板某日期」不进注释——那是过程记录，不是持久知识；半年后没人知道「二轮」指哪一轮。
- **ADR / 不变量编号只能作尾注**：架构决策（ADR-xxxx）与不变量（INV-xx）可保留编号，但**必须同时写出决策 / 约束内容**（如「明文不落库：current_value 存掩码、密文走 secret_value——ADR-0008 L1」），编号不单独承载信息。
- **共享契约模块从严**：错误码枚举、公共 DTO、跨域契约只放契约信息与可解析的需求尾注，不放任何域内部需求与决策（详见 `java:java-error-handling` §四）。
- 严重度：默认 **P1（review 提醒，不硬拦）**；共享契约模块外溢域知识按 `java:java-error-handling` 的检查项作为审查门对照。

<Good>

```java
// 已引用项只能停用：删除会让历史数据引用悬空，停用后新填写不可选（ORDER-003-AC5）。
```

```java
/** 同步失败原因词表：外部采集不可达 / 凭证失效 / 报表格式变更 / 解析失败，落库取 code。 */
```

</Good>

<Bad>

```java
// 字典项删除前置判定(story-dict-item-manage AC5)。
```

```java
// 停用类型封账:不可再挂新项
```

</Bad>

所有的类都必须有类级 Javadoc 说明职责。

---

## @param / @return 描述纪律（不与签名互译）

`@param` / `@return` 是机器门 C10 的强制项，但**描述不得只复述参数名 / 类型**——那是为了过门写的空话（S4）。描述写签名看不出来的信息：格式、值域、单位、可空性及空值语义、老侧语义。

- ❌ `@param name 名称` / `@param code 编码` / `@param msg 描述`——删掉描述读者一点不亏，纯属过门
- ✅ 参数有约束就写进描述：
  ```java
  /**
   * ……
   * @param fiscal 年度，四位数字；null 时按当前年度
   * @param msg   展示给用户的错误描述，空串时用默认文案
   * @return 解析结果；格式不支持时返回 null，由调用方兜底
   */
  ```
- 判据：**描述删掉后，读签名的人是否丢信息**；只复述名称 = 丢不了 = 不合格。

---

## web 层注释密度（不与 @Schema / @Operation 重复）

> **前置铁律**：Request/Vo 类与字段**必标 `@Schema(description=...)`**（写法与 description 边界见 `java:java-api-doc`）——本节只解决「@Schema 与 javadoc 并存时的去重」，**未标 @Schema 不构成豁免**。只写字段 javadoc 不标 @Schema = swagger 文档无字段说明，是缺陷不是风格选择（文档层消费的是 @Schema，不是 javadoc）。

web 层 DTO（`XxxRequest` / `XxxVo` / `XxxQO`）字段已用 `@Schema(description=...)` 表达字段语义，**字段级 javadoc 不再重复 `@Schema` 的描述**——重复即噪音。Controller 方法同理：`@Operation(summary=...)` 已承担文档摘要，**方法 javadoc 首句不与 summary 同文**。

- ❌ 字段 javadoc 只是把 `@Schema` 的描述抄一遍：
  ```java
  /** 空间名称 */
  @Size(max = 100)
  @Schema(description = "空间名称")
  private String name;
  ```
- ❌ 方法 javadoc 首句只是 `@Operation` summary 的原文（`/** 修改计划。 */` + `@Operation(summary = "修改计划")`）——文档层读 summary，代码层读 javadoc，同文即双份维护、必先腐烂
- ✅ 字段 / 方法 javadoc 写文档注解没有的**实现约束 / 为什么这么标**（校验注解的防御意图、null 放行语义、上限取舍依据、幂等约束、失败路径），才保留：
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
- Controller ✅ 形态：javadoc 首句写 summary 放不下的语义（如「修改计划。仅未审批单可改，主表字段不动只更新明细」），summary 保持调用方视角短语；`@param` / `@return` 照常保留（javadoc 有标签时 C10 仍查）。
- **类级 javadoc 保留**：说明这个 DTO 的职责 / 设计意图（如「状态变更走 /status 接口，本接口不 set status 以免绕过状态机」），不是单字段语义，不与 `@Schema` 重复。
- 判定口诀：**字段 / 方法 javadoc 如果删掉，信息一点不少（都在文档注解里）→ 删；删掉会丢「为什么 / 约束取舍」→ 留。**

> 适用范围：web 层 DTO 字段与 Controller 方法摘要；domain/biz/infra 的实体、Service、枚举仍按原注释规范（枚举字段必注释、3 层 javadoc），不在此列。

## ORM 注释密度

持久化对象（Po / Entity）的 `@TableName` / `@TableField` / `@TableId` 已是表列映射的声明层，**javadoc 不再复述映射关系**：

- ❌ 类 javadoc 写「对应 user_organization_rel 表」——`@TableName` 已声明，删。
- ❌ 字段 javadoc 只写「主键 ID」「用户 ID」「创建时间」——字段名与注解已表达，删。
- ✅ 写注解没有的增量：来源表（`（iam_user.id）`）、值域（`1=是，0=否`）、单位、格式、约束、为什么这么存。

判定口诀同 web 层：删掉后信息一点不少 → 删；删掉会丢来源 / 值域 / 约束 → 留。

机检：`java-orm-doc-duplicate`（类表名 / 字段列名同文，ERROR）+ `java-orm-doc-boilerplate`（纯标签词，WARN 启发式），需 CLI ≥ 8.5.0。
