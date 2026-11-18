---
name: java-error-handling
description: Java 后端错误响应与异常体系（HTTP 状态码 + 响应体业务码两层机制、全局异常处理器、错误码分段）。当用户要「抛业务异常、加错误码、写全局异常处理器、@RestControllerAdvice、错误怎么返回前端、BizException、HTTP 状态码和响应体 code 怎么分层、设计异常体系、401/403 在哪返回、Controller 要不要 try-catch」，或 review 异常处理/错误响应代码时使用。不要用于：REST 资源建模/URL/方法语义/分页契约（查 java:java-api-design）、校验注解怎么标（查 java:java-validation）、日志级别与格式（查 java:java-logging）。
user-invocable: false
paths:
  - "**/*.java"
---

# java-error-handling —— 错误响应与异常体系

> 本 skill 讲**错误怎么从业务代码流到前端**：两层机制、统一响应体、异常三分层、错误码分段、全局异常处理器，以及异常部署位置错了一层就没人接的坑。

> **基建类名约定**：下文 `ApiResult`/`ResultCode`/`CommonResultCode`/`BizException`/`SystemException`/`ParameterException`/`GlobalExceptionHandler` 等为团队 base 库的类名，其他项目按等价基建替换。

> agent 运行时 Grep 项目现状（`@RestControllerAdvice`、`ApiResult|Result<`、`BizException`）确认；项目没有等价基建时按 [`references/error-infrastructure.md`](references/error-infrastructure.md) 模板自建后全项目统一复用。

> 关联：
> - REST 契约层（资源建模/方法语义/分页）见 `java:java-api-design`
> - 校验注解怎么标见 `java:java-validation`（校验失败→400 的转换在本 skill）
> - 异常怎么打日志见 `java:java-logging`
> - 防护拦截类错误码（幂等/限流/熔断，皆业务级 200）见 `java:java-concurrency-guard`
> - 通用踩坑见 java-coding-style 的 references/java-pitfalls

## 一、两层机制：HTTP 状态码 vs 响应体 code（核心设计决策）

两类问题用两层机制表达，**不要混用**：

| 层 | 承载 | 语义 | 例子 |
| --- | --- | --- | --- |
| **HTTP 状态码** | 传输/协议层 | 请求是否在通信/系统层面成功 | 200、400 参数坏、401 未认证、403 无权限、404 不存在、500 服务器错 |
| **响应体 `code`** | 业务层 | HTTP 200 前提下业务执行的具体结论 | `code:20002` 被业务规则拒绝、`code:20010` 空间不存在 |

- **业务级错误（用户操作产生的「预期内」失败）返回 HTTP 200**，用响应体 `code` 区分——前端拿到 200 后按 `code` 决定提示与交互。
- **通信/系统级错误**走 4xx/5xx，由前端请求层（axios 拦截器类）统一弹提示，页面不重复兜底。
- 判定口诀：**用户改一改输入就能过的失败是业务级（200+code）；请求本身就坏了（格式/缺参/未认证）或系统坏了（DB/存储/未知）是通信/系统级（4xx/5xx）**。

<Good>
```
余额不足、库存不足、状态机非法转移、重复提交被幂等拦截 → BizException → HTTP 200 + code:20xxx
JSON 不可读、缺必填参数、类型不匹配、JSR-303 校验失败   → HTTP 400 + code:10xxx
令牌过期/无效/吊销、未带 token                          → HTTP 401 + code:11xxx
已登录但权限不足                                        → HTTP 403 + code:11005
接口地址不存在                                          → HTTP 404 + code:20001
DB 操作失败、文件存储不可达、未预期运行时异常            → HTTP 500 + code:30xxx/90000（通用文案，不泄堆栈）
```
</Good>

<Bad>
```
业务校验不过抛 RuntimeException          → 落兜底 500 + 90000，前端当系统故障，无法按业务分支
余额不足返回 HTTP 402/500                → 把业务失败塞进通信层，前端请求层统一弹错、页面拿不到业务码
用 HTTP 状态码表达一切 + message parse    → 前端只能 parse 中文 message 分支，文案一改全炸
所有错误都 200 + "error" 字符串          → 通信/系统级失败也 200，网关/监控/重试逻辑全部失明
```
</Bad>

## 二、统一响应体：ApiResult 模式

- **结构**：`{code, message, data}` 三字段，全 API 统一。`code = 0` 是**唯一成功码**，非 0 即失败。
- **只走静态工厂**：`ApiResult.success(data)` / `ApiResult.fail(ResultCode)`——不散落 `new ApiResult<>(手拼数字, 手拼文案)`。
- **`message` 可直显用户**：中文文案与 `code` 绑定在错误码枚举里定义一次；动态内容（「订单 123 不存在」）由抛出方覆盖 message，`code` 保持稳定。
- **前端靠 `code` 分支，不 parse `message`**——message 是给人看的，code 才是契约。
- 字段级校验错误（JSR-303）用 `data` 携带 `{字段名 → 错误消息}` map，不是把字段错误拼进 message。

## 三、异常三分层：业务代码抛什么

| 异常 | HTTP | 典型场景 | 日志级别 |
| --- | --- | --- | --- |
| `BizException` | **200** + 业务码 | 业务规则不通过（预期内失败）：状态机非法转移、前置条件不满足、幂等/限流拦截 | WARN |
| `ParameterException` | 400 + 参数段码 | 非 JSR-303 覆盖的参数不合法（语义级参数错误） | WARN |
| `SystemException` | 500 + 系统段码 | 基础设施故障：DB、文件存储、模板渲染失败（包装底层异常） | ERROR（带异常对象） |
| 认证类异常（如 `TokenExpiredException` 族） | 401 + 认证段码 | 令牌过期/无效/吊销 | WARN |

基类 `AbstractBaseException` 三个设计要点（自建时照办，模板见 reference）：

1. **继承 `RuntimeException`**：非受检，业务抛出不污染 Service/Controller 的 throws 列表。
2. **`code` 存 `int` 不存枚举**：构造期从 `ResultCode` 取码，之后异常携带稳定数值——跨序列化、跨日志输出不耦合枚举类型。
3. **code+message 收敛进异常**：全局处理器只须 `getCode()`/`getMessage()` 组装响应，业务层**抛异常即抛响应**。

核心纪律（AI 最易犯）：

- **Controller/Service 不手写 `return ApiResult.fail(...)`，不用 try-catch 包住异常转 fail**——错误路径统一走异常冒泡，由全局处理器收口。Controller 里出现 catch-BizException-转-fail 是重复实现处理器。
- **不裸抛 `RuntimeException`/`IllegalArgumentException` 表达业务失败**——落 500 兜底，前端无法按业务分支；一律抛项目业务异常体系。
- 调用方**不需要**的失败（调用方无从恢复）直接抛；调用方**要分支处理**的失败也抛（靠 code 区分），不用返回值魔法值（`null`/`-1`/Boolean）表达失败。

## 四、错误码分段：码表怎么长

- **`ResultCode` 接口 + 锚点枚举**：`getCode()`/`getMessage()` 把「数字 code」与「中文文案」绑定在同一枚举项——业务层抛异常只传枚举，禁在多处散落硬编码数字码+文案（新增码漏改文案的根源）。
- **分段规则**（每段预留容量，扩展不撞码）：

| 段 | 语义 | 例子 |
| --- | --- | --- |
| 0 | 成功 | `SUCCESS(0)` |
| 10000–10999 | 参数错误 | `BAD_REQUEST(10000)`、`INVALID_PARAM_VALUE(10001)` |
| 11000–11999 | 认证与权限 | `EXPIRED_TOKEN(11002)`、`ACCESS_DENIED(11005)` |
| 20000–29999 | 业务规则 | `GENERIC_BUSINESS_REJECTED(20002)`、领域子段见下 |
| 30000–39999 | 系统基础设施 | `DB_OPERATION_FAILURE(30002)` |
| 90000–99999 | 未知兜底 | `UNKNOWN_ERROR(90000)`、`SERVICE_UNAVAILABLE(90001)` |

- **领域子段**：一个领域一个百位段（如 20010–20019 工作空间、20040–20049 文件），同域错误聚在一起，跨领域不撞码。
- **码表组织按限界上下文拆枚举**（多域应用，硬规则）：一个业务域一个枚举（`UserResultCode` / `OrderResultCode`…，均 `implements ResultCode`），放公共基础模块的按域子包（或该域模块，确保所有层可见）；**禁**全应用一个枚举收编所有域——单文件会成为各域迭代的合并热点，域间码值也没有编译边界，越界引用无人拦。**单域小应用**才允许只用一个锚点枚举（`CommonResultCode`）。拆多枚举时**必须配一个全量唯一性测试**（扫描全部 `ResultCode` 实现，断言码值不重复、格式合法）——分散的代价靠测试兜底。
- **共享码表只放契约信息**：枚举项注释只写「码值语义 + 默认用户文案 + 归属段 / 前端动作」，**禁**写 story / ADR / 内部不变量 / 领域决策——那些留在 spec 与领域代码。共享契约模块是前端契约目录，不是各域知识记录处。
- **内部技术分诊码不进 API 码表**：不对前端返回的技术失败（第三方投递失败、SMTP / 存储异常分诊、重试分类）用内部异常类型 / 日志事件 / 常量表达，**禁**塞进业务错误码枚举——码表是前端契约，不是日志分类表。
- **禁预占未落地功能的码值**：编址靠分段容量，不靠占位项固化；域落地时才加码（占位项会让前端误以为该码已生效）。
- **专用码优先，兜底码不滥用**：有明确语义就定义专用码（前端才能精确分支）；`GENERIC_BUSINESS_REJECTED` 只给「无专用码的临时场景」，拿它长期兜底会掩盖具体原因。
- **业务唯一性冲突走业务码 + 200**（「编码已存在」用户可改），别落 SQL 约束违反的 500——那是系统兜底不是业务语义。

## 五、全局异常处理器：@RestControllerAdvice

一个 `@RestControllerAdvice` 类收口全部异常→响应转换，映射总表：

| 异常 | HTTP | body code | 备注 |
| --- | --- | --- | --- |
| 认证异常族 | 401 | 各自认证码 | 过滤器路径见六-1，处理器只兜控制器内 |
| `AccessDeniedException` | 403 | `ACCESS_DENIED` | 过滤器链 403 由 AccessDeniedHandler 直返 |
| `BizException` | **200** | 异常自带业务码 | 预期内失败 |
| `ParameterException` | 400 | 异常自带参数码 | |
| `MethodArgumentNotValidException` / `BindException` | 400 | `INVALID_PARAM_VALUE` + 字段错误 map | **两路都要**：POST body 与 GET 对象绑定 |
| `HttpMessageNotReadable` / `MissingServletRequestParameter` / `MethodArgumentTypeMismatch` / `ConstraintViolation` | 400 | `BAD_REQUEST` | 请求格式类聚合成一个 handler |
| `MaxUploadSizeExceededException` | 400 | `BAD_REQUEST` + 友好文案 | multipart 解析器抛出，早于 Controller，不拦默认兜 500 |
| `NoResourceFoundException` | 404 | `RESOURCE_NOT_FOUND` | 日志 DEBUG——正常 404 不是错误 |
| `SQLIntegrityConstraintViolationException` | 500 | `DB_OPERATION_FAILURE` | 通用文案不泄 SQL |
| `SystemException` | 500 | 异常自带系统码 | ERROR + 异常对象 |
| `RuntimeException` → `Exception` | 500 | `UNKNOWN_ERROR` | **兜底两级**；通用文案，原始堆栈只写日志 |

- **500 类响应绝不向客户端泄露堆栈/SQL/类名**——统一通用文案，详情进日志（带 traceId，见 java:java-logging）。
- 日志级别对齐 java-logging：业务/参数/认证 WARN、系统与兜底 ERROR、404 DEBUG。
- 完整可抄模板（含可选指标挂钩、扩展点）见 [`references/global-exception-handler.md`](references/global-exception-handler.md)。

## 六、高频坑（异常部署错一层就没人接）

### 1. 过滤器抛的异常到不了 @ControllerAdvice

`OncePerRequestFilter`（如 JWT 校验过滤器）里抛出的异常**不经过 DispatcherServlet**，`@RestControllerAdvice` 接不到——冒泡成 Spring Boot 默认 500。**过滤器内必须自行 try-catch，委托 AuthenticationEntryPoint / 手写响应**：

```java
// JwtTokenFilter.doFilterInternal —— 认证失败在这里就写掉，不能往外抛
try {
    tokenVerifier.verify(token);
} catch (TokenExpiredException e) {
    authenticationEntryPoint.commenceWithCode(req, res, e);  // 直接写 401 + code
    return;
}
```

**判定**：写任何 Filter/Interceptor 里的可失败逻辑时问一句「这里抛了谁接」——接不到就地处理。

### 2. 认证三码辨析 + 先子类后父类

`过期(11002)/无效(11003)/吊销(11004)` 语义不同，前端动作不同（过期可刷新重试、无效清凭证直接跳登录、吊销提示「已在别处登录」）。JWT 库（如 auth0）的 `TokenExpiredException` 是 `JWTVerificationException` 的**子类**——catch 时**必须先子类后父类**，否则过期被误判成无效，前端错误地放弃刷新。

### 3. 沿异常链 cause 查找，别只看最内层

第三方库异常往往多层包装（项目令牌异常内层还套着 auth0 异常）。识别「响应里到底是哪个项目异常」要**沿 cause 链向上找第一个项目内异常类型**，只看最内层或最外层都会误判：

```java
Throwable t = exception;
while (t != null) {
    if (t instanceof AbstractBaseException base) { return base; }
    t = t.getCause();
}
```

### 4. 异步/线程池任务内的异常不传播

`@Async`、`CompletableFuture`、自建线程池里抛的异常**不会传播到提交方**，也不会进全局处理器——静默吞掉。任务体内必须自行 try-catch 记日志（ERROR + traceId，上下文透传见 java:java-logging 的 MdcTaskDecorator）；要回传结果语义的用返回值/Future 的异常通道，不靠抛。

### 5. 兜底 handler 的存在不是免死金牌

新异常类型如果语义该是 400/401 却没加专属 handler，会落 `RuntimeException` 兜底变 500。新增通信/系统级异常时**同步加 `@ExceptionHandler`**（见七）。

## 七、新增错误类型的改动路径（三条路只走一条）

1. **新业务错误码**（最常见）：该域的 `XxxResultCode` 枚举加项（落本域子段；单域小应用才用锚点枚举）→ 业务代码抛 `BizException(新码)` → 自动 200+code。**不动处理器**。
2. **新通信/系统级异常**：`GlobalExceptionHandler` 加 `@ExceptionHandler` 按语义返 400/401/403/404/500，body 用 `ApiResult.fail(...)`。
3. **前端有文案映射的码**（认证码段）：同步前端请求层的码→文案/动作映射，否则前端只能直显 message。

- 同一错误只走一条路径：加了业务码就别再加 handler；反之亦然。
- 改动后跑一遍六-1 的判定：新错误从哪里抛出、谁接、落到哪个 HTTP 码——说得出链路才算改完。

## 验证清单

抛异常/加错误码/改处理器前逐条勾：

- [ ] 该失败是业务级（200+code）还是通信/系统级（4xx/5xx）已判定，不混用
- [ ] 错误码落在对应域的枚举与分段/子段，文案与码绑定在枚举里定义一次；多域应用按域拆枚举，未用单枚举收编全应用（拆多枚举时全量唯一性测试在）
- [ ] 共享码表注释只有契约信息（无 story/ADR/领域内部决策）；内部技术分诊码未混入 API 码表；未预占未落地功能码值
- [ ] 业务代码抛项目异常体系，不裸抛 RuntimeException、不手写 return fail、不 catch 转 fail
- [ ] 需要前端分支的错误有专用码，没拿兜底码长期糊弄
- [ ] 新通信/系统级异常已加 @ExceptionHandler，落点 HTTP 码语义对
- [ ] 过滤器/异步任务里的可失败逻辑已就地处理（抛了没人接的都处理了）
- [ ] catch 顺序先子类后父类；识别异常沿 cause 链找项目异常
- [ ] 500 类响应通用文案不泄堆栈/SQL/类名，详情带 traceId 进日志
- [ ] 前端有映射的码段已同步前端文案/动作表
