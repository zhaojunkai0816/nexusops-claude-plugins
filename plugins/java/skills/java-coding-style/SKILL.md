---
name: java-coding-style
description: Java 后端编码方法论（DDD 四层 + 分批编码 Gate 验证）。当后端 Java 编码需要方法论指引时使用——涉及「DDD 分层、四层职责边界、分批编码、Gate1-3 验证门禁、base 依赖改动、jakarta 迁移、踩坑返工、控制流嵌套过深、if-else 太多、嵌套层数、分支密度、Javadoc 注释规范、注释门、Checkstyle 注释检查、Spring Boot 4 后端编码」时使用。 不要用于：Java 各专项规范（日志查 java:java-logging、校验查 java:java-validation、异常查 java:java-error-handling、接口文档查 java:java-api-doc 等专项 skill）、非 Java 语言编码。
user-invocable: false
paths:
  - "**/*.java"
---

# java-coding-style —— Java 后端编码方法论

本 skill 只给**方法论与流程**，规则细节（命名/注释/枚举/映射/工具类/踩坑）在同插件其他 skill + 本 skill 的 references，自包含、不读项目本地文件、不凭记忆。

> **默认强制标准（写任何新 Java 代码即适用，先于下面的流程）**：
> ① **注释门**——public 类型/方法/字段带 Javadoc（方法含 `@param`/`@return`；类型不写 `@author`/`@date`，归属与日期交给 git），这是写代码的**默认行为**；项目 Checkstyle/Gate1 只是机检兜底，不是「项目没接门就可以不写」的开关（C1–C10 全量口径见 [`references/java-comment-standard.md`](references/java-comment-standard.md)）。
> ② **接口文档铁律**——web 层 Request/Vo 类与字段必标 `@Schema(description=...)`（null 语义/取值边界写进描述）、Controller 方法标 `@Operation` 摘要；**未标 = 缺陷，不是风格选择**（写法见 `java:java-api-doc`）。
> 两条在项目内分批编码、裸写示例/答疑给代码等**任何上下文**都适用，不随项目配置开关。

## 一、DDD 四层落地

后端按 web / biz / domain / infra 四层组织。**调用方向** web → biz → domain ⇢ infra（⇢ = 经 Repository 接口多态，依赖倒置）；**编译依赖方向** web → biz → domain，**infra → domain**（infra 实现 domain 接口必须依赖它；禁 domain→infra——多模块下成环编译不过）。

| 层 | 职责 | 禁止 |
| --- | --- | --- |
| **web** | Controller、入参校验、响应组装 | 业务逻辑 |
| **biz** | 业务编排、调用 domain 服务、事务边界 | 直接碰 infra |
| **domain** | 领域服务、业务规则、Repository 接口 | 依赖 web、依赖 infra |
| **infra** | Repository 实现、外部调用、DB | 业务规则、依赖 biz |

判定口诀：**业务逻辑下沉到 biz/domain，web 只做协议适配，infra 只做技术实现。** 某段逻辑放哪层有疑问时，问「换掉 HTTP 协议这段逻辑还在不在？在 → biz/domain；不在 → web」。

> 四层职责细节、每层代码模式、归层决策树、反模式见同插件 `java:ddd-code-style` skill。

## 二、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着：

1. **Gate1 编译**：`mvn -pl <改动模块> -am compile`（或项目对应命令）通过——**内环只做增量编译**，不 `clean`、不 `package`/`verify`；项目接入注释门机检时，`validate` 阶段的 Checkstyle 违规即 Gate1 红（注释标准本身无条件适用，见顶部「默认强制标准」；门禁配置见 [`references/java-comment-standard.md`](references/java-comment-standard.md)）
2. **Gate2 风险打分**：若项目有 code-review-graph MCP，`detect_changes` 给改动风险打分；否则人工审 diff 自评
3. **Gate3 单测**：**受影响单测通过**（`mvn -pl <改动模块> -am -Dtest=<受影响测试类> -Dsurefire.failIfNoSpecifiedTests=false test`），不是全量 `mvn test`/`mvn verify`；全量只在交付基线/公共契约/影响面不可判/CI 时跑并写触发条件。返工只重跑失败 + 受影响用例（命令形态见 [`references/java-gates.md`](references/java-gates.md)）
4. **性能影响评估（每批必做，不可跳过）**：逐批过下面三问并留结论，见本节末。

任一 Gate 红即返工当前批，不进下一批——攒着改到最后一起验证，定位成本指数级上升。

### 性能影响评估（每批必做）

性能不是「热点才管」的可选项。**每批改动都必须回答以下三问，并在批次输出里留结论**，不允许「没想过」：

1. **放大效应**：这段代码在请求路径 / 循环体内 / 每请求执行一次吗？调用频次 × 单次成本会被放大多少？
2. **规模效应**：处理的数据量（行数 / 条数 / 字节）会随业务增长吗？有无全量加载、无界集合、缺分页、缺索引？
3. **重复与远程成本**：有无循环内 IO / 远程调用、重复计算、重复序列化、可复用结果没复用、锁持有过久？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 加载 `java:java-performance-coding` 逐条对照处理；涉缓存 / DAO / 表结构分别加载 `java:redis-cache` / `java:mybatis` / `db:db-design-migration`。
- 批内无法定论 → 列入待确认点，交付时给出验证方式（接口负载压测见 `performance:performance-testing`，Java 微基准 / JVM 取证见 `java:java-performance-testing`），不得默认无影响。
- **评估必做 ≠ 微优化必做**：判定不是热点的，微优化不做（可读性优先）；但「不做」是评估后的结论，不是跳过评估的理由。

随 Gate2 一并对照（文档注解自检）：本批新增/改动的 web 层 Request/Vo 类与字段已标 `@Schema(description)`（null 语义/取值边界写进描述）、Controller 方法 `@Operation` 摘要同步——**只写 javadoc 不标 `@Schema` = 接口文档无字段说明**（前置铁律见 `references/java-code-style.md`，写法见 `java:java-api-doc`）。同时注释自包含：需求追踪号只用登记索引里的可解析 ID 作尾注、内容在前；无轮次/拍板等过程痕迹（纪律见 `references/java-code-style.md` 的「注释的追踪号」）。

> 完整命令形态、通过标准、覆盖率策略、base install 见 [`references/java-gates.md`](references/java-gates.md)。Gate 命令以项目实际为准：Grep 项目构建脚本/AGENTS.md 拿真实 Gate 命令；拿不到就用 java-gates.md 的通用命令形态执行，不凭记忆臆造。

## 三、base 依赖处理（项目若有团队 base 库）

- base 改动先 `mvn install -DskipTests` 再编译下游，否则下游拿到旧 jar（**为什么**：下游编译从本地 .m2 拉 base，不 install 则拉到上一版，代码看着对编译却报符号缺失 / 行为是旧的）
- base 版本号变更 bump 修订号（`0.0.N` → `0.0.(N+1)-SNAPSHOT`，不突破 `1.0.0`），只 bump 改动模块 + 下游同步——杜绝快照缓存复用旧 jar 致容器起不来
- 不改 base 只消费时，确认本地 .m2 有对应版本

## 四、踩坑返工（编码中即时对照）

编码中对照本插件踩坑 reference 逐条避坑，命中即记、即修（自包含，不读项目本地文件）：

- **通用 Java 踩坑**：本 skill 的 [`references/java-pitfalls.md`](references/java-pitfalls.md)——`javax`→`jakarta`、禁 `saveOrUpdate`、MyBatis-Plus 清空字段须 lambdaUpdate、Snowflake 序列化 String、模块依赖单向、业务代码不做数据清理、optional 依赖 + `@ConditionalOnBean`、重载传 null 歧义、path 常量名 等。每条 ❌ 错误 → ✅ 正确 → 为什么。
- **控制流结构与分支密度**：本 skill 的 [`references/control-flow.md`](references/control-flow.md)——三轴复杂度预算（嵌套深度/圈复杂度/重复模式，P0/P1/P2 阈值）、五手法（卫语句/提取降维/表驱动/流式谓词/状态机显式化）、扁平 if 瀑布规则表化、解析器类超深豁免唯一路径。lint hook J19/J20 命中按此重构。
- **枚举设计**：本 skill 的 [`references/enum-convention.md`](references/enum-convention.md)——业务枚举必须 code+label（禁裸 `name()`/`ordinal()`）、DB/API 边界用 code 转换。
- **工具类选用**：本 skill 的 [`references/util-selection.md`](references/util-selection.md)——JDK→Spring→Commons 优先级、禁 hutool 走 commons-lang3/Spring、跨服务别抄通用工具。
- **MQ 消费者禁抛业务异常**：见 java-logging skill（解析/校验失败 try-catch 跳过 + 记 WARN，禁抛触发 16 次重试 + 死信）。

