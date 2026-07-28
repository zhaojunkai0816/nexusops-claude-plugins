# Known Bad Patterns（AI 不知道就会写错的陷阱清单）

> 结构化踩坑清单（D5 自进化载体）。每条 `❌ 错误 → ✅ 正确 → 为什么`。时序经验流见 `MEMORY.md`，本文件是它的结构化提炼。
> 后端规则详见 `java-coding:java-coding-style` 的 references/java-code-style.md、java-error-response-convention（项目特化，agent 运行时 Grep 项目全局异常处理器现状）；前端详见 `react-coding` 的前端 reference react-tailwind。

## 后端（Java / Spring Boot 3 / DDD）

### javax → jakarta
- ❌ `import javax.validation.constraints.NotNull;` / `javax.servlet.*`
- ✅ `import jakarta.validation.constraints.NotNull;`
- **为什么**：Spring Boot 3 切到 jakarta 命名空间，`javax.*` 包不存在，编译直接报错。

### 禁类级 @Validated（参数校验用方法参数级 @Valid）
- ❌ Controller 类上标 `@Validated`（想触发 page 的 `@Min` 等方法级校验）
- ✅ GET 对象绑定：方法参数标 `@Valid`（`page(@Valid XxxQueryRequest req)`），触发 `BindException` → 400 + 10001；POST `@RequestBody`：方法参数标 `@Valid`/`@Validated`，触发 `MethodArgumentNotValidException`
- **为什么**：类级 `@Validated` 会让该类所有方法的 `@RequestParam`/`@PathVariable` 都走 `ConstraintViolationException`（40002），范围误伤、语义错位（GET 对象绑定的字段级校验应走 `BindException`→10001 带字段错误 map）。项目惯例：校验一律在**方法参数级**标 `@Valid`（`@RequestBody` 可叠 `@Validated`），`GlobalExceptionHandler` 已处理 `BindException`（GET 绑定）与 `MethodArgumentNotValidException`（POST body），统一返 10001 + 字段错误。

### junit4 死配置，实际用 JUnit 5
- ❌ `import org.junit.Test;` / `import org.junit.runner.RunWith;`（JUnit 4，受项目 base 父 pom 里 `<junit.version>4.13.2</junit.version>` 死配置误导，按项目实际）
- ✅ `import org.junit.jupiter.api.Test;` / `@ExtendWith(MockitoExtension.class)`（JUnit 5 Jupiter，经 `spring-boot-starter-test` 引入）
- **为什么**：Spring Boot 3 的 `spring-boot-starter-test` 默认带 JUnit 5；pom 那个 junit4 版本属性是模板残留、无依赖引用。引 junit4 的 `@Test` 默认不被 surefire 执行（需加 vintage-engine 才识别）。单测写法见 skill `java-unit-test`。

### 禁用 saveOrUpdate
- ❌ 一个 `service.saveOrUpdate(entity)` 同时处理新增和更新
- ✅ create（`save()`/`insert()`）与 update（`updateById()`）在 domain/infra/biz/web **全层拆开**，权限码 `add`/`edit` 精确对应
- **为什么**：混用导致权限边界模糊、审计不清。标签 upsert 是唯一例外。

### MyBatis-Plus 清空字段须 lambdaUpdate 显式 set null
- ❌ `entity.setField(null); service.updateById(entity);` 以为清空了字段（NOT_NULL 策略跳过 null，字段原值保留）
- ✅ `lambdaUpdate().eq(归属).isNull(回收站).set(Po::getField, null).update();` 显式 `.set(字段, null)` 绕过 NOT_NULL 策略；DDL `NOT NULL` 列须同步放开 NULL 或置语义值（如 `0`/`ORIGINAL`），否则约束报错
- **为什么**：MyBatis-Plus 默认 `FieldStrategy.NOT_NULL`，`updateById` 跳过 null 字段 -> 字段未被清空；即便不跳过，`NOT NULL` 列写 null 也触发约束。参考项目内已有清空字段的 repo impl（示例，按项目实际类名，如断开引用清空 originId/sourceLibraryId/sourceLibraryScope/syncStatus/isModified 的场景）。

### 业务枚举必须 code+label
- ❌ `public enum Status { ACTIVE, INACTIVE }` + DB/JSON 存 `name()`
- ✅ 枚举带 `code` + `label` 双字段，DB/JSON 用 code（如 `"ACTIVE"`），前端展示用 label
- **为什么**：`name()` 耦合代码标识，重命名即灾难；code 稳定可演进、label 可读。镜像项目内已有的 `code`+`label` 枚举做法（示例，按项目实际类名）。

### 业务代码不做数据清理
- ❌ 应用内 `@Scheduled` 清理过期数据 / purge 逻辑
- ✅ 业务代码只管业务；数据保留/清理/purge 策略归 DBA，**Mapper 保持空**
- **为什么**：清理是运维决策，混入应用致职责不清。仓内强惯例：Mapper 空是常态。

### 注释禁单行 / 禁行尾
- ❌ `/** 单行 javadoc */`（含字段级，如 `/** Redis 命名空间 */`）/ `int x = 1; // 初始化`
- ✅ javadoc 一律多行，**无论类/方法/字段**，`/**` 与 `*/` 各自独占一行：
  ```java
  /**
   * Redis 命名空间
   */
  private static final String NAMESPACE = "acl";
  ```
  方法内单行注释在被注释语句**上方另起一行**用 `//`，多行用 `/* */`
- **为什么**：仓内强惯例（`code-style-comments-and-commits`）；3 层 javadoc 规范。单行 `/** xxx */` 在字段上最易被误用，必须拒绝。
- **扫描边界（grep 统计时排除，勿误改）**：
  - javadoc `<pre>` 示例块内的 `//`（行首 ` * `，如 `LuaScriptManager` 的 `* "token:jti:" + jti, // KEYS[1]`）——是文档示例代码，非真实注释。
  - 字符串字面量内的 `//`（如 `System.out.println("   // ...")`）——不是注释。
  - builder / 流式链里的对齐行尾注释（如 `DateTimeFormatterBuilder` 每个 `appendValue` 后跟字段说明）——仍属违规需改，但改法是「整块字段说明整合到链上方一两行注释」，而非逐调用挪上去（避免膨胀）。
  - 已是多行的 javadoc（`/**` 单独行、`*/` 单独行）与空 `/** */` 不在单行 javadoc 统计内。

### Snowflake ID 序列化
- ❌ VO 用 `Long id` 直接 Jackson 序列化（输出 JSON number，前端丢精度）
- ✅ 全局 Long→String 序列化（`@JsonSerialize` 或 Jackson 模块）；前端 id 类型 `string | number`，URL 参数/比较/key 直接用 string
- **为什么**：19 位雪花 ID 超 JS `2^53`。后端 Long 序列化是**已知债**（`id`/`libraryId`/`assigneeId` 同款），新增字段应避免同款债。

### base↛common 单向依赖
- ❌ `SecurityContextUtils`（base）引用 `WorkspaceContext`（common）
- ✅ base 不能依赖 common；跨层调用迁调用方到 common 侧
- **为什么**：pom 依赖单向（base 是底层），反向引用会循环依赖。

### 网关 WebFlux 必须排除 tomcat-embed-core
- ❌ 网关只设 `spring.main.web-application-type=reactive`
- ✅ pom 排除 `tomcat-embed-core` + 设 `web-application-type=reactive`
- **为什么**：不排除会触发 `ServletWebServerFactory` 致 Tomcat 启动、WebFlux 路由失效（仅设 reactive 不够）。

### path 变量提取常量名
- ❌ `HandlerMapping.URI_TEMPLATE_ATTRIBUTES`
- ✅ `HandlerMapping.URI_TEMPLATE_VARIABLES_ATTRIBUTE`
- **为什么**：常量名易记错；`PathContainer` 在 `org.springframework.http.server`（非 `web.util.pattern`）。

### base 改动后须 mvn install
- ❌ 改 base-core 后直接编译 common
- ✅ 项目 base 模块（若有）`mvn install -DskipTests` 全量 base，再编译 common
- **为什么**：否则 `.m2` 的 base-web jar 陈旧，common 编译报 `RequestMappingHandlerMapping` 找不到。

### 禁用 hutool，字符串走 commons-lang3、集合判空走 Spring CollectionUtils
- ❌ `import cn.hutool.core.util.StrUtil;` / `cn.hutool.core.collection.CollectionUtil;`，或 pom 引 `hutool-all`
- ✅ 字符串判空/trim 用 `org.apache.commons.lang3.StringUtils`（`isBlank`/`isNotBlank`/`trim` 与 hutool 语义一致、null-safe）；集合判空用 `org.springframework.util.CollectionUtils.isEmpty`
- **为什么**：commons-lang3 已覆盖字符串场景；其只有数组的 `ArrayUtils`、无集合版 `CollectionUtils`，故集合判空走 Spring 自带（零新增依赖）。hutool 是大而全工具包，引入即拉入 JWT/加密/HTTP 等无关能力，违背工具最小化。

### 跨服务别重复造 base 已有的通用工具（PageResult/PageUtil）
- ❌ 某服务自造分页结果 + MyBatis-Plus 分页 facade（示例类名 `PageResult`/`PageUtil`，按项目实际类名），逐字照抄 base 的对应通用类（连 `@author` 都抄），多处引用自造版
- ✅ 通用分页基建**用 base 的**：项目 base 的分页结果类（示例 `PageResult`，按项目实际）+ 分页 facade（示例 `PageUtil`，按项目实际，带单测）；各服务 domain/infra/biz/web 已传递依赖 base-core，infrastructure 已依赖 base-persistence，无需补依赖
- **为什么**：base 已有的通用能力（无业务语义、换个项目也能用），下游服务**抄一份**就是跨服务重复造轮子——签名一字不差的两份代码，维护面翻倍，base 改了下游不跟。判据：工具类先 grep 项目共享基建（若有）有没有同名的（示例包 `org.项目.core.*` / `org.项目.persistence.*`，按项目实际包名），有就用、别自建。同服务内某模块早已用 base 版、另一模块却自造，并存暴露了不一致。

### 禁手写防御性校验，用项目 base-validation 注解（若有）
- ❌ Request 字段手写 `@Pattern` 校验手机号/身份证；Controller/Service 里手写 `if (!Arrays.asList(0,1,2).contains(gender))` 校验枚举；散落各处手写密码强度正则
- ✅ web 层入参用项目 base-validation 注解（示例 `@Phone`/`@IdCard`/`@Gender`/`@EnumValue(enumClass = XxxEnum.class)`/`@Password`/`@Url`/`@DateTime`/`@NoSpaces`/`@LongRange`/`@Distinct`，按项目实际注解；邮箱用内置 `@Email`）。详见 `java-coding:java-validation`
- **为什么**：手写正则易漏边界（身份证漏校验码、手机号漏第二位 3-9）、枚举新增要改多处、散落难维护；本包注解已覆盖边界（`@IdCard` 走 GB 11643 三步校验、`@EnumValue` 反射读 `getCode()` 自适应 Integer/String）。枚举入参一律标 `@EnumValue`，与 Jackson `@JsonCreator` 两道闸（防御深度）。注：`@EnumValue` 若只有 `enumClass()` 属性、无 `value()`，**必须显式写 `@EnumValue(enumClass = Xxx.class)`**，简写 `@EnumValue(Xxx.class)` 编译不过（按项目实际注解 API）。

### 库级权限校验必须声明式（@RequireLibraryPermission，示例注解按项目实际）
- ❌ 新增库内写接口手调 `xxxLibraryMemberBizService.assertCaseEdit(...)` / `assertManage(...)`（示例方法名，按项目实际）
- ✅ Controller 方法标项目对应库级权限注解（示例 `@RequireLibraryPermission(LibraryPermissionCode.CASE_EDIT)`，按项目实际注解/码），切面从 `@PathVariable("libraryId")` 自动取库 id 判定
- **为什么**：手调靠人记得，漏一个就裸奔越权；声明式注解 + AOP 强制。存量手调渐进替换，`assertXxx` 保留作 Service 层内部调用。

### 超管/空间管理员判定走 ACL 缓存，不读网关可信 header（示例按项目实际）
- ❌ 后端侧判超管读网关注入的 `X-Super` header（网关 `AuthGlobalFilter`（示例类名）若注入 `r.isSuper?"1":"0"`，但后端不据此放权）
- ✅ 注入项目对应 ACL 缓存（示例 `PlatformAclCache`，按项目实际类名），调 `isSuperAdmin(userId)` / `isWorkspaceAdmin(workspaceId, userId)`（Feign 查权限源服务 + 缓存 + fail-soft，按项目实际）
- **为什么**：后端对网关不做信任假设--身份自解 JWT（`SecurityContextUtils` 示例，按项目实际），超管/空间管理员再 Feign 向权限源服务（判定真相源）复核，与身份自验一致；`X-Super` 头可被绕过网关伪造，后端不读它（越权风险）。**网关是唯一入口**：前端/调试/pytest 一律走网关端口，禁止直连后端服务端口（绕过网关 = 越权）。Feign + 缓存兜性能。

### MQ 消费者禁抛业务异常
- ❌ `onMessage` 里 `Long.parseLong(userId)` 等解析/校验失败直接抛异常
- ✅ try-catch 跳过非法数据 + 记 warn 日志，合法项正常处理；全非法则跳过不抛
- **为什么**：RocketMQ 消费者抛异常触发默认 16 次重试后进死信，单条非法数据拖垮整批。参考项目内已有 MQ 消费者实现（示例，按项目实际类名）。

### 重载方法传 null 字面量歧义
- ❌ `MessageQueueUtils.destination(topic, null)` 当存在 `destination(String,String)` 与 `destination(String,MessageSendOptions)` 两重载时
- ✅ 强转类型：`destination(topic, (MessageSendOptions) null)`；或用类型化变量传入
- **为什么**：null 字面量同时匹配多个引用类型重载，编译器报「引用不明确」。生产代码参数多为类型化变量（不歧义），测试或直接传 null 时易踩。

### BizException 无 (ResultCode, String, Throwable) 三参构造
- ❌ `throw new BizException(CommonResultCode.INVALID_PARAM_VALUE, "msg", cause)`（带 cause）
- ✅ `throw new BizException(CommonResultCode.INVALID_PARAM_VALUE.getCode(), "msg", cause)`（用 `(int, String, Throwable)` 构造，`ResultCode.getCode()` 取码）
- **为什么**：`BizException` 仅有 `(ResultCode)`、`(ResultCode,String)`、`(int,String)`、`(int,String,Throwable)`、`(String)` 五个构造，**没有** `(ResultCode, String, Throwable)`。AOP/校验场景要带 cause 抛业务异常时易踩，编译报「无法将 ResultCode 转为 int」。参考项目 base-lock 的 SpelKeyParser（示例，按项目实际模块/类名）。

### optional 依赖不传递 + @ConditionalOnClass 不够，看 Bean 用 @ConditionalOnBean
- ❌ base-web 依赖 base-observability 标 `<optional>true</optional>`，而 web 的 `WebMvcConfig` 构造注入 `RequestMetricsInterceptor`（observability 类）→ 下游 platform 经传递拿不到 observability jar → 启动 `ClassNotFoundException`
- ❌ log 包 `MqAuditLogConfiguration` 只标 `@ConditionalOnClass(MessageQueueSender.class)` 就装配 publisher → test 侧类路径有 mq 包但未配 `producer.group`（base-mq 惰性装配，`MessageQueueSender` Bean 不在）→ 注入不存在的 Bean 失败启动
- ✅ ① 装配级硬依赖（WebMvcConfig 注入 Bean）的模块依赖**不标 optional**（必依赖传递）；仅"用几个类、缺了不崩"的（如 GlobalExceptionHandler 用 security 异常类）才 optional。② 装配 Bean 时条件不只看类在不在，要看 Bean 在不在：`@ConditionalOnClass(X.class)` + `@ConditionalOnBean(X.class)` 叠加，类在且 Bean 在才装配
- **为什么**：`optional` 依赖不传递给下游；`@ConditionalOnClass` 只判断类在类路径（jar 在），不判断容器里有没有 Bean——base-mq 惰性装配（配 `producer.group` 才有 `MessageQueueSender` Bean），纯消费者服务有 jar 无 Bean。两种坑都导致"类在/Bean 不在"的装配失败。参考项目 base-log 的 `MqAuditLogConfiguration`、base-web 的 observability 依赖（示例，按项目实际模块/类名）。

## 前端（React 19 / antd v6 / Tailwind v4）

### 禁原生色阶与硬编码色值
- ❌ `bg-blue-500` / `text-[#fff]` / `style={{ color: '#1677ff' }}` / `.css` 里 `#xxxxxx`
- ✅ 语义 token：`bg-primary` / `text-fg` / `border-line` / `rounded-lg`
- **为什么**：`react-coding` 的前端 reference react-tailwind §1。色值必须经 ConfigProvider 扩 antd seed，Tailwind 只负责 `var(--ant-*, 兜底)` 绑定。

### `@reference` 不能用 `@/` 别名
- ❌ `@reference "@/styles/tailwind.css";`
- ✅ `@reference "../../styles/tailwind.css";`（相对路径）
- **为什么**：`@tailwindcss/postcss` 在 PostCSS 层自己解析路径，不走 webpack/tsconfig 的 `@/` 别名。写了会报 `Can't resolve '@/styles/...'`，dev server 起不来。改 CSS 报旧错先清 webpack 缓存。

### scoped CSS 必须项目命名空间前缀全拼
- ❌ `.nx-table-host { }` / `--dt-body-h: 320px;`（缩写前缀，难检索、易撞名）
- ✅ `.<项目前缀>-table-host { }` / `--<项目前缀>-table-body-h: 320px;`（示例按项目实际前缀全拼，如 `nexusops-`）
- **为什么**：`react-coding` 的前端 reference react-tailwind §6。产品级命名空间，全拼便于全局检索、避免与 antd/Tailwind 类名相撞。组件角色用单段（`table` 不叠成 `<项目前缀>-table`）。

### 静态方法必须走 `<App>` bridge
- ❌ 直接 `message.success('ok')` / `Modal.confirm({...})`（静态方法）
- ✅ `<App>` 包裹根 + `App.useApp()` 拿 `message`/`modal` 实例
- **为什么**：静态方法注入未分层样式，压过 `@layer antd`，弹窗后铃铛变小不恢复。全项目静态调用已批量转完、`tsc` 零错，别再引入新的静态调用。

### Snowflake ID 禁 `Number()`
- ❌ `Number(id)` / `parseInt(id)`（19 位丢精度）
- ✅ id 类型 `string | number`，直接当字符串用
- **为什么**：超 `2^53`，`Number()` 截断成错误值。

### 诊断：首进页面样式错乱（按钮/输入文字变黑）
- 根因：Umi 自动 import 的 `antd/dist/reset.css` **未分层**，压过 `@layer antd`
- 修：确认 reset.css 已被 alias 置空；**先查未分层 reset，再查 state**，别反向

### Vitest + jsdom：hook 测试崩溃「TextEncoder instanceof Uint8Array」
- ❌ `pnpm test:run` 跑 hook 测试（import `@umijs/max` 等经 esbuild 转换的模块）报 `Invariant violation: "new TextEncoder().encode("") instanceof Uint8Array" is incorrectly false`，套件整体挂掉、零用例跑
- ✅ `tests/setup.ts` 用 Node 原生 `TextEncoder`/`TextDecoder` 覆盖 jsdom 注入版：
  ```ts
  import { TextDecoder, TextEncoder } from 'node:util';
  globalThis.TextEncoder = TextEncoder as unknown as typeof globalThis.TextEncoder;
  globalThis.TextDecoder = TextDecoder as unknown as typeof globalThis.TextDecoder;
  ```
- **为什么**：jsdom 29 注入的 `TextEncoder` 返回的 `Uint8Array` 与 jsdom 的 `Uint8Array` 构造器不一致，esbuild 依赖该 invariant 崩溃。纯函数测试不 import 经 esbuild 的模块故不暴露，hook 测试一 import `@umijs/max` 即触发。Node 原生 `util.TextEncoder` 返回全局 `Uint8Array` 实例，invariant 成立。这是 vitest + jsdom 29 + 任何经 esbuild 的模块（umi/webpack 链产物）的通用陷阱，不限于本项目。配 hook 测试 mock 模式（`vi.hoisted` 提升、`@umijs/max` 顶层 mock、`importActual` 保留常量）见 `src/hooks/*.test.tsx`。

## 协作

### commit 禁 AI 署名 trailer
- ❌ 末尾加 `Co-Authored-By: Claude ...` / `🤖 Generated with [Claude Code]` / `Generated-by:`
- ✅ 正文结束即结束，无任何 trailer；commit message 中文 + conventional-commits
- **为什么**：项目规范明确禁止，**覆盖 Claude 的默认署名行为**。

### 根目录是 workspace repo，直接提交；子项目才用 git -C
- ❌ 误以为根目录「禁直接 git」、把 `.claude/` 改动也用 `git -C` 找子仓库提交——根目录本身就是 workspace git repo（remote 按项目实际），跟踪 `.claude/`、`AGENTS.md`/`CLAUDE.md`/`MEMORY.md`、`Taskfile.yml`、`deploy/` 等根文件
- ✅ 根目录改动直接在根目录 repo 提交（或根目录内 git）；**子项目**（项目各顶层独立子仓，按项目实际）才是独立 git repo，操作必须 `git -C <子项目>`
- **为什么**：根目录是工作空间 repo（跟踪 `.claude/` 配置），各子项目是独立 repo（非 submodule）。混淆会要么把根配置改动漏提交、要么把子项目改动错提交到 workspace repo。真相源见 `AGENTS.md` §仓库布局。

### 验证新代码禁用单服务部署脚本
- ❌ 改了后端代码用 `deploy/deploy-<svc>-dev.sh`（单服务）重启来跑 pytest 验证
- ✅ 验证一律用 `deploy/deploy-compose-dev.sh`（compose 全栈）
- **为什么**：单服务脚本用 `.env` 的 DB 连接（非 compose 注入的 `DB_HOST=postgres`），连的是 `.env` 指向的库（常是旧的 / 远程的），**不是 compose postgres 的 fresh 库**——会因 Flyway checksum 不匹配启动失败、或连错库白测。单服务脚本仅限隔离调试某服务实例（须网关在跑）。

### Flyway 迁移：本地开发折回原始 SQL，不堆增量文件
- ❌ 本地开发期给已应用的迁移加 `V1.1.x` 增量文件 / 改 DDL 只新建迁移不改原始
- ✅ fresh-DB 开发下，schema 变更**直接改最早的原始建表 SQL**（`V1.0.x`），净效果折回；增量迁移确认冗余后**删除**
- **为什么**：每次部署全新库、迁移重跑，**不需要迁移历史**。DDL 折回原始建表 SQL；纯数据补丁若已被 Java seeder（示例 `RbacDataSeeder`，按项目实际类名）覆盖则直接删。改了 checksum 无需额外操作——`deploy-compose-dev.sh` 默认就删 DB 卷重建（fresh-DB）。仅本地开发；生产须标准 Flyway 不可变迁移。

### pytest 测试目录禁用连字符
- ❌ `tests/epic-workspace-management/`（连字符）放 `__init__.py` 或建模块级 conftest
- ✅ `tests/epic_workspace_management/`（**下划线**，合法 Python 包名，对应 requirements kebab 名）
- **为什么**：连字符不是合法 Python 包名，pytest 按包导入报 `ModuleNotFoundError`。下划线才能 `__init__.py` + 模块级 conftest。详见 `pytest:api-test-method` 的 reference。

### 写 PRD：DDL 用 PostgreSQL
- ❌ 写 PRD 时用 skill 默认 / 臆测的 DDL 方言（MySQL 等）
- ✅ DDL 用 **PostgreSQL**（`CITEXT` / `JSONB` / `GENERATED BY DEFAULT AS IDENTITY`，与 Flyway 迁移脚本一致）
- **为什么**：PRD 给工程消费，要与实现一致；项目数据层是 PostgreSQL。

### PRD 审核循环不升版
- ❌ 每轮审核就 bump 版本 / 记 CHANGELOG
- ✅ 审核循环保持版本不变；**最终确认**才定 `V0.0.1`
- **为什么**：审核中的版本 churn 是噪音。

### 协作流程偏航（触发即停，见 [collaboration-contract.md](collaboration-contract.md)）
- ❌ 绕过「成功标准」直接谈总目标 → ✅ 每步给可验证标准（编译过 / 测试绿 / `code==0`）
- ❌ 不读 rule / memory / 代码就改（如没看 known-bad-patterns 就写 `javax`）→ ✅ 先读相关约束
- ❌「应该」「大概」「通常」替代证据 → ✅ 客观证据（Gate 跑过）
- ❌「这块改完了」当「整个需求完成了」→ ✅ 所有单元 + 所有 Gate 都过
- **为什么**：偏航 = 脱离契约，AI 产出不可预测。详见 D4 协作契约 rule。

### requirements 文档禁掺权限码 / 作用域 / 技术机制（别跟既有坏样走）
- ❌ 写或改 requirements 文档时，见现有 `_index.md` / story 里已有 `platform:*` / `system:*` / `@RequirePermission` / `PLATFORM_ADMIN` / `scope` 等，就照着加 → 把技术实现细节（权限码、作用域裁定、鉴权机制）写进产品文档
- ✅ requirements 一律**产品视角**：写「需要平台管理员权限」「平台定义模块是组织/空间可选能力的上界」，不写 `platform:module:*` / `system:module:*`→`platform:module:*` 裁定 / `@RequirePermission` 码；权限码归 `architecture/权限架构设计.md`，不归 requirements
- ✅ 遇到既有 requirements 文档里已有权限码：**不跟样、不大改**——新增/追加内容保持干净（不新引入），历史遗留违规单独报告给用户，不在当前任务里擅自大改
- **为什么**：`product-design:product-design-method` 的 references/requirements-lifecycle.md §三红线：requirements 是产品设计文档，禁掺权限码 / API 路径 / 类名 / scope / 技术机制。「现有文档这么写」≠「正确」——部分既有 requirements 文档里已有的权限码/作用域裁定是早于规则的技术债，跟样等于复制违规。技术作用域裁定（哪个 `system:*` 归 `platform:*`，按项目实际作用域）是架构决策，归 architecture，不归产品需求。

### ecj 病桩 class 污染 target/classes（"bean 找不到但源码明明有"）
- ❌ 报 `required a bean of type 'XxxConverter' that could not be found`，源码 / MapStruct 生成的 `.java` / `target/classes` 里的 `.class` 都看着正常，就直接怀疑 ComponentScan / MapperScan 配置、去改注解包路径
- ✅ 先用 `javap -v target/classes/.../XxxImpl.class | grep -iE 'Unresolved|MissingTypes|InconsistentHierarchy|cannot be resolved'` 查 **ecj 病桩标记**：三标记任一命中 = 这个 class 是 Eclipse 编译器(ecj)编译失败时产出的占位 class（方法体是 `ldc "Unresolved compilation problem..."` 抛 Error、带 `@Component` 但类型层级断裂），`mvn package` 增量编译跳过它、把脏 class 打进 jar，Spring 注册时类型不匹配 → bean 找不到
- ✅ 修复：`mvn clean compile -pl <模块> -am`（强制 javac + mapstruct-processor 重新生成正常 impl）→ `javap -v` 验证无三标记 → 重新部署。**`clean` 是关键**，不 clean 增量编译跳过脏 class
- ✅ 防复发：项目 `deploy/deploy-lib.sh` 的 `maven_package()` 应在 package 前必调 clean（重试+rm -rf 兜底+失败 die，按项目实际脚本），**走 `deploy-compose-dev.sh` = clean 已自动做**；真正风险是绕过脚本用 IDE 直接 Build Image（用 IDE ecj 增量编译的脏 target/classes 打包），故构建镜像一律走 `deploy-compose-dev.sh`（与 `devops:devops-method` 的 reference local-deployment 红线一致），无需改脚本
- **为什么**：IDE 的 ecj 增量编译在类型未解析时仍生成带 `@Component` 的占位 class 写进 `target/classes`，绕过脚本的 clean 直接 `docker build` 会把脏 class 打进 jar。难诊断因为源码正常、`.java` 正常、`.class` 文件存在且带注解——只有反编译看常量池才发现是病桩。典型场景：某 Controller 注入 MapStruct converter 失败、容器 crash-loop，根因是镜像构建绕过了脚本（脚本已防）；走 `deploy-compose-dev.sh` 重新部署即修。
- **补充新根因（非 IDE，Maven build 本身随机）**：即使走 `deploy-compose-dev.sh`（clean 已做），`mvn package` 仍偶发产出坏桩——根因有二：① **`.claude/worktrees/<name>/` 的 pom 副本污染 Maven reactor**（worktree 含完整子模块 pom，Maven 扫到导致类解析歧义）→ 删 worktree 缓解；② **maven-compiler-plugin 3.11.0 + MapStruct 编译竞态**（generated-sources 与主源码编译顺序不保证，主源码未编译完时 MapStruct 已生成坏桩）→ 随机复现，**重试 build 可解**（`for i in 1..5; do mvn package; javap 查 stub; 好则 break; done`）。根治建议：base pom maven-compiler-plugin 加 `<proc>full</proc>` 强制注解处理与编译顺序（影响全局，需 base bump + 下游同步）。诊断：`javap -v target/classes/.../*Impl.class | grep -cE 'Error|Unresolved'`，>0 即坏桩。

### CRG daemon CLI 陷阱：status 退出码恒 0 + not running 含 running 子串
- ❌ 写脚本判断 code-review-graph daemon 是否运行时用 `if code-review-graph daemon status; then ...`（靠退出码）或 `daemon status | grep -q "running"`（裸匹配 running）
- ✅ `daemon status` 退出码**恒为 0**（不论是否运行，命令成功输出状态即返回 0），**必须解析输出内容**；且 `not running` 包含 `running` 子串，须锚定格式 `grep -qE "^Daemon:\s+running"`（匹配 `Daemon:  running`，排除 `Daemon:  not running`）
- ✅ `daemon start` 是异步的——fork 后立即返回，daemon 真正就绪需 1-2 秒，脚本跑完立即查 status 可能仍 not running，等几秒才显示 running；`daemon start` 在已运行时退出码也 0（stderr 有 "already running" 噪音），故先 status 判断再 start 避免刷屏
- **为什么**：给 CRG 加 SessionStart 自启 daemon hook（`.claude/hooks/crg-session-start.sh`（crg-auto-update 插件））时，初版用退出码判断、二版用裸 `grep "running"`，两版都把"未运行"误判成"已在跑"，`daemon start` 永不触发。CRG 是探索代码首选工具的基座（`CLAUDE.md`），hook 失效 = 图谱停在旧版本 = "版本不对"。

## base 子模块创建（脱敏/加密包踩坑）

### MyBatis BaseTypeHandler 版本：用 3.5.x 不用父 pom 的 mybatis.version
- ❌ 新 base 模块引 `org.mybatis:mybatis` 用 `${mybatis.version}`（=3.0.5，父 pom 属性）→ `extends BaseTypeHandler<String>` 报"不带有参数"、`getNullableResult(ResultSet,int)` 报"不覆盖"
- ✅ 用 **3.5.19**（与 base-persistence 经 mybatis-plus 传递的 mybatis core 对齐）。3.5.x 的 `BaseTypeHandler<T>` 是泛型类、有 `(ResultSet,int)` 抽象方法；3.0.5 是非泛型、无该方法
- **为什么**：父 pom 的 `<mybatis.version>3.0.5</mybatis.version>` 是 **mybatis-spring-boot-starter 的版本**（死配置），不是 mybatis core。core 实际是 3.5.19（mybatis-plus 传递）。新模块直接引 core 要显式写 `3.5.19`，别用父属性。参考项目 base-encrypt 的 TypeHandler（示例，按项目实际模块/类名）。

### Jackson BeanSerializerModifier：assignSerializer 返回 void + 泛型要 raw 转换
- ❌ `writer.assignSerializer(new DesensitizeSerializer(strategy))` 当 `DesensitizeSerializer extends JsonSerializer<String>` → 编译报"无法转换为 JsonSerializer<Object>"
- ✅ 两点：① `assignSerializer` **返回 void**、原地改写 writer（不是 builder 风格），先 `assignSerializer` 再 `set` 回列表；② 形参是 `JsonSerializer<Object>`，自定义 `JsonSerializer<String>` 要 `@SuppressWarnings("rawtypes") (JsonSerializer) cast` raw 转换（Jackson 惯例，运行期只 writeString 不依赖协变）
- **为什么**：`BeanPropertyWriter.assignSerializer` 签名 `void` 且要 `JsonSerializer<Object>`；不 raw 转换泛型编译不过。参考项目 base-desensitize 的 `DesensitizeSerializerModifier`（示例，按项目实际模块/类名）。

### base 库注册脱敏模块：直接 registerModule，不引 spring-web
- ❌ base 库用 `Jackson2ObjectMapperBuilderCustomizer` 注册 Jackson 模块 → 拽进 **spring-web**（`Jackson2ObjectMapperBuilder` 在 spring-web），base 库不应依赖 web 栈
- ✅ 定义 `@Bean InitializingBean`，注入容器内 `ObjectMapper`（`@ConditionalOnBean(ObjectMapper.class)`），直接 `objectMapper.registerModule(module)`。与 base-web 的 Long→String customizer 共存（同一 ObjectMapper 上）
- **为什么**：base 库要纯粹，不拽 web 栈。`JsonComponent` 也替代不了（它注册序列化器 bean，不挂 `BeanSerializerModifier`，做不了"按字段注解动态选策略"）。参考项目 base-desensitize 的 `DesensitizeAutoConfiguration`（示例，按项目实际模块/类名）。

### 脱敏 ThreadLocal 必须 API 封闭 try-finally
- ❌ `DesensitizeContext` 暴露 `set/remove` 给外部，业务忘了 finally 清理 → Tomcat 线程池复用、后续请求误判"跳过脱敏"致数据泄漏
- ✅ 只暴露 `runWithoutDesensitize(Runnable)` / `(Supplier<T>)`，内部 `try { set(TRUE); task.run(); } finally { remove(); }` 强制清零；**不**暴露 set/remove
- **为什么**：ThreadLocal 泄漏是脱敏开关类最危险的坑，API 封闭从源头杜绝。参考项目 base-desensitize 的 `DesensitizeContext`（示例，按项目实际模块/类名）。

### 加密 TypeHandler + XML 动态 SQL：必须显式 typeHandler
- ❌ MyBatis XML `<if>` 里 `#{phone}` 不带 typeHandler → 写明文、绕过 `@TableField(typeHandler=EncryptTypeHandler.class)`
- ✅ XML 动态 SQL 显式 `#{phone, typeHandler=EncryptTypeHandler}`；推荐用 MyBatis-Plus LambdaQueryWrapper / MP API（TypeHandler 自动生效）。MP `MetaObjectHandler` 自动填充不冲突（填审计字段，不碰加密列）
- **为什么**：`@TableField(typeHandler=...)` 只对 MP 自动生成的 SQL 生效，手写 XML 不带 typeHandler 走默认 StringHandler 写明文。参考项目 base-encrypt package-info（示例，按项目实际模块）。

### 幂等防连点用 RBucket.trySet，不用 RLock；mock RBucket 泛型用 doReturn
- ❌ 防用户连点重复提交用 `@DistributedLock`（方法结束 `finally` 释锁 + watchdog 续期）——第一次返回后锁立刻释放，连点的第二次能立即拿锁再次落库，防不住
- ✅ 幂等用 Redisson `RBucket.trySet(value, ttl, unit)`（= Redis `SET NX EX`，**无 watchdog、TTL 内不主动释放、到期自然失效**），写固定 TTL token、方法结束不释。防超卖用 lock、防连点用 idempotent（两包互补，需同时防可两注解叠加）
- ❌ 测试 mock `RBucket<String> bucket` 时 `when(redissonClient.getBucket(k)).thenReturn(bucket)` 编译报「RBucket<String> 无法转换为 RBucket<Object>」——`getBucket` 返回 `RBucket<Object>`，泛型不协变
- ✅ 用 `doReturn(bucket).when(redissonClient).getBucket(k)` 绕过编译期类型检查（`doReturn` 形参是 Object）
- **为什么**：lock 是短持有锁防并发、idempotent 是长持有 token 防抖动，语义不同不可互相替代（`RLock` 方法返回即释防不住「返回后立即二次提交」）。参考项目 base-idempotent 的 `RedissonTokenStore` + `RedissonTokenStoreTest`（示例，按项目实际模块/类名）。

### 权限码禁裸字面量、须枚举为源 + 一致性测试守卫
- ❌ Controller `@RequirePermission("organization:user:add")` 裸字面量 + seeder `new ResourceSeed("organization:user:add", ...)` 裸字面量 + 前端 `access.has('organization:user:add')` 裸字面量——三处各自硬编码、靠人肉对齐，新增码易漏种/漏标/拼错
- ✅ 后端枚举为「单一真相源」：按业务域拆 `*PermCode` 枚举（示例目录 `common/security/permission/{organization,workspace,project}/`，按项目实际），**自带呈现元数据**（type/parent/module/sortOrder/path/icon/component/visible）+ `PermissionCode` 接口（示例接口名，按项目实际）；seeder 遍历枚举调工厂方法（示例 `PermissionCodeSeeds.from()`）零参数生成 `ResourceSeed`；Controller 仍用 `@RequirePermission` 字面量（Java 注解只能放编译期常量，枚举 `.code()` 不可用），但一致性测试（示例 `PermissionConsistencyTest`）双向校验「Controller ⊆ 枚举」「枚举 ⇔ seeder」
- ❌ 单文件枚举装所有权限码（示例 `OrganizationPermissionCode` 90 码 + 12 字段 = 千行，按项目实际规模）+ `new ResourceSeed(...)` 10 参数堆 3 行——文件大、写法丑
- ✅ 按业务亲缘拆域枚举，枚举自带呈现元数据使 seeder 零参数；新增权限码只改对应域枚举一处，seeder 零改动
- **parent 跨文件引用**：枚举 `parent()` 返回 `PermissionCode` 类型（非 String），跨文件引用用枚举常量（示例 `OrganizationRootPermCode.ORGANIZATION_ROOT`，按项目实际），类型安全、编译期校验，根返回 null
- **library:* 例外**（若有库级权限）：库级枚举可放在某服务 domain（示例 `LibraryPermissionCode`，不实现 common 接口），seeder 保留 `library:*` 字面量播种资源定义（按项目实际）
- **为什么**：权限码散落三处（seeder/Controller/前端）硬编码靠人肉对齐，拼错/漏种/孤儿码致权限空洞或 403；枚举为源 + 一致性测试 CI 每次跑，三处永远同步。参考项目对应的一致性测试（示例 `PermissionConsistencyTest` 在 web 模块，Controller⊆枚举）+ seeder 一致性测试（示例 `RbacDataSeederConsistencyTest` 在 infrastructure，枚举⇔seeder，按项目实际类名/模块）。

## 端到端交付 2.0（AI Coding 流水线）

### 需求文档写成技术设计（story 名是接口名 / AC 是字段契约 / 用户故事主语是"系统"）
- ❌ story 名是接口动作名（示例 `story-fetch-context-permissions`，按项目实际）+ AC 写「按作用域类型与标识拉取，返回该用户在该作用域内的权限点列表」（接口字段契约当 AC）+ 业务规则夹「作用域归属取自可信上下文、不可伪造」（技术机制）+ 用户故事「作为系统，我希望提供统一入口」（示例 `story-unified-authenticate`，系统不是用户）
- ✅ 重写为产品视角：feature 叫「我的身份与可见范围」（产品概念非接口名）；用户故事「作为平台用户，我希望登录后看到属于我的入口、看不到没权的，以便不被无关菜单干扰」（主语真实用户、价值是用户价值）；AC 用 Given-When-Then 写用户行为与业务结果「Given 我已登录，When 我进入工作台，Then 菜单与我被授予的全局权限一致——有权的可见、没权的不出现」；技术细节（字段清单/作用域标识/拉取时机/越权机制）标注「归详细设计/architecture」从产品 story **剥离移出**
- **正反成对**：原技术 story 是反例（接口名+字段契约+系统主语），重写后的 spec 是正例（产品名+用户行为 AC+剥离技术细节）。参考项目内已有的正例 spec 文档（由需求分析 subagent 产出、独立质检 subagent 复核，按项目实际 agent/路径）
- **为什么**：`product-design:product-design-method` 的 references/requirements-lifecycle.md §三红线——requirements 是产品设计文档，禁掺权限码/API/类名/scope/技术机制/DB 字段。「story 写成接口契约」是更隐蔽的违规：即便没写权限码，AC 用「返回 X/Y/Z 字段」「按作用域拉取」仍是后端接口的镜像，不是用户要做什么。判据：**AC 主语若是"拉取/返回/调用"等接口动词，或结果是字段清单，就是技术设计不是需求**。「story 讲做什么、spec 讲怎么呈现」同此理。修复用需求分析 subagent 重写 + 独立会话质检 subagent 复核（按项目实际 agent 配置）。**带真实样本的判例见 `product-design:product-design-method` 的 references/cases-e2e.md 判例一**（正例 spec + 反例原 story + 边界判定）。

### workflow 子 agent 写文件被权限拒（AbortError，非脚本错）
- ❌ 手写 workflow 脚本让 subagent `agent()` 调 `Write` 写产出物（如 spec 文档）→ workflow 在后台跑、权限提示无法交互确认 → `AbortError: The user doesn't want to proceed with this tool use` → 整条 workflow 失败，journal 只有 `started` 没 result
- ✅ **验证过的正解（方案 B）**：subagent **不碰文件系统**，产出内容经 schema 字段返回（如 `spec_content`/`report_content`/`plan_content`），workflow 把内容传给下游 agent（当字符串）或 return 给主会话，**由主会话（有交互权限）统一落盘**。下游 agent 不读文件、读 workflow 传入的字符串——这同时保证独立会话质检（reviewer 只看内容，不看 analyst 产出过程）。参考项目内 workflow 脚本 + 需求分析 subagent 定义（"不调用 Write 工具，内容经 schema 返回"，按项目实际路径）
- ✅ 应急修法（已弃用，改方案 B）：从 transcript 的 `tool_use.Write.input.content` 抠被拒内容、主会话 `Write` 落盘——能救但不可持续，每次失败都得人工抠
- ✅ 未验证的备选：subagent 定义加 `permissionMode: acceptEdits`（文档说 workflow 子 agent 始终 acceptEdits 并继承允许列表，但项目 settings 若覆盖写权限仍可能拦，未实测）
- **为什么**：workflow 子 agent 在后台独立 context 跑，权限提示没有交互终端可确认，被拒即 AbortError。这不是脚本逻辑错——script 没问题、subagent 产出也对，纯粹是权限交互在非交互通道失效。方案 B 把"写文件"这个需要权限的动作移出 workflow 子 agent、归主会话，从根上避坑。且 workflow 脚本本身无文件系统访问（文档约束），本来就不能在脚本里 Write。诊断：看 transcript 末尾 `tool_result.is_error=true` + 错误信息含 "user doesn't want to proceed" = 权限拒，非 bug。**带真实样本的判例见 `product-design:product-design-method` 的 references/cases-e2e.md 判例三**（反例 AbortError transcript + 正例方案 B + 边界）。

