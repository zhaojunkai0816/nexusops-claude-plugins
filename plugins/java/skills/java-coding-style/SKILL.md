---
name: java-coding-style
description: "Java 后端编码方法论：DDD 四层职责边界、分批编码 Gate 门禁、base 依赖、jakarta 迁移与踩坑返工。当用户要「写 Java 后端代码、DDD 分层怎么分、分批编码、Gate1-3 验证、嵌套过深、if-else 太多、Javadoc 注释规范、注释门、Checkstyle、Spring Boot 4 编码」，或提到四层架构、控制流重构时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# java-coding-style —— Java 后端编码方法论

规则细节在同插件其他 skill 与本 skill 的 references，自包含、不读项目本地文件。

两条默认强制标准（写任何新 Java 代码即适用，先于下述流程，不随项目配置开关）：

1. 注释门：public 类型、方法、字段带 Javadoc（方法含 `@param` / `@return`；类型不写 `@author` / `@date`，归属与日期交给 git）。这是写代码的默认行为，项目 Checkstyle 与 Gate1 只是机检兜底，不是「项目没接门就可以不写」的开关。全量口径见 [`references/java-comment-standard.md`](references/java-comment-standard.md)。
2. 接口文档铁律：web 层 Request / Vo 类与字段必标 `@Schema(description=...)`（null 语义与取值边界写进描述），Controller 方法标 `@Operation` 摘要。未标 = 缺陷，不是风格选择，写法见 `java:java-api-doc`。

## 一、DDD 四层落地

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

> 四层职责细节、每层代码模式、归层决策树、反模式见 `java:ddd-code-style`。

## 二、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着；任一 Gate 红即返工当前批。

1. Gate1 编译：`mvn -pl <改动模块> -am compile`（或项目对应命令）通过。
   - 内环只做增量编译，不 `clean`、不 `package` / `verify`。
   - 项目接入注释门机检时，`validate` 阶段 Checkstyle 违规即 Gate1 红。
   - 门禁配置见 [`references/java-comment-standard.md`](references/java-comment-standard.md)。
2. Gate2 风险打分：项目有 code-review-graph MCP 时跑 `detect_changes`；没有则人工审 diff 自评。
   - 顺带对照顶部铁律 2：本批新增 / 改动的 web 层 Request / Vo 已标 `@Schema`、Controller 已标 `@Operation`。
3. Gate3 单测：受影响单测通过（`mvn -pl <改动模块> -am -Dtest=<受影响测试类> -Dsurefire.failIfNoSpecifiedTests=false test`），不是全量。
   - 全量只在交付基线 / 公共契约 / 影响面不可判 / CI 时跑并写触发条件。
   - 返工只重跑失败与受影响用例（命令形态见 [`references/java-gates.md`](references/java-gates.md)）。
4. 性能影响评估：每批必做，见下节。

Gate 命令以项目实际为准：Grep 项目构建脚本 / AGENTS.md 拿真实命令，拿不到就用 java-gates.md 的通用形态，不凭记忆臆造。

## 三、性能影响评估（每批必做）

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

## 四、base 依赖处理（项目有团队 base 库时）

- base 改动先 `mvn install -DskipTests` 再编译下游。
  - 下游编译从本地 .m2 拉 base，不 install 则拉到上一版，编译报符号缺失或行为是旧的。
- base 版本号变更 bump 修订号（`0.0.N` → `0.0.(N+1)-SNAPSHOT`，不突破 `1.0.0`），只 bump 改动模块并同步下游。
  - 杜绝快照缓存复用旧 jar 致容器起不来。
- 不改 base 只消费时，确认本地 .m2 有对应版本。

## 五、踩坑返工（编码中即时对照）

命中即记、即修；各 reference 的加载时机：

- 通用 Java 踩坑：[`references/java-pitfalls.md`](references/java-pitfalls.md)，编码全程对照。
- 控制流结构与分支密度：[`references/control-flow.md`](references/control-flow.md)。
  - lint hook 嵌套与 else-if 命中时必读。
- 枚举设计：[`references/enum-convention.md`](references/enum-convention.md)，新建业务枚举时读。
- 工具类选用：[`references/util-selection.md`](references/util-selection.md)，新增工具依赖时读。
- MQ 消费者禁抛业务异常：见 `java:java-logging`（解析 / 校验失败 try-catch 跳过并记 WARN）。
