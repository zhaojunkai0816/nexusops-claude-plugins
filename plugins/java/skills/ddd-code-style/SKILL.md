---
name: ddd-code-style
description: Java 后端 DDD 四层分层落地与归层决策。当用户要「按 DDD 分层写后端、这段代码放哪层、Controller/Service/Repository 怎么分、四层依赖方向、领域服务 vs 业务编排、infra 能不能调 biz、web 能不能写业务逻辑、多模块 pom 依赖怎么接、domain 依赖 infra 循环依赖编译不过、DDD 目录结构怎么搭、每层包/子包怎么组织、Request/Vo/DTO/Client 放哪层、biz 能不能建 model 包、biz 方法收实体还是散参、Request 能不能传进 biz/domain、对象映射要不要走 converter、包路径要不要带层名段、实体要不要带 Entity 后缀、domain 能不能写多表 join、跨聚合查询放哪层、聚合放 domain 还是 infra、domain 服务要不要标 @Service、领域服务怎么装配进容器」，或提到 DDD 分层、四层架构、web/biz/domain/infra、职责边界、归层、分层架构、包结构、模块依赖成环、签名口径、DDD 聚合边界、读侧拼装 时使用。 不要用于：分层内的具体编码规范与命名（查 java:java-coding-style）、非 DDD 项目强行套四层、前端分层。
user-invocable: false
paths:
  - "**/*.java"
---

# DDD 四层分层落地（web / biz / domain / infra）

> 本 skill 讲项目实际用的**四层分层落地**（职责边界 + 包结构 + 每层代码模式 + 归层决策树 + 反模式），不塞聚合根 / 值对象 / 领域事件等战术 DDD 理论——那些 Claude 已知、项目未用，不在此重复。

> **两个方向别混**：**调用方向** web → biz → domain ⇢ infra（⇢ = domain 经 Repository 接口多态调到 infra 实现，依赖倒置）；**编译依赖方向**（import / Maven 模块依赖）web → biz → domain，**infra → domain**（infra 实现 domain 接口，必须依赖 domain）。

> **禁**：domain 依赖 infra（多模块下与「RepositoryImpl implements domain 接口」成环，编译不过）、infra 依赖 biz、任何跨层反向。多模块 pom 正误对照见 [`references/module-dependency.md`](references/module-dependency.md)。

> 关联：
> - 编码方法论（分批编码/Gate/base）见 java:java-coding-style
> - 命名/注释见同 skill 的 references/java-code-style
> - 枚举见同 skill 的 references/enum-convention
> - 工具类见同 skill 的 references/util-selection
> - 对象映射见 java:mapstruct
> - 错误怎么抛见 java:java-error-handling
> - 通用踩坑见 java:java-coding-style 的 references/java-pitfalls

> infra 层 MyBatis-Plus 落地见 [`references/mybatis-plus.md`](references/mybatis-plus.md)；**目录树 + 一个聚合走通四层的最小代码示例见 [`references/minimal-example.md`](references/minimal-example.md)**。

## 一、四层职责

| 层 | 职责 | 典型类 | 禁止 |
| --- | --- | --- | --- |
| **web** | 协议适配：Controller、入参校验（`@Valid`）、响应组装 | `XxxController`、`XxxRequest`、`XxxVo`、`XxxConverter`（Request↔Entity / Entity↔Vo） | 业务逻辑、直碰 DB |
| **biz** | 业务编排：调用 domain 服务、跨域协调、事务边界 | `XxxBizService` | 直接碰 infra（经 domain Repository 接口）、领域规则 |
| **domain** | 领域服务 + 业务规则 + Repository 接口（实现类标 `@Service` + 构造器注入） | `XxxDomainService`、`XxxRepository`（接口）、`XxxEntity`（领域实体） | 依赖 web、依赖 infra 实现、依赖 MyBatis |
| **infra** | 技术实现：Repository 实现、外部调用、DB | `XxxRepositoryImpl`、`XxxPo`（持久化对象）、`XxxMapper`、`XxxClient` | 业务规则、依赖 biz |

记忆口诀：**web 协议、biz 编排、domain 规则、infra 实现。**
依赖口诀：**调用向下走接口，实现向上做依赖**——编译依赖 web→biz→domain、infra→domain（infra 是 domain 接口的实现方，依赖 domain 合法且必须；domain 只依赖 common / spring-context，不依赖兄弟业务模块）。

类名后缀基准（家族约定，团队 base 库存量项目全部 `XxxEntity`）：

- 上表「典型类」的 `Xxx` 前缀即命名——**领域实体必带 `Entity` 后缀**（`User`→`UserEntity`、`Task`→`TaskEntity`），禁裸实体名（丢层信息，且易与 dto/读模型/Po 撞名）。
- 其余对齐表列 `XxxController`/`XxxRequest`/`XxxVo`/`XxxBizService(Impl)`/`XxxDomainService(Impl)`/`XxxRepository(Impl)`/`XxxPo`/`XxxMapper`/`XxxService(Impl)`/`XxxClient`。
- **转换器三类，命名双端点名**：`XxxPoEntityConverter`（infra，Po↔Entity——**Entity 端禁省**，禁 `XxxPoConverter`/裸 `XxxConverter`，实体统一 `XxxEntity` 后 Po↔Entity 就是 Po↔XxxEntity）、`XxxRequestConverter`/`XxxVoConverter`（web）。
- domain 内辅助类按语义命名不受此限（`XxxResolver`/`XxxAdapter`/`XxxContext`）。

## 二、包结构：按聚合分包（目录怎么长）

包组织**第一维按聚合、第二维按层内子包**，子包是固定白名单，**禁自造**（`model`/`query`/`file` 这类自由命名的包是结构漂移信号，生成代码高发）：

| 模块 | 包组织 | 子包白名单 |
| --- | --- | --- |
| `<app>-web` | `<聚合>.<子包>` | `controller/`、`request/`、`vo/`、`converter/`；模块级 `config/`（全局配置）+ 启动类 |
| `<app>-biz` | `<聚合>` 根 + 子包 | `XxxBizService` 接口平铺聚合根（读模型 `XxxListItem`/`XxxDetail`/`XxxItemDto` 同平铺）；`impl/`；按需 `listener/`（事件）、`handler/`（调度） |
| `<app>-domain` | `<聚合>.<子包>` | `entity/`、`repository/`（接口）、`service/` + `service/impl/`、`enums/`、`dto/`、`event/`、`strategy/` |
| `<app>-infrastructure` | `<聚合>.<子包>` | `repo/`（内含 `po/`、`mapper/`、`service/`+`service/impl/`、`repository/`）+ `converter/`；按需 `client/`（外部调用）、`parser/` `writer/`（文件解析/导出）等技术子包 |

落位要则（生成高发错位，完整对照见 [`references/minimal-example.md`](references/minimal-example.md) 第六节）：

- **接口签名禁 web 协议对象**：biz/domain 签名收 domain 类型（Entity / dto）或 biz 自己的读模型（平铺聚合根），不收 `XxxRequest`/`XxxVo`（web 的 `request/`/`vo/`）；domain 读写模型（`XxxCommand`/`XxxQueryDto`/`XxxResult`/`XxxResponseDto` 等）放 domain 的 `dto/`——**biz 不建 `model/` 包**，domain 的 `service/` 包不放 Command/Result。
- 外部调用 `XxxClient` 归 **infra**；domain 需要外部数据时同 Repository 模式：domain 定义接口、infra 实现。
- 文件解析/导出等技术实现归 **infra**（聚合下按技术域建包）。
- 模块级横切分两类：
  - **纯 web 消费**（统一响应体 ApiResult/全局异常处理器/TraceId 过滤器）→ web 模块级包。
  - **多层消费**（BizException/ErrorCode/PageResult——domain 要抛/签名要用）→ 公共基础模块（公司既有 common/core jar；**没有就自建 `<app>-common`**，业务模块都依赖它）。
  - **禁放 web**（domain 抛 BizException 会反向依赖）、**禁塞 domain/common**（横切不是领域内容）。
- 码表**目录形态**（多域按限界上下文拆枚举、共享码表注释只写契约、内部技术码不入表）按 `java:java-error-handling` §四——本 skill 只管「放哪个模块」，不管「码表怎么长」。
- **base 包规则（两条）**：
  - ① 应用四层模块共享**应用根包**（`com.<org>.<app>`），聚合直接挂其下、**层名不进包路径**——分层已由 Maven 模块名表达（`<app>-domain`），包路径禁再插 `web./biz./domain./infrastructure.` 段（`com.x.app.domain.iam.entity.User` 一个意思说两遍）。正例 `com.example.app.task.entity`；反例 `com.example.app.server.domain.iam.entity.User`。
  - ② 公共基础 / 技术基建 jar（BizException/PageResult/security/mybatis/redis 等）另用**平台级根包**（`com.<org>.base.*`），与应用根包**有意分离**——基础构件跨应用复用、不绑应用名，包内按技术域分子包（`common/`、`security/`、`mybatis/`），不按聚合。
- **split package 取舍（共享根包的已知结果）**：共享根包 + web/infra 各带 `converter/`，使 `<应用根包>.<聚合>.converter` 同时出现在 `<app>-web.jar` 与 `<app>-infrastructure.jar`——这是**全仓唯一**跨 jar 同名的层内子包（其余子包白名单无交集：domain/infra 的 `service/`、`repository/` 被 infra 收进 `repo/` 后不同名）。
- classpath 运行、Spring / MapStruct / MyBatis 扫描均无影响，类名不同不冲突；仅引入 JPMS 或 ArchUnit split-package 规则时才构成违规。要归零就把 infra 的 Po↔Entity converter 收进 `repo/converter/`（与四件套收拢一致），属约定变更，存量项目按改到即迁处理。
- **DTO 归位总表**（后缀定语义、**落位是唯一硬约束**——「用不用 DTO」不是问题，「落在哪」才是；后缀大小写跟仓内现状走：`XxxDto` 主流、feign 契约见 `XxxDTO`，禁的是落位错不是叫法）：

| 后缀 / 形态 | 语义 | 落位 | 边界 |
| --- | --- | --- | --- |
| `XxxRequest` / `XxxVo` / `XxxQO` | web 协议对象 | web `<聚合>/request/`、`vo/` | 止步 web，biz/domain 签名不见 |
| `XxxQueryDto` | 查询入参模型——**特例收编**（默认散参直传；条件 >4 且多处复用 / Repository 需查询模型才造） | domain `<聚合>/dto/` | web converter 转 QueryDto 入 biz，随链路透传到 RepositoryImpl；Request 仍止步 web |
| `XxxCommand` / `XxxResult` / `XxxResponseDto` | 领域写模型 / 读出模型（`LoginResponseDto`、`ProfileDto`、`CurrentUserResponse`） | domain `<聚合>/dto/` | 禁放 domain `service/` 包、禁进 biz `model/` |
| `XxxListItem` / `XxxDetail` / `XxxItemDto` | biz 编排读模型 | biz `<聚合>/` 根平铺（`TestPlanListItem`、`JobLogItemDto`） | biz 不建 `dto/`/`model/` 子包，只平铺 |
| `XxxImportRowDto` / `XxxImportResultDto` | 导入导出行/结果模型 | domain `<聚合>/dto/` | 模型归 domain，解析实现归 infra `parser/` |
| `XxxPo` | 持久化对象 | infra `<聚合>/repo/po/` | 禁外泄，经 converter 转 Entity |
| 跨服务 RPC 契约（`UserBriefDTO`） | 服务间调用对象 | 独立 feign 模块 `feign/dto/`（多服务架构才有；单应用内外部调用收参放 infra `client/` 侧） | 不进业务四层 |
| 公共库 DTO（`PermissionRouteDto`） | 技术域横切对象 | 平台级 common jar 技术域子包（`security/web/dto/`） | 随平台根包，不进应用聚合 |
- **完整目录树 + 一个聚合走通四层的最小代码**（task 示例）见 [`references/minimal-example.md`](references/minimal-example.md)——搭骨架 / 新聚合落包 / 校验生成结果时**逐包对齐**。

## 三、每层代码模式

### web 层

- **Controller**：薄，只做「接请求 → `@Valid` 校验 → 调 biz → 组装响应」。一行业务判断都不该有。
- **入参**：`XxxRequest` / `XxxVo` / `XxxQO`（Query Object），`@Valid` + `@EnumValue`（见 java:java-validation）。
- **出参**：统一响应体 + `XxxVo`，经 Converter 从 domain 转换（见 java:mapstruct）。
- **Converter**：跨层映射放 web 层（MapStruct `@Mapper`），**不污染 domain**——两类并存：`XxxRequestConverter`（Request → Entity，入参）、`XxxVoConverter`（Entity ↔ Vo，出参）。**converter 是对象映射第一选择，controller 禁手写 builder/setter 组装 Entity**（判例见下节签名口径）。

### biz 层

- **XxxBizService**：编排「调 domain 服务 + 跨域协调 + 事务边界（`@Transactional`）」。
- **不碰 infra**：拿数据经 domain 的 Repository 接口，不直接注入 `XxxMapper` / `XxxClient`。
- **不写领域规则**：规则归 domain，biz 只编排「先做什么再做什么」。

### domain 层

- **XxxDomainService**：封装业务规则 / 跨实体协调，**不碰技术实现**（不注入 Mapper、不发 HTTP）。实现类标 `@Service` + 构造器注入（`@RequiredArgsConstructor`），由 Spring 组件扫描进容器——**不需要在 web 写 `@Configuration` 装配类**；domain 模块可依赖 `spring-context`，单测仍可直接 `new`。
- **XxxRepository（接口）**：定义数据访问契约（`findById` / `save` / `queryBy`），实现在 infra。
- **「聚合」两义别混**（归层判断高发混淆）：DDD 聚合（Aggregate）是**写侧一致性边界**（聚合根 + 不变量守护），不是读侧多表数据拼装；跨聚合读侧链路（如用户→角色→权限），**契约在 domain**（Repository 接口方法声明领域问题），**拼装实现归 infra**（单条 JOIN vs 多次单表查询内存拼是技术取舍）——domain 零技术依赖、不写取数编排，没有业务规则含量的 JOIN 不是领域逻辑，搬进 DomainService 是假聚合真查表。
- **XxxEntity（领域实体）**：带业务行为（不只是 getter/setter 的贫血模型）——但项目多偏贫血，至少把领域不变量校验放实体里。

### infra 层

- **XxxRepositoryImpl**：实现 domain Repository 接口，**注入 IService 用高阶方法查库，不直接注入 Mapper**。
- **XxxPo（持久化对象）**：对应 DB 表，与 domain Entity 分离（Po ↔ Entity 经 Converter 转换，Po 不外泄）。
- **XxxMapper**：MyBatis-Plus BaseMapper，纯数据访问（只被 ServiceImpl 持有，对 RepositoryImpl 不可见）。
- **XxxClient**：外部调用（Feign / 第三方），隔离技术细节。

> infra 层 MyBatis-Plus 的 repo 四件套结构（po/mapper/service(IService+Impl)/repository）+ RepositoryImpl 用 IService 查库范例 + LambdaQueryWrapper 要点，详见 [`references/mybatis-plus.md`](references/mybatis-plus.md)。

> **四件套一次建齐**（po / mapper / service+impl / repository）——**判据是继承链与注入面**（`Mapper extends BaseMapper`、`Service extends IService`、`ServiceImpl extends ServiceImpl<Mapper, Po>`、RepositoryImpl 注入 IService），不是四个文件在不在；文件齐但继承链缺 = 空心四件套，同样返工。

## 四、web→biz 签名口径（先分型，再定签名）

biz 接口每个方法先分型再定签名——**实体形态的写操作传 Entity，登录/查询/状态类操作散参直传**：

- **实体形态的写操作**（创建/更新，负载是聚合的成组字段）→ **Entity 入参**：Controller 收 `XxxCreateRequest`/`XxxUpdateRequest` → **web 层 converter 转 Entity** → biz 收 Entity（+ 定位/关联标量散参）。**Request 止步 web 层**，biz/domain 签名不见 Request。
- **登录/查询/状态类操作**（动作语义 / 读侧 / 状态迁移，负载就是几个标量）→ **默认散参直传**：web `XxxPageRequest` 只做收参与校验，controller 拆散参传 biz（`pagePlans(Long projectId, String status, String keyword, long page, long pageSize)`）——大多数查询到这就完了，**不造查询对象**。
  - **特例才收 `XxxQueryDto`**（满足其一）：①同一组条件散参 >4 且 biz/domain 多处复用（≥3 处，如 `LoginLogQueryDto` 被 page/platformPage/listForExport + Repository 共用）；②复杂动态条件查询，Repository 接口收查询模型比收一串标量可读。
  - 收编形态：**web 层 converter 把 Request 转 QueryDto**（放 domain `dto/`），biz/domain 签名收 QueryDto 透传到 RepositoryImpl——Request 仍止步 web。禁为登录/状态迁移造 `LoginCommand` 型参数对象。
- **返回侧**：读模型用 biz/domain 侧类型——biz 平铺读模型（`XxxListItem` / `XxxDetail` / `XxxItemDto`）或 domain `dto/`（`XxxResponseDto`），配 `PageResult<T>`；web 层经 converter 转 Vo——禁返回 web Vo。

```java
// 正例（签名形态基准）
TestPlanCreatedResult createPlan(Long projectId, TestPlanEntity plan, List<Long> caseIds);   // 实体写：Entity 负载 + 标量定位/关联
void updatePlan(Long projectId, Long planId, TestPlanEntity updates);                        // 实体改：id 散参定位 + Entity 负载
PageResult<TestPlanListItem> pagePlans(Long projectId, String status, String keyword, long page, long pageSize);  // 查询散参
void completePlan(Long projectId, Long planId);                                              // 状态迁移散参
```

**converter 第一选择（硬规则）**：所有跨层对象映射——Request↔Entity（web）、Entity↔Vo（web）、Po↔Entity（infra）——一律走 converter（MapStruct，见 java:mapstruct）。**controller 手写 `XxxEntity.builder()...` / setter 组装是反例**（存量项目有此写法的，改到即迁；映射含加工逻辑写 converter 的 default 方法，不加在 controller）。

**infra 的 Po↔Entity 同样默认 MapStruct `@Mapper`**——不因「字段少 / 有 JSON 解析 / 特殊加工」退回 `@Component` + 手写 setter；手写 Converter 仅在 MapStruct 无法表达时例外，且类 Javadoc 必须写明原因。converter 都放各层 `converter/` 子包，命名对第一节后缀基准（`XxxPoEntityConverter` 双端点名，Entity 端禁省）。

反例：`login(LoginCommand)`、`pagePlans(UserPageRequest)`（Request 进 biz）；`create(String title, String desc, Integer priority, ...)`（实体写拆散参——字段一多签名失控，应收 Entity）；controller 里手撸 builder 组装 Entity。

## 五、归层决策树（这段代码放哪层）

先问：**这段逻辑换掉 HTTP 协议还在不在？**

- 不在（绑定 HTTP / 请求响应）→ **web**
- 在 → 再问：**这段逻辑是「业务规则」还是「先做 A 再做 B 的协调」？**
  - 业务规则（if 状态==X 则拒绝、计算某业务值）→ **domain**
  - 协调（调 A 服务 + 调 B 服务 + 事务）→ **biz**
- 都不是，是「读 DB / 调外部」的技术实现 → **infra**

**反例自检**：
- Controller 里有 `if (status == ACTIVE) ...` 业务判断 → 该下沉 domain 或 biz。
- BizService 里直接 `xxxMapper.selectList()` → 该经 domain Repository 接口。
- DomainService 里注入 HTTP 客户端（`RestClient`）→ 违规，外部调用归 infra。

## 六、反模式（禁）

- ❌ **web 写业务逻辑**：Controller 里堆 if/业务计算 → ✅ 下沉 biz/domain，Controller 薄。
- ❌ **biz 直碰 infra**：BizService 注入 Mapper / Client → ✅ 经 domain Repository 接口（依赖倒置）。
- ❌ **domain 依赖 infra 实现**：DomainService import `XxxRepositoryImpl` / `XxxPo` → ✅ 只依赖 `XxxRepository` 接口。
- ❌ **为纯 domain 服务在 web 写 `@Configuration` 装配类**（`XxxDomainConfig` + `@Bean`）：domain 实现标 `@Service` 即可被扫描，装配类纯样板 → ✅ 删配置类，domain 实现直接 `@Service` + 构造器注入；只有数据源 / 线程池 / Jackson 等技术装配才进 web 模块级 `config/`。
- ❌ **infra 写业务规则**：RepositoryImpl 里堆业务判断 → ✅ 规则归 domain，infra 纯技术。
- ❌ **依赖逆向**：infra 依赖 biz、domain 依赖 web、biz 依赖 web → ✅ 编译依赖单向 web→biz→domain、infra→domain。
- ❌ **pom 照抄调用链把 domain→infra 写进依赖**（P0，多模块必炸）：把「web → biz → domain → infra」当 Maven 模块依赖抄成 pom（domain 模块依赖 infra 模块、infra 零依赖）→ infra 的 RepositoryImpl implements domain 接口时看不见接口，补 infra→domain 又成环，`mvn compile` 失败。
  - ✅ pom 里 **infra 依赖 domain**、domain 零兄弟依赖、web（启动模块）依赖 biz+domain+infra 组装。调用方向 ≠ 编译依赖方向，正误对照见 [`references/module-dependency.md`](references/module-dependency.md)。
- ❌ **贫血 Entity + 厚 Service**：所有逻辑堆 BizService、Entity 只剩 getter/setter → ✅ 领域不变量校验尽量放 Entity / DomainService（项目可偏贫血，但核心不变量别散在 biz）。
- ❌ **自造白名单外子包**（P0 结构级，LLM 生成高发）：`biz/<聚合>/model/`（Request/Vo 混进编排层）、`biz/<聚合>/XxxBizConfig`、`domain/<聚合>/{model,query,file,client}/`、domain `service/` 包混 Command/Result、`web/<聚合>/model/`、infra 四件套平铺不在 `repo/` 下、模块级 `domain/common/`。
  - ✅ 按第二节白名单落位，类型放哪查 [`references/minimal-example.md`](references/minimal-example.md) 第六节错位对照表。
- ❌ **Request 跨层进 biz/domain / 给登录查询造参数对象**（P1 签名口径）：`UserBizService.page(UserPageRequest)`、`login(LoginCommand)` → ✅ 实体写经 web converter 转 Entity 入参，登录/查询/状态散参直传，读模型返回 domain dto（口径见第四节）。
- ❌ **controller 手写 builder/setter 组装 Entity**（P1，converter 第一选择）：`XxxEntity.builder().title(...).build()` 散在 controller → ✅ web 层 `XxxRequestConverter`（MapStruct）转 Entity，加工逻辑写 converter default 方法。
- ❌ **repo 四件套建一半**（P0 漏件，生成高发）：只建 RepositoryImpl+Po+Mapper 不建 IService 壳（"省一层"），或只建 service 接口没建 impl/mapper → ✅ po / mapper / service(IService)+impl / repository 一次建齐（细目见 references/mybatis-plus.md）。
- ❌ **空心四件套**（P0，比漏件更隐蔽）：四个文件都在，但 Mapper 不继承 `BaseMapper`、Service 不继承 `IService`、ServiceImpl 不继承 `ServiceImpl`，Service 退化成 Mapper 的薄转发 → 目录形状骗过 review，MP 高阶能力全无 → ✅ 继承链齐 + RepositoryImpl 注入 IService（判定见 references/mybatis-plus.md 第一节）。
- ❌ **Po↔Entity Converter 手写**（P1）：`@Component` + setter 手工搬字段（以「字段少 / 有 JSON 解析」为由）→ ✅ MapStruct `@Mapper`，加工写 default 方法；无法表达才手写并在 Javadoc 写明原因。
- ❌ **层名段编码进包路径**（P1，新项目生成高发）：模块已叫 `<app>-domain`，包再插 `com.x.app.server.domain.iam.entity.User` → ✅ 聚合直接挂应用根包 `com.x.app.iam.entity.User`（base 包规则见第二节）。
- ❌ **裸实体名**（P1，生成高发）：`domain/<聚合>/entity/User`、`entity/Role`——丢层信息，且易与读模型/Po 撞名 → ✅ `UserEntity`/`RoleEntity`（后缀基准见第一节；存量裸名改到即迁）。

**为什么**：分层是为了**替换与测试**——web 可换协议、infra 可换实现、domain 可独立测。跨层依赖（biz 直碰 infra、domain 依赖 infra 实现）会让替换 / 测试时牵一发动全身，分层名存实亡。

## 七、与编码方法论的关系

本 skill 讲**怎么分层**。分批编码 / Gate / base 依赖 / 踩坑返工见 java:java-coding-style；分层后的命名 / 注释 / 枚举 / 校验 / 日志见各自 skill。分层是骨架，其他 skill 是骨架上的肌肉。

## Checklist（新增/改动后端代码时）

- [ ] Controller 薄，无业务判断，只 `@Valid` + 调 biz + 组装响应。
- [ ] BizService 经 domain Repository 接口拿数据，未直接注入 Mapper / Client。
- [ ] DomainService 标 `@Service` + 构造器注入（可标注解、可 `new` 测），不碰技术实现（无 Mapper / HTTP 注入），只依赖 Repository 接口；无 web 装配 Config。
- [ ] Repository 接口在 domain，实现在 infra，未在 domain import 实现类 / Po。
- [ ] RepositoryImpl 注入 IService 查库，未直接注入 Mapper（详见 references/mybatis-plus）。
- [ ] 调用单向 web→biz→domain（domain 经 Repository 接口调 infra 实现），biz/domain 未 import infra 实现类 / Po / Mapper。
- [ ] Maven 多模块：pom 依赖 web→biz→domain、infra→domain（infra 依赖 domain 实现接口），无 domain→infra（成环编译不过）、无 infra→biz 等反向。
- [ ] 归层用决策树过一遍（换协议还在不在 → 规则还是协调 → 技术实现）。
- [ ] 包结构按聚合分包对齐第二节白名单，无自造子包（biz 无 `model/`/`XxxBizConfig`、domain `service/` 无 Command/Result、web 聚合无 `model/`、infra 四件套收拢在 `repo/`）；搭骨架/新聚合落包按 minimal-example 逐包对齐。
- [ ] biz 签名分型对口径：实体写传 Entity（Request 在 web 层经 converter 转换，不跨层），登录/查询/状态散参直传，读模型返回 domain dto。
- [ ] 跨层映射全走 converter（Request↔Entity / Entity↔Vo / Po↔Entity），controller 无手写 builder/setter 组装 Entity；Po↔Entity 转换器双端点名 `XxxPoEntityConverter`（禁 `XxxPoConverter`/裸 `XxxConverter`）。
- [ ] infra repo 四件套一次建齐（po / mapper / service+impl / repository），无半套；**继承链完整**（Mapper extends BaseMapper / Service extends IService / Impl extends ServiceImpl<Mapper, Po>），非空心四件套。
- [ ] 包路径无层名段（聚合直接挂应用根包）；基础/技术 jar 用平台级根包与应用包分离。
- [ ] 知晓 `<聚合>.converter` 在 web/infra 两 jar 同名（split package，共享根包的已知结果）：classpath 运行与框架扫描无影响，仅引入 JPMS / ArchUnit split-package 规则时才需归零（infra converter 收进 `repo/converter/`）。
- [ ] 实体带 `Entity` 后缀（`XxxEntity`），无裸 `User`/`Role` 类名；其余类名对齐第一节后缀基准。
