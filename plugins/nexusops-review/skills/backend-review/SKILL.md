---
name: backend-review
description: Review backend Java code (Spring Boot 3 / DDD) against the project's own .claude/rules/java-*.md and known-bad-patterns.md. Use when the user asks to review backend code, Java compliance, DDD layering, or before committing backend changes. Triggers on phrases like "审查后端", "Java 审查", "review backend", "审一下这个接口/Service", "看看后端合不合规".
argument-hint: "[文件或目录路径，缺省则审 git diff 改动]"
allowed-tools: Read, Glob, Grep, Bash, Write
---

# backend-review —— 后端 Java 代码规则审查

对后端 Java 代码（`.java`）逐条核对项目本地 `.claude/rules/java-*.md` + `known-bad-patterns.md`，输出分级报告。**规则真相源是项目内的规则文件，本 skill 不复制规则内容**——两边项目（nexusops devops / test-ledger）各自的 `.claude/rules/` 是真相源，一套 skill 装两边都生效，规则各自演进不漂移。

## 一、确定审查范围

1. 若用户给了路径（文件或目录），审查该范围。
2. 若未给路径，fallback 到 git diff 改动：
   ```bash
   git diff --name-only --diff-filter=ACMR HEAD 2>/dev/null | grep -E '\.java$' || true
   ```
   无改动则告知用户「无改动，请指定路径或先改代码」并结束。
3. 只审 `.java`。排除 `target/`/生成物（MapStruct 生成的 `*Impl.java` 等）。

## 二、定位并读取项目规则文件

规则文件在项目根 `.claude/rules/`。**先确认存在再读**，缺失的跳过：

- `java-code-style.md` —— 命名/注释（DTO 全拼不缩写、禁行尾注释、javadoc 多行禁单行、枚举字段必注释、类必 `@author`）
- `java-validation.md` —— web 层入参用 `nexusops-base-validation` 注解，禁手写防御性正则/枚举校验
- `java-error-response-convention.md` —— HTTP 码表通信层、响应体 code 表业务层、成功=`code==0`
- `java-logging.md` —— SLF4J 门面、五级分级、`{}` 占位符、TraceId 走 MDC、`@OperateLog` 优先、脱敏
- `known-bad-patterns.md` —— AI 易踩的高频坑（`javax→jakarta`、`saveOrUpdate`、裸 `name()`、hutool、手写校验等）

用 Read 工具读存在的那些。**不要**凭记忆审——以项目当前规则文件原文为准（规则会演进）。

## 三、逐条核对（按规则文件顺序，每文件扫）

对审查范围内每个文件，按读到的规则逐条检查。核心核对点（规则文件里有更完整的，以此为准）：

**java-code-style**
- DTO 是否全拼不缩写（`XxxRequest`/`XxxResponse`/`XxxVo`/`XxxDTO`，禁 `XxxReq`/`XxxResp`）
- 是否 lowerCamelCase（方法/参数/变量）
- 常量是否 UPPER_SNAKE
- 集合是否复数（`members` 禁 `memberList`）
- 布尔是否带前缀（`isActive`/`hasPermission`，禁裸 `active`）
- 注释：禁行尾注释；方法内单行 `//` 另起一行、多行 `/* */`；javadoc 多行禁单行 `/** xxx */`
- 枚举字段是否必注释
- 类是否加 `@author`

**java-validation**
- web 层 Request/Vo/QO 字段是否用本包注解（`@Phone`/`@IdCard`/`@Gender`/`@EnumValue`/`@Password`/`@Url`/`@DateTime`/`@NoSpaces`/`@LongRange`/`@Distinct`），邮箱用内置 `@Email`
- 是否手写防御性正则（`@Pattern` 校验手机号/身份证）→ 应换 `@Phone`/`@IdCard`
- 是否手写枚举 contains 校验 → 应换 `@EnumValue(enumClass = Xxx.class)`
- 枚举入参是否一律标 `@EnumValue`（不管枚举有无 `@JsonCreator`）
- Controller 方法参数是否标 `@Valid`（非类级 `@Validated`）

**java-error-response-convention**
- 业务错误是否走 `BizException`（HTTP 200 + 业务码），非 `throw new RuntimeException`
- 500 类响应是否不向客户端泄露堆栈
- 认证类错误码是否正确（11002 过期先于 11003 无效捕获）
- 成功判定是否 `code == 0`（非 HTTP 200）

**java-logging**
- 门面是否只用 SLF4J（`@Slf4j` 或 `LoggerFactory`），禁直接 import Logback/Log4j2 实现类
- 是否 `e.printStackTrace()` / `System.out` / `System.err`（应 `log.error(msg, e)`）
- 是否字符串拼接日志消息（应用 `{}` 占位符）
- 异常 `e` 是否拼进消息或只取 `e.getMessage()`（应作为最后参数传入）
- 是否用 ERROR 记业务校验失败/可预期分支（应是 INFO+响应码或 WARN）
- 是否 INFO 记逐条循环/方法内每步中间态（应 DEBUG，高频路径 `isDebugEnabled()` 守卫）
- 循环/高频路径 DEBUG 是否 `isDebugEnabled()` 守卫
- TraceId 是否走 MDC（pattern 含 `[%X{traceId}]`），未在消息手拼
- 异步任务是否用 `MdcTaskDecorator`（子线程不丢 traceId）
- 已标 `@OperateLog` 的方法是否手写重复的「开始/结束/耗时」日志
- 是否明文打印密码/token/身份证/手机号（应脱敏或不记）

**known-bad-patterns（后端段）**
- `import javax.*`（应 `jakarta.*`）
- `saveOrUpdate` 混用（create/update 应全层拆开）
- 业务枚举裸 `name()` 存 DB/JSON（应 code+label，DB/JSON 用 code）
- MyBatis-Plus 清空字段是否用 `lambdaUpdate().set(字段, null)`（非 `entity.setField(null)` + `updateById`）
- 引 hutool（字符串应 commons-lang3、集合判空应 Spring CollectionUtils）
- 业务代码做数据清理（`@Scheduled` purge，应归 DBA，Mapper 保持空）
- 跨服务重复造 base 已有通用工具（`PageResult`/`PageUtil`）
- 库级权限校验是否声明式 `@RequireLibraryPermission`（非手调 `assertXxx`）
- MQ 消费者 `onMessage` 抛业务异常（应 try-catch 跳过 + WARN）
- 重载方法传 null 字面量歧义（应强转类型）
- `BizException` 用不存在的 `(ResultCode, String, Throwable)` 三参构造（应用 `(int, String, Throwable)`）
- optional 依赖 + `@ConditionalOnClass` 不够（装配 Bean 应叠加 `@ConditionalOnBean`）
- Snowflake ID 用 `Long` 直接 Jackson 序列化（应 Long→String 序列化）
- 单行 `/** xxx */` javadoc（字段级也算，应多行）

## 四、输出报告

### 对话输出（分级 markdown）

```
## 后端审查报告：<范围>

审查文件：<n> 个 | 规则文件：java-*.md + known-bad-patterns.md（已读 m 个）

### ❌ 违反（必须修）
- **<file:line>** 违反 `known-bad-patterns`：`import javax.validation.constraints.NotNull`
  → 改 `import jakarta.validation.constraints.NotNull`（Spring Boot 3 切 jakarta 命名空间）
- ...

### ⚠️ 待确认（建议修）
- **<file:line>** `java-logging §二`：INFO 记了循环内逐条
  → 改 DEBUG + `isDebugEnabled()` 守卫

### ✅ 通过
- java-code-style：命名规范、注释多行 ✓
- ...

### 汇总
❌ <a> 项违反 | ⚠️ <b> 项待确认 | ✅ 通过
```

### 落档报告

写到 **项目根** `.claude/review-reports/<时间戳>-backend-<范围名>.md`（项目内，跟项目走；若 `.claude/review-reports/` 不存在则创建）。时间戳用 `date +%Y%m%d-%H%M%S` 取（一次审查一个文件）。

落档报告内容 = 对话输出的完整版 + 顶部元数据：

```
---
type: backend-review
timestamp: <时间戳>
scope: <审查范围>
files: <文件列表>
rules: <读到的规则文件>
---

<对话输出的完整报告>
```

落档后在对话里给摘要 + 落档路径，让用户可追溯。

## 五、约束

- **只读**：审查只读代码与规则，不修改被审文件（修是用户的事）。
- **规则缺失处理**：若项目 `.claude/rules/java-*.md` 与 `known-bad-patterns.md` 一个都没有，告知「未找到后端规则文件，本 skill 依赖项目本地规则」并结束——**不凭 skill 自带记忆审**，避免规则漂移。
- **不做主观架构评价**：只对照规则文件可验证的条目，不评「这个设计不好」。
- **不扫生成物**：`target/` 跳过（含 MapStruct 生成的 `*Impl.java`）。
