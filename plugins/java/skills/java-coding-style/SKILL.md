---
name: java-coding-style
description: "Java 后端编码方法论：命名约定、注释与追踪号、业务枚举 code、工具类选用、DDD 四层边界、分批编码 Gate 门禁、base 依赖、控制流与踩坑对照。当用户要「写 Java 后端代码、命名怎么起、枚举 code 怎么设计、工具类选哪个、Javadoc 注释怎么写、DDD 分层怎么分、分批编码、Gate1-3 验证、嵌套过深、if-else 太多、Checkstyle」，或提到四层架构、控制流重构时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# Java 后端编码方法论

两条默认强制标准（写任何新 Java 代码即适用，先于下述流程，不随项目配置开关）：

1. 注释门：public 类型、方法、字段带 Javadoc（类型不写 `@author` / `@date`，归属与日期交给 git）；`@param` / `@return` 按需写：有签名看不出的信息（格式 / 值域 / 单位 / 可空性）才写，缺标签放行、写了须非空且参数名对齐；方法体显式 `throw` 的异常必须写 `@throws` 并说明触发条件，空注释与裸 `TODO` 不留。这是写代码的默认行为，项目 Checkstyle 与 Gate1 只是机检兜底；注释的内容质量与追踪号纪律见「三、注释规范」。
2. 接口文档铁律：web 层 Request / Vo 类与字段必标 `@Schema(description=...)`（null 语义与取值边界写进描述），Controller 方法标 `@Operation` 摘要。未标 = 缺陷，不是风格选择，写法见 `java:java-api-doc`。

## 一、命名约定

- DTO 全拼不缩写：请求 `XxxRequest`、响应 `XxxResponse`（web 层亦可用 `XxxVo`），禁 `XxxReq` / `XxxResp`；普通 DTO 用 `XxxDTO`。
- Controller 一文件一类：一个 `.java` 只放一个 Controller。
- 实体与持久化命名：实体 `XxxEntity`（非 `Xxx`）、持久化 `XxxPo`、分页参数 `pageNum` / `pageSize`。
- 集合复数：`tenants`、`members`，禁 `tenantList`、`memberArrayList`。
- 枚举类型字段必须逐项注释，说明每个数据项用途；错误码枚举的项注释只写码值语义 / 默认用户文案 / 归属段，禁写 story / ADR / 领域内部决策（形态见 `java:java-error-handling`）。

## 二、专题规则（条件加载）

- 业务枚举：有持久化 / 跨层语义的枚举用数字 code + label，禁 `name()` / `ordinal()`；结构、反向禁用与 DB/API 边界转换细则见 [`references/enum-design.md`](references/enum-design.md)。
- 工具类：新增工具能力前按 JDK → Spring → Commons → 项目 base 顺序查现成，找到就不自建；优先级表、可自建边界与反例见 [`references/tool-selection.md`](references/tool-selection.md)。

## 三、注释规范

机器可查的注释门（C1–C12）与 Maven 接入见 [`references/java-comment-standard.md`](references/java-comment-standard.md)；本节讲语义与追踪号纪律（S1–S8）。C 门只保「有没有、格式对不对」，注释内容质量（S1–S8）由 code-review 门与评审承担。

### 注释的追踪号（需求溯源怎么进代码）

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

### @param / @return 描述纪律（不与签名互译）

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

### web 层注释密度（不与 @Schema / @Operation 重复）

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

### ORM 注释密度

持久化对象（Po / Entity）的 `@TableName` / `@TableField` / `@TableId` 已声明表名与列名映射，字段 javadoc 不再逐字复述注解内容：

- 保留一句简明中文说明：Po / 实体没有 `@Schema`，字段 javadoc 是该字段唯一文档，不因短就删成裸字段。
- 不写注解已表达的：列名映射（`@TableField("is_admin")` 旁不再写「is_admin 列」）、`@TableId` 的类型、审计字段的填充注解。
- 该补的增量照写：来源表、值域、可空与清空语义、存储取舍（如「与 key 同生共灭」）、单位。

机检：`java-orm-doc-duplicate`（类表名 / 字段列名同文，ERROR）+ `java-orm-doc-boilerplate`（纯标签词，WARN 启发式），需 CLI ≥ 8.5.0。

## 四、DDD 四层落地

后端按 web / biz / domain / infra 四层组织：

| 层 | 职责 | 禁止 |
| --- | --- | --- |
| web | Controller、入参校验、响应组装 | 业务逻辑 |
| biz | 业务编排、调用 domain 服务、事务边界 | 直接碰 infra |
| domain | 领域服务、业务规则、Repository 接口 | 依赖 web、依赖 infra |
| infra | Repository 实现、外部调用、DB | 业务规则、依赖 biz |

- 调用方向：web → biz → domain ⇢ infra（⇢ = 经 Repository 接口多态，依赖倒置）。
- 编译依赖方向：web → biz → domain、infra → domain（infra 实现 domain 接口必须依赖它）。
- 禁 domain → infra：多模块下成环编译不过。
- 归层判定：换掉 HTTP 协议这段逻辑还在，归 biz / domain，不在归 web。

> 四层职责细节、每层代码模式、归层决策树、反模式见 `java:ddd-architecture`。

## 五、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着；任一 Gate 红即返工当前批。

1. Gate1 编译：`mvn -pl <改动模块> -am compile`（或项目对应命令）通过。
   - 内环只做增量编译，不 `clean`、不 `package` / `verify`。
   - 项目接入注释门机检时，`validate` 阶段 Checkstyle 违规即 Gate1 红。
   - 门禁配置见 [`references/java-comment-standard.md`](references/java-comment-standard.md)。
2. Gate2 风险打分：项目有 code-review-graph MCP 时跑 `detect_changes`；没有则人工审 diff 自评。
   - 顺带对照顶部铁律 2：本批新增 / 改动的 web 层 Request / Vo 已标 `@Schema`、Controller 已标 `@Operation`。
3. Gate3 单测：受影响单测通过（`mvn -pl <改动模块> -am -Dtest=<受影响测试类> -Dsurefire.failIfNoSpecifiedTests=false test`），不是全量。
   - 全量只在交付基线 / 公共契约 / 影响面不可判 / CI 时跑并写触发条件。
   - 返工只重跑失败与受影响用例。
4. 性能影响评估：每批必做，见下节。

Gate 命令以项目实际为准（项目 rules 自动加载）：Grep 项目构建脚本 / AGENTS.md 拿真实命令，拿不到就用 `ainmm:project-harness` 门禁底稿的通用形态，不凭记忆臆造。

## 六、性能影响评估（每批必做）

每批改动回答三问并在批次输出留结论，不允许「没想过」：

1. 放大效应：这段代码在请求路径 / 循环体内 / 每请求执行一次吗？调用频次与单次成本的乘积被放大多少？
2. 规模效应：处理的数据量（行数 / 条数 / 字节）随业务增长吗？有无全量加载、无界集合、缺分页、缺索引？
3. 重复与远程成本：有无循环内 IO / 远程调用、重复计算、重复序列化、可复用结果没复用、锁持有过久？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定「有」→ 加载 `java:java-performance-coding` 逐条对照。
- 涉缓存 / DAO / 表结构分别加载 `java:redis-cache` / `java:mybatis` / `db:db-design-migration`。
- 批内无法定论 → 列入待确认点，交付时给出验证方式，不得默认无影响。
  - 接口负载压测见 `performance:performance-testing`。
  - Java 微基准与 JVM 取证见 `java:java-performance-testing`。
- 评估必做不等于微优化必做：判定不是热点的微优化不做（可读性优先），「不做」是评估结论、不是跳过评估的理由。

## 七、base 依赖处理（项目有团队 base 库时）

- base 改动先 `mvn install -DskipTests` 再编译下游。
  - 下游编译从本地 .m2 拉 base，不 install 则拉到上一版，编译报符号缺失或行为是旧的。
- base 版本号变更 bump 修订号（`0.0.N` → `0.0.(N+1)-SNAPSHOT`，不突破 `1.0.0`），只 bump 改动模块并同步下游。
  - 杜绝快照缓存复用旧 jar 致容器起不来。
- 不改 base 只消费时，确认本地 .m2 有对应版本。

## 八、踩坑返工（编码中即时对照）

命中即记、即修；各 reference 的加载时机：

- 控制流结构与分支密度：[`references/control-flow.md`](references/control-flow.md)。
  - lint hook 嵌套与 else-if 命中时必读。
- 注释门机检矩阵与 Maven 接入：[`references/java-comment-standard.md`](references/java-comment-standard.md)。
- MQ 消费者禁抛业务异常：见 `java:java-logging`（解析 / 校验失败 try-catch 跳过并记 WARN）。
