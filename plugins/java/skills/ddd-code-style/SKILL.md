---
name: ddd-code-style
description: "Java 后端 DDD 四层分层落地与归层决策：四层职责边界、包结构白名单、biz 签名收实体还是散参、多模块 pom 依赖方向。当用户要「这段代码放哪层、Controller/Service/Repository 怎么分、包结构怎么搭、Request/Vo/DTO/Client 放哪层、biz 能不能建 model 包、对象映射要不要走 converter、domain 依赖 infra 编译不过、domain 能不能写多表 join」，或提到 DDD 分层、四层架构、web/biz/domain/infra、归层、包结构、模块依赖成环、Entity 后缀 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# DDD 四层分层落地（web / biz / domain / infra）

> 项目不用战术 DDD：禁引入聚合根、值对象、领域事件结构。

> 两个方向别混：
>
> - 调用方向：web → biz → domain ⇢ infra。⇢ 表示 domain 经 Repository 接口调到 infra 实现（依赖倒置）。
> - 编译依赖方向（import / Maven 模块）：web → biz → domain，另有 infra → domain。
>   - infra 实现 domain 接口，必须依赖 domain，这是合法且必须的。

> 禁跨层反向依赖。最典型的是 domain 依赖 infra：多模块下与「RepositoryImpl implements domain 接口」成环，编译不过。
> 多模块 pom 正误对照见 [`references/module-dependency.md`](references/module-dependency.md)。

> 关联：
>
> - 编码方法论（分批编码 / Gate / base）见 java:java-coding-style
> - 命名 / 注释见同 skill 的 references/java-code-style
> - 枚举见同 skill 的 references/enum-convention
> - 工具类见同 skill 的 references/util-selection
> - 对象映射见 java:mapstruct
> - 错误怎么抛见 java:java-error-handling
> - 通用踩坑见 java:java-coding-style 的 references/java-pitfalls

> 本插件 references：
>
> - MyBatis-Plus 在 DDD infra 层落地：[`references/mybatis-plus.md`](references/mybatis-plus.md)
> - 完整目录树 + 最小代码示例：[`references/minimal-example.md`](references/minimal-example.md)

## 一、四层职责

| 层 | 职责 | 典型类 | 禁止 |
| --- | --- | --- | --- |
| web | 协议适配：收请求、校验、组装响应 | Controller、Request、Vo、Converter | 写业务逻辑；直碰 DB |
| biz | 业务编排：调 domain 服务、跨域协调、事务边界 | `XxxBizService` | 直碰 infra；写领域规则 |
| domain | 领域服务 + 业务规则 + Repository 接口 | DomainService、Repository、Entity | 依赖 web；依赖 infra；依赖 MyBatis |
| infra | 技术实现：Repository 实现、外部调用、DB | RepositoryImpl、Po、Mapper、Client | 写业务规则；依赖 biz |

- 编译依赖只有三条：web → biz → domain，infra → domain。
- infra 依赖 domain 是实现接口的必然，不是违规。
- domain 只依赖 common 与 spring-context，不依赖兄弟业务模块。

类名后缀基准（家族约定，团队 base 库存量项目全部用 `XxxEntity`）：

- 上表「典型类」的 `Xxx` 前缀即命名。
- 领域实体必带 `Entity` 后缀：`User` → `UserEntity`、`Task` → `TaskEntity`，禁裸实体名。
- 业务侧类名：`XxxController`、`XxxRequest`、`XxxVo`、`XxxBizService(Impl)`。
- 领域侧类名：`XxxDomainService(Impl)`、`XxxRepository(Impl)`。
- 技术侧类名：`XxxPo`、`XxxMapper`、`XxxService(Impl)`、`XxxClient`。
- 转换器三类，命名双端点名：
  - `XxxPoEntityConverter`，infra 层，做 Po ↔ Entity。
  - `XxxRequestConverter`、`XxxVoConverter`，web 层。
  - Entity 端禁省：禁 `XxxPoConverter`、禁裸 `XxxConverter`。
  - 实体统一叫 `XxxEntity`，Po↔Entity 就是 Po↔XxxEntity。
- domain 内辅助类按语义命名，不受此限：`XxxResolver`、`XxxAdapter`、`XxxContext`。

## 二、归层决策树

先问：这段逻辑换掉 HTTP 协议还在不在？

- 不在（绑定 HTTP、请求响应）→ web。
- 在 → 再问：是业务规则，还是「先做 A 再做 B」的协调？
  - 业务规则（状态等于 X 则拒绝、计算某业务值）→ domain。
  - 协调（调 A 服务加调 B 服务加事务）→ biz。
- 都不是，是读 DB、调外部的技术实现 → infra。

反例自检：

- Controller 里有 `if (status == ACTIVE)` 业务判断 → 下沉 domain 或 biz。
- BizService 里直接 `xxxMapper.selectList()` → 改经 domain Repository 接口。
- DomainService 里注入 HTTP 客户端 → 违规，外部调用归 infra。

## 三、包结构：按聚合分包

包组织第一维按聚合，第二维按层内子包。

子包是固定白名单，禁自造。`model`、`query`、`file` 这类自由命名的包是结构漂移信号，LLM 生成代码高发。

| 模块 | 包组织 | 子包白名单 |
| --- | --- | --- |
| `<app>-web` | `<聚合>.<子包>` | controller / request / vo / converter；模块级 config + 启动类 |
| `<app>-biz` | `<聚合>` 根 + 子包 | BizService 接口平铺聚合根；impl；按需 listener、handler |
| `<app>-domain` | `<聚合>.<子包>` | entity、repository（接口）、service + impl、enums、dto、event、strategy |
| `<app>-infrastructure` | `<聚合>.<子包>` | repo（内含 po、mapper、service、repository）+ converter；按需 client、parser、writer |

### 接口签名

- biz、domain 签名收 domain 类型（Entity、dto）或 biz 自己的读模型。
- 不收 `XxxRequest`、`XxxVo`，它们止步 web 层。
- domain 读写模型（Command、QueryDto、Result、ResponseDto）放 domain 的 `dto/`。
- biz 不建 `model/` 包。
- domain 的 `service/` 包不放 Command、Result。

### 技术实现归 infra

- 外部调用 `XxxClient` 归 infra。
- domain 需要外部数据时走同样的 Repository 模式：domain 定义接口，infra 实现。
- 文件解析、导出等技术实现归 infra，聚合下按技术域建包。

### 模块级横切

- 纯 web 消费的（ApiResult、全局异常处理器、TraceId 过滤器）→ web 模块级包。
- 多层消费的（BizException、ErrorCode、PageResult）→ 公共基础模块。
- 公共基础模块：公司既有 common、core jar 优先，没有就自建 `<app>-common`，业务模块都依赖它。
- 禁放 web：domain 抛 BizException 会反向依赖。
- 禁塞 domain、common：横切不是领域内容。

> 多层消费判据：domain 要抛它，或签名要用它。

### 码表目录

- 多域按限界上下文拆枚举，共享码表注释只写契约，内部技术码不入表，形态按 `java:java-error-handling` 第四节。
- 本 skill 只管「放哪个模块」，码表怎么长归那边管。

### base 包规则

- 应用四层模块共享应用根包 `com.<org>.<app>`，聚合直接挂其下，层名不进包路径。
  - 分层已由 Maven 模块名表达，包路径再插 `domain.` 段是一个意思说两遍。
  - 正例 `com.example.app.task.entity`。
  - 反例 `com.example.app.server.domain.iam.entity.User`。
- 公共基础、技术基建 jar 用平台级根包 `com.<org>.base.*`，与应用根包有意分离。
  - 这些构件跨应用复用，不绑应用名。
  - 包内按技术域分子包（common、security、mybatis），不按聚合。

### DTO 归位总表

后缀定语义，落位是唯一硬约束：禁的是落位错，不是叫法（`XxxDto` 主流，feign 契约见 `XxxDTO`）。

| 后缀 / 形态 | 语义 | 落位 | 边界 |
| --- | --- | --- | --- |
| Request / Vo / QO | web 协议对象 | web 的 request、vo 包 | 止步 web；biz、domain 签名不见 |
| QueryDto | 查询入参模型（特例收编） | domain 的 dto 包 | converter 转入 biz，透传到 RepositoryImpl |
| Command / Result / ResponseDto | 领域写、读模型 | domain 的 dto 包 | 禁放 domain service 包；禁进 biz model 包 |
| ListItem / Detail / ItemDto | biz 编排读模型 | biz 聚合根平铺 | biz 不建 dto、model 子包 |
| ImportRowDto / ImportResultDto | 导入导出模型 | domain 的 dto 包 | 模型归 domain；解析实现归 infra parser |
| Po | 持久化对象 | infra 的 repo/po | 禁外泄；经 converter 转 Entity |
| 跨服务 RPC 契约 | 服务间调用对象 | 独立 feign 模块（多服务架构才有） | 单应用收参放 infra client 侧 |
| 公共库 DTO | 技术域横切对象 | 平台级 common jar 技术域子包 | 随平台根包，不进应用聚合 |

搭骨架、新聚合落包、校验生成结果时，按 [`references/minimal-example.md`](references/minimal-example.md) 的目录树逐包对齐（第六节是生成高发错位对照）。

## 四、每层代码模式

### web 层

- Controller 薄：接请求 → `@Valid` 校验 → 调 biz → 组装响应，一行业务判断都不该有。
- 入参用 `XxxRequest` / `XxxVo` / `XxxQO`，标 `@Valid` 加 `@EnumValue`。
- 校验体系见 java:java-validation。
- 出参是统一响应体加 `XxxVo`，经 Converter 从 domain 转换。
- Converter 放 web 层，用 MapStruct，不污染 domain。
  - `XxxRequestConverter` 做 Request → Entity（入参），`XxxVoConverter` 做 Entity ↔ Vo（出参）。
  - controller 禁手写 builder、setter 组装 Entity，判例见五。

### biz 层

- `XxxBizService` 只做编排：调 domain 服务、跨域协调、事务边界（`@Transactional`）。
- 不碰 infra：拿数据经 domain 的 Repository 接口，不注入 Mapper、不注入 Client。
- 不写领域规则：规则归 domain，biz 只安排「先做什么、再做什么」。

### domain 层

- `XxxDomainService` 封装业务规则与跨实体协调，不碰技术实现。
  - 不注入 Mapper，不发 HTTP。
  - 实现类标 `@Service`，构造器注入用 `@RequiredArgsConstructor`。
  - Spring 组件扫描直接进容器，不需要在 web 写 `@Configuration` 装配类。
  - domain 模块可依赖 spring-context，单测仍可直接 `new`。
- `XxxRepository` 是接口，定义数据访问契约：`findById`、`save`、`queryBy`。实现在 infra。
- 「聚合」两义别混（归层高发混淆）：写侧一致性边界归 domain，读侧多表拼装归 infra。
  - 跨聚合读侧链路：契约在 domain（Repository 接口方法声明领域问题），单条 JOIN 还是内存拼是 infra 的技术取舍。
  - domain 零技术依赖、不写取数编排：没有业务规则含量的 JOIN 搬进 DomainService 是假聚合真查表。
- `XxxEntity` 带业务行为，不是只有 getter、setter 的贫血模型。
  - 项目可偏贫血，但至少把领域不变量校验放实体里。

### infra 层

- `XxxRepositoryImpl` 实现 domain Repository 接口，注入 IService 查库，不直接注入 Mapper。
- `XxxPo` 对应 DB 表，与 domain Entity 分离。
- Po ↔ Entity 经 Converter 转换，Po 不外泄。
- `XxxMapper` 是 MyBatis-Plus BaseMapper，纯数据访问，只被 ServiceImpl 持有。
- `XxxClient` 做外部调用（Feign、第三方），隔离技术细节。

> infra 层 repo 四件套结构、RepositoryImpl 查库范例、LambdaQueryWrapper 要点见 [`references/mybatis-plus.md`](references/mybatis-plus.md)。
> 四件套一次建齐，判据是继承链与注入面，不是四个文件在不在：Mapper extends BaseMapper、Service extends IService、ServiceImpl extends ServiceImpl、RepositoryImpl 注入 IService。文件齐但继承链缺 = 空心四件套，同样返工。

## 五、web→biz 签名口径

biz 接口每个方法先分型，再定签名。实体形态的写操作传 Entity；登录、查询、状态类操作散参直传。

### 实体写操作 → Entity 入参

Controller 收 `XxxCreateRequest`、`XxxUpdateRequest`，web 层 converter 转 Entity，biz 收 Entity 加定位、关联用的标量散参。

> Request 止步 web 层：biz、domain 签名不见 Request。

### 登录、查询、状态类 → 默认散参直传

web `XxxPageRequest` 只做收参与校验，controller 拆散参传 biz。大多数查询到这就完了，不造查询对象。

特例才收 `XxxQueryDto`，满足其一即可：

- 同一组条件散参超过 4 个，且 biz、domain 多处复用（至少 3 处）。
- 复杂动态条件查询：Repository 接口收查询模型，比收一串标量可读。

> 判例：`LoginLogQueryDto` 被 page、platformPage、listForExport 与 Repository 共用。
>
> 收编形态：web 层 converter 把 Request 转 QueryDto，放 domain 的 `dto/`。biz、domain 签名收 QueryDto，透传到 RepositoryImpl，Request 仍止步 web。

禁为登录、状态迁移造 `LoginCommand` 型参数对象。

### 返回侧 → biz、domain 侧类型

读模型配 `PageResult<T>`：biz 平铺读模型（`XxxListItem`、`XxxDetail`、`XxxItemDto`），或 domain `dto/` 的 `XxxResponseDto`。

> web 层经 converter 转 Vo，禁返回 web Vo。

```java
// 正例（签名形态基准）
TestPlanCreatedResult createPlan(Long projectId, TestPlanEntity plan, List<Long> caseIds);   // 实体写：Entity 负载 + 标量定位/关联
void updatePlan(Long projectId, Long planId, TestPlanEntity updates);                        // 实体改：id 散参定位 + Entity 负载
PageResult<TestPlanListItem> pagePlans(Long projectId, String status, String keyword, long page, long pageSize);  // 查询散参
void completePlan(Long projectId, Long planId);                                              // 状态迁移散参
```

反例：`login(LoginCommand)`、`pagePlans(UserPageRequest)`，Request 进了 biz。`create(String title, String desc, Integer priority, ...)`，实体写拆散参，字段一多签名失控，应收 Entity。controller 里手撸 builder 组装 Entity。

### converter 第一选择（硬规则）

所有跨层映射一律走 MapStruct converter（见 java:mapstruct）：web 层 Request ↔ Entity、Entity ↔ Vo，infra 层 Po ↔ Entity。

- controller 手写 `XxxEntity.builder()` 或 setter 组装是反例，存量项目改到即迁。
- 映射含加工逻辑写 converter 的 default 方法，不加在 controller。

## 六、反模式（禁）

- 禁 pom 照抄调用链写 domain→infra：成环编译不过。
- 机理见 [`module-dependency`](references/module-dependency.md) 三。
- 禁自造白名单外子包：生成高发错位对照见 [`minimal-example`](references/minimal-example.md) 第六节。
- 禁 RepositoryImpl 写业务规则：规则归 domain，infra 纯技术。
- 禁贫血 Entity 加厚 Service：领域不变量放 Entity、DomainService。
- 禁 repo 四件套建一半：po、mapper、service+impl、repository 一次建齐。
- 禁 Po↔Entity 手写 setter converter：MapStruct 表达不了才手写并 Javadoc 写明原因。

## 七、与编码方法论的关系

本 skill 讲怎么分层。

分批编码、Gate、base 依赖、踩坑返工见 java:java-coding-style；命名、注释、枚举、校验、日志见各自 skill。分层是骨架，其他 skill 是骨架上的肌肉。

## Checklist（新增/改动后端代码时）

- [ ] biz、domain 不 import infra 实现类、Po、Mapper。
- [ ] 多模块 pom 依赖 infra→domain，无 domain→infra（成环编译不过），无 infra→biz。
- [ ] repo 四件套继承链完整，非空心。
- [ ] 包结构对齐白名单，无自造子包。
- [ ] 包路径无层名段。
- [ ] 签名分型：实体写传 Entity（Request 止步 web），查询、状态散参直传。
