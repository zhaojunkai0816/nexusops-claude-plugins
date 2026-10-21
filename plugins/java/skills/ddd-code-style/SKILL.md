---
name: ddd-code-style
description: Java 后端 DDD 四层分层落地与归层决策。当用户要「按 DDD 分层写后端、这段代码放哪层、Controller/Service/Repository 怎么分、四层依赖方向、领域服务 vs 业务编排、infra 能不能调 biz、web 能不能写业务逻辑、多模块 pom 依赖怎么接、domain 依赖 infra 循环依赖编译不过、DDD 目录结构怎么搭、每层包/子包怎么组织、Request/Vo/DTO/Client 放哪层、biz 能不能建 model 包」，或提到 DDD 分层、四层架构、web/biz/domain/infra、职责边界、归层、分层架构、包结构、模块依赖成环 时使用。 不要用于：分层内的具体编码规范与命名（查 java:java-coding-style）、非 DDD 项目强行套四层、前端分层。
user-invocable: false
paths:
  - "**/*.java"
---

# DDD 四层分层落地（web / biz / domain / infra）

> 本 skill 讲项目实际用的**四层分层落地**（职责边界 + 包结构 + 每层代码模式 + 归层决策树 + 反模式），不塞聚合根 / 值对象 / 领域事件等战术 DDD 理论——那些 Claude 已知、项目未用，不在此重复。
> **两个方向别混**：**调用方向** web → biz → domain ⇢ infra（⇢ = domain 经 Repository 接口多态调到 infra 实现，依赖倒置）；**编译依赖方向**（import / Maven 模块依赖）web → biz → domain，**infra → domain**（infra 实现 domain 接口，必须依赖 domain）。**禁**：domain 依赖 infra（多模块下与「RepositoryImpl implements domain 接口」成环，编译不过）、infra 依赖 biz、任何跨层反向。多模块 pom 正误对照见 [`references/module-dependency.md`](references/module-dependency.md)。
> 关联：编码方法论（分批编码/Gate/base）见 java:java-coding-style；命名/注释见同 skill 的 references/java-code-style；枚举见同 skill 的 references/enum-convention；工具类见同 skill 的 references/util-selection；对象映射见 java:mapstruct；错误怎么抛见 java:java-error-handling；通用踩坑见 java:java-coding-style 的 references/java-pitfalls；infra 层 MyBatis-Plus 落地见 [`references/mybatis-plus.md`](references/mybatis-plus.md)；**目录树 + 一个聚合走通四层的最小代码示例见 [`references/minimal-example.md`](references/minimal-example.md)**。

## 一、四层职责

| 层 | 职责 | 典型类 | 禁止 |
| --- | --- | --- | --- |
| **web** | 协议适配：Controller、入参校验（`@Valid`）、响应组装 | `XxxController`、`XxxRequest`、`XxxVo`、`XxxConverter`（domain↔Vo） | 业务逻辑、直碰 DB |
| **biz** | 业务编排：调用 domain 服务、跨域协调、事务边界 | `XxxBizService` | 直接碰 infra（经 domain Repository 接口）、领域规则 |
| **domain** | 领域服务 + 业务规则 + Repository 接口 | `XxxDomainService`、`XxxRepository`（接口）、`XxxEntity`（领域实体） | 依赖 web、依赖 infra 实现 |
| **infra** | 技术实现：Repository 实现、外部调用、DB | `XxxRepositoryImpl`、`XxxPo`（持久化对象）、`XxxMapper`、`XxxClient` | 业务规则、依赖 biz |

记忆口诀：**web 协议、biz 编排、domain 规则、infra 实现。**
依赖口诀：**调用向下走接口，实现向上做依赖**——编译依赖 web→biz→domain、infra→domain（infra 是 domain 接口的实现方，依赖 domain 合法且必须；domain 零依赖）。

## 二、包结构：按聚合分包（目录怎么长）

包组织**第一维按聚合、第二维按层内子包**，子包是固定白名单，**禁自造**（`model`/`query`/`file` 这类自由命名的包是结构漂移信号，生成代码高发）：

| 模块 | 包组织 | 子包白名单 |
| --- | --- | --- |
| `<app>-web` | `<聚合>.<子包>` | `controller/`、`request/`、`vo/`、`converter/`；模块级 `config/`（全局配置）+ 启动类 |
| `<app>-biz` | `<聚合>` 根 + 子包 | `XxxBizService` 接口平铺聚合根；`impl/`；按需 `listener/`（事件）、`handler/`（调度） |
| `<app>-domain` | `<聚合>.<子包>` | `entity/`、`repository/`（接口）、`service/` + `service/impl/`、`enums/`、`dto/`、`event/`、`strategy/` |
| `<app>-infrastructure` | `<聚合>.<子包>` | `repo/`（内含 `po/`、`mapper/`、`service/`+`service/impl/`、`repository/`）+ `converter/`；按需 `client/`（外部调用）、`parser/` `writer/`（文件解析/导出）等技术子包 |

落位要则（生成高发错位，完整对照见 [`references/minimal-example.md`](references/minimal-example.md) 第六节）：

- **接口签名只用 domain 类型**（Entity / dto）：`XxxRequest`/`XxxVo` 是 web 协议对象（web 的 `request/`/`vo/`）；`XxxCommand`/`XxxQueryDto`/`XxxResult` 是 domain 读写模型（domain 的 `dto/`）——**biz 不建 `model/` 包**，domain 的 `service/` 包不放 Command/Result。
- 外部调用 `XxxClient` 归 **infra**；domain 需要外部数据时同 Repository 模式：domain 定义接口、infra 实现。
- 文件解析/导出等技术实现归 **infra**（聚合下按技术域建包）。
- 模块级横切分两类：**纯 web 消费**（统一响应体 ApiResult/全局异常处理器/TraceId 过滤器）→ web 模块级包；**多层消费**（BizException/ErrorCode/PageResult——domain 要抛/签名要用）→ 公共基础模块（公司既有 common/core jar；**没有就自建 `<app>-common`**，业务模块都依赖它）——**禁放 web**（domain 抛 BizException 会反向依赖）、**禁塞 domain/common**（横切不是领域内容）。
- **完整目录树 + 一个聚合走通四层的最小代码**（task 示例）见 [`references/minimal-example.md`](references/minimal-example.md)——搭骨架 / 新聚合落包 / 校验生成结果时**逐包对齐**。

## 三、每层代码模式

### web 层

- **Controller**：薄，只做「接请求 → `@Valid` 校验 → 调 biz → 组装响应」。一行业务判断都不该有。
- **入参**：`XxxRequest` / `XxxVo` / `XxxQO`（Query Object），`@Valid` + `@EnumValue`（见 java:java-validation）。
- **出参**：统一响应体 + `XxxVo`，经 Converter 从 domain 转换（见 java:mapstruct）。
- **Converter**：domain ↔ Vo 跨层映射放 web 层（`@Mapper`），**不污染 domain**。

### biz 层

- **XxxBizService**：编排「调 domain 服务 + 跨域协调 + 事务边界（`@Transactional`）」。
- **不碰 infra**：拿数据经 domain 的 Repository 接口，不直接注入 `XxxMapper` / `XxxClient`。
- **不写领域规则**：规则归 domain，biz 只编排「先做什么再做什么」。

### domain 层

- **XxxDomainService**：封装业务规则 / 跨实体协调，**不碰技术实现**（不注入 Mapper、不发 HTTP）。
- **XxxRepository（接口）**：定义数据访问契约（`findById` / `save` / `queryBy`），实现在 infra。
- **XxxEntity（领域实体）**：带业务行为（不只是 getter/setter 的贫血模型）——但项目多偏贫血，至少把领域不变量校验放实体里。

### infra 层

- **XxxRepositoryImpl**：实现 domain Repository 接口，**注入 IService 用高阶方法查库，不直接注入 Mapper**。
- **XxxPo（持久化对象）**：对应 DB 表，与 domain Entity 分离（Po ↔ Entity 经 Converter 转换，Po 不外泄）。
- **XxxMapper**：MyBatis-Plus BaseMapper，纯数据访问（只被 ServiceImpl 持有，对 RepositoryImpl 不可见）。
- **XxxClient**：外部调用（Feign / 第三方），隔离技术细节。

> infra 层 MyBatis-Plus 的 repo 四件套结构（po/mapper/service(IService+Impl)/repository）+ RepositoryImpl 用 IService 查库范例 + LambdaQueryWrapper 要点，详见 [`references/mybatis-plus.md`](references/mybatis-plus.md)。

## 四、归层决策树（这段代码放哪层）

先问：**这段逻辑换掉 HTTP 协议还在不在？**

- 不在（绑定 HTTP / 请求响应）→ **web**
- 在 → 再问：**这段逻辑是「业务规则」还是「先做 A 再做 B 的协调」？**
  - 业务规则（if 状态==X 则拒绝、计算某业务值）→ **domain**
  - 协调（调 A 服务 + 调 B 服务 + 事务）→ **biz**
- 都不是，是「读 DB / 调外部」的技术实现 → **infra**

**反例自检**：
- Controller 里有 `if (status == ACTIVE) ...` 业务判断 → 该下沉 domain 或 biz。
- BizService 里直接 `xxxMapper.selectList()` → 该经 domain Repository 接口。
- DomainService 里注入 `RestTemplate` → 违规，外部调用归 infra。

## 五、反模式（禁）

- ❌ **web 写业务逻辑**：Controller 里堆 if/业务计算 → ✅ 下沉 biz/domain，Controller 薄。
- ❌ **biz 直碰 infra**：BizService 注入 Mapper / Client → ✅ 经 domain Repository 接口（依赖倒置）。
- ❌ **domain 依赖 infra 实现**：DomainService import `XxxRepositoryImpl` / `XxxPo` → ✅ 只依赖 `XxxRepository` 接口。
- ❌ **infra 写业务规则**：RepositoryImpl 里堆业务判断 → ✅ 规则归 domain，infra 纯技术。
- ❌ **依赖逆向**：infra 依赖 biz、domain 依赖 web、biz 依赖 web → ✅ 编译依赖单向 web→biz→domain、infra→domain。
- ❌ **pom 照抄调用链把 domain→infra 写进依赖**（P0，多模块必炸）：把「web → biz → domain → infra」当 Maven 模块依赖抄成 pom（domain 模块依赖 infra 模块、infra 零依赖）→ infra 的 RepositoryImpl implements domain 接口时看不见接口，补 infra→domain 又成环，`mvn compile` 失败 → ✅ pom 里 **infra 依赖 domain**、domain 零兄弟依赖、web（启动模块）依赖 biz+domain+infra 组装。调用方向 ≠ 编译依赖方向，正误对照见 [`references/module-dependency.md`](references/module-dependency.md)。
- ❌ **贫血 Entity + 厚 Service**：所有逻辑堆 BizService、Entity 只剩 getter/setter → ✅ 领域不变量校验尽量放 Entity / DomainService（项目可偏贫血，但核心不变量别散在 biz）。
- ❌ **自造白名单外子包**（P0 结构级，LLM 生成高发）：`biz/<聚合>/model/`（Request/Vo 混进编排层）、`biz/<聚合>/XxxBizConfig`、`domain/<聚合>/{model,query,file,client}/`、domain `service/` 包混 Command/Result、`web/<聚合>/model/`、infra 四件套平铺不在 `repo/` 下、模块级 `domain/common/` → ✅ 按第二节白名单落位，类型放哪查 [`references/minimal-example.md`](references/minimal-example.md) 第六节错位对照表。

**为什么**：分层是为了**替换与测试**——web 可换协议、infra 可换实现、domain 可独立测。跨层依赖（biz 直碰 infra、domain 依赖 infra 实现）会让替换 / 测试时牵一发动全身，分层名存实亡。

## 六、与编码方法论的关系

本 skill 讲**怎么分层**。分批编码 / Gate / base 依赖 / 踩坑返工见 java:java-coding-style；分层后的命名 / 注释 / 枚举 / 校验 / 日志见各自 skill。分层是骨架，其他 skill 是骨架上的肌肉。

## Checklist（新增/改动后端代码时）

- [ ] Controller 薄，无业务判断，只 `@Valid` + 调 biz + 组装响应。
- [ ] BizService 经 domain Repository 接口拿数据，未直接注入 Mapper / Client。
- [ ] DomainService 不碰技术实现（无 Mapper / HTTP 注入），只依赖 Repository 接口。
- [ ] Repository 接口在 domain，实现在 infra，未在 domain import 实现类 / Po。
- [ ] RepositoryImpl 注入 IService 查库，未直接注入 Mapper（详见 references/mybatis-plus）。
- [ ] 调用单向 web→biz→domain（domain 经 Repository 接口调 infra 实现），biz/domain 未 import infra 实现类 / Po / Mapper。
- [ ] Maven 多模块：pom 依赖 web→biz→domain、infra→domain（infra 依赖 domain 实现接口），无 domain→infra（成环编译不过）、无 infra→biz 等反向。
- [ ] 归层用决策树过一遍（换协议还在不在 → 规则还是协调 → 技术实现）。
- [ ] 包结构按聚合分包对齐第二节白名单，无自造子包（biz 无 `model/`/`XxxBizConfig`、domain `service/` 无 Command/Result、web 聚合无 `model/`、infra 四件套收拢在 `repo/`）；搭骨架/新聚合落包按 minimal-example 逐包对齐。
