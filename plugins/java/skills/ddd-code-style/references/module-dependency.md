---
name: module-dependency
description: DDD 四层 Maven 多模块依赖方向正误对照：调用方向 ≠ 编译依赖方向，infra 依赖 domain（依赖倒置），domain 不依赖兄弟业务模块；含 pom 正误示例、成环根因、模块内代码落位。多模块后端搭 pom / 排查「Repository 接口在 domain、实现在 infra 编译不过」时读。
---

# DDD 四层 Maven 多模块依赖方向（infra → domain）

> 单模块包分层时「domain 不 import infra」就够了；Maven 多模块（每层一个 module）时 pom 依赖方向必须单独想清楚：「调用方向」和「编译依赖方向」在 domain↔infra 之间是相反的。

## 一、两个方向，别混成一个箭头

| 方向 | 是什么 | 四层的形状 |
| --- | --- | --- |
| 调用方向（运行时控制流） | 谁调谁：web 调 biz、biz 调 domain、domain 经 Repository 接口多态调到 infra 实现（Spring 注入，依赖倒置） | web → biz → domain ⇢ infra |
| 编译依赖方向（import / pom 依赖） | 谁能看见谁的类：RepositoryImpl 在 infra implements domain 的接口，所以 infra 必须依赖 domain | web → biz → domain，另有 infra → domain |

一句话：调用向下走接口，实现向上做依赖。

把「web → biz → domain → infra」一条链同时当调用方向和 pom 依赖方向用，就是在 domain 和 infra 之间把箭头接反了。

## 二、正确的 pom 依赖图（多模块）

```
web（启动模块）
 ├── biz ──────► domain ◄────── infrastructure
 └──────────────────┘                 ▲
        （web 直接依赖 domain/infra 做组装）│
                                      feign（对外契约，独立）
```

| 模块 | pom 依赖的兄弟模块 | 角色 |
| --- | --- | --- |
| `<app>-domain` | 无（零兄弟依赖，最底层） | 领域服务 + Repository 接口 + Entity |
| `<app>-infrastructure` | domain | RepositoryImpl（implements domain 接口）+ Po、Mapper、IService + 外部 Client |
| `<app>-biz` | domain | 业务编排，经 Repository 接口拿数据 |
| `<app>-web` | biz + domain + infrastructure | 启动模块，组装 Spring 上下文 |
| `<app>-feign`（可选） | 无 | 对外 API 契约，供他服务依赖 |

- 公共基础模块（`<app>-common` 或公司既有 common、core jar）承载 BizException、ErrorCode、PageResult 等多层消费横切，各业务模块按需依赖。
  - 它不在上图依赖链里，与「domain 零兄弟依赖」不冲突：那条指业务兄弟模块。
  - 结构细则见 [`minimal-example.md`](minimal-example.md)。
- infra 依赖 domain 是合法且必须的：实现接口、转换 Po↔Entity 都要 import domain 的类型。
- domain 依赖 infra 是致命的（见第三节，成环）。
- web 只依赖 biz 也能传递拿到 domain，但启动组装直接依赖 infrastructure 更显式（不靠传递依赖装配 bean）。
- 模块名按项目实际（`-infra`、`-infrastructure` 都有），认依赖形状，不认后缀。

## 三、split package（共享根包的已知结果）

共享根包加 web、infra 各带 converter，`<应用根包>.<聚合>.converter` 会同时出现在 web 与 infrastructure 两个 jar 里。

- 这是全仓唯一跨 jar 同名的层内子包，其余白名单无交集。
- classpath 运行、Spring / MapStruct / MyBatis 扫描均无影响。
- 只有引入 JPMS 或 ArchUnit 的 split-package 规则才构成违规；要归零就把 infra 的 converter 收进 `repo/converter/`，存量项目改到即迁。

## 四、成环根因

某四模块项目把 pom 依赖照调用链一条线抄下来：

```
错: <app>-web → <app>-biz → <app>-domain → <app>-infra（domain 的 pom 里写了依赖 infra）
                                      <app>-infra → （零兄弟依赖）
```

接着按「Repository 接口在 domain、实现在 infra」写代码：infra 的 `XxxRepositoryImpl implements XxxRepository`，而接口在 domain 模块里，infra 根本看不见它。

补上 `infra → domain` 依赖，domain 又已经 `→ infra`，Maven 循环依赖，`mvn compile` 直接失败。

两个要求（链式 pom + 接口在 domain 实现在 infra）不可同时满足，必须改 pom。

## 五、模块内代码落位

domain 模块：签名只用领域类型，不依赖兄弟业务模块。

```java
// <app>-domain: <聚合>.repository.XxxRepository —— 纯接口，只有 Entity/Dto，无 MyBatis/Spring Data 痕迹
public interface LoginLogRepository {
    void save(LoginLogEntity entity);
    PageResult<LoginLogEntity> page(LoginLogQueryDto query);
    Optional<LoginLogEntity> findById(Long id);
}
```

domain 的领域服务实现标 `@Service`，由 Spring 组件扫描进容器；web 不需要为 domain 服务写 `@Configuration` 装配类。

infrastructure 模块：import 面的一半是 domain 的类型，所以它必须依赖 domain。

```java
// <app>-infrastructure: <聚合>.repo.repository.XxxRepositoryImpl
@Repository
public class LoginLogRepositoryImpl implements LoginLogRepository {   // domain 的接口
    // 注入 IService 用高阶方法查库（四件套见 references/mybatis-plus.md）
    // import 面：domain 的 Entity/Dto/Repository + infra 自己的 Po/Service(IService)/Converter
}
```

infra 层 repo 四件套（po / mapper / service / repository）结构见 [`mybatis-plus.md`](mybatis-plus.md)。

## 六、Checklist（搭/改多模块 pom 时）

- [ ] 无 domain → infra 的 pom 依赖（成环编译不过）。
- [ ] 无 infra → biz、biz → web 等跨层反向依赖。
- [ ] 新建分层模块不照抄「web → biz → domain → infra」链写 pom。
- [ ] 知晓 split package 同名（`<聚合>.converter`），仅 JPMS / ArchUnit 规则时才需归零。
