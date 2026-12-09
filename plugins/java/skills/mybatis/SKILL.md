---
name: mybatis
description: "MyBatis / MyBatis-Plus DAO 层编码纪律：DAO 基础设施自建（PageResult/PageUtil/审计填充器/JSON TypeHandler）、分页、审计字段、乐观锁软删除、全局装配、DAO 单测、MP 版本迁移。当用户要「写 DAO、持久化、Mapper/Service 怎么用、分页怎么传、审计字段谁填、乐观锁、软删除、JSON 列、批量更新、MP 升级」，或提到 MyBatis、MyBatis-Plus、@Version、@TableLogic、MetaObjectHandler、分页插件 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# mybatis —— MyBatis / MyBatis-Plus DAO 层纪律

> DDD 分层下的 infra 组织与归层（repo 四件套、IService 收口、联查契约）见 `java:ddd-architecture` 的 references/mybatis-plus。

> 关联：
>
> - Po↔Entity 转换与 MapStruct 陷阱见 `java:mapstruct`
> - 枚举 code 边界见 `java:java-coding-style` 的 `references/enum-design.md`
> - 应用层防护（分布式锁、幂等，与 DB 乐观锁构成三层防线）见 `java:java-concurrency-guard`
> - 敏感字段加密 TypeHandler 与盲索引见 `java:java-sensitive-data`

## 前置：DAO 基础设施自建原则（硬约束）

DAO 层依赖一组通用类：分页结果 `PageResult`、分页工具 `PageUtil`、审计填充器 `MetaObjectHandler`、JSON 扩展列 `TypeHandler`。

- 这些类是项目自带的 DAO 层基础设施，由项目自己实现，不依赖任何外部 base 包。
- 新项目照本 skill 的 references 模板落地。
- 写 DAO 前先确认项目已具备这些类，缺哪个按对应 reference 补齐再统一复用。
- 禁退回手写分页、手填审计字段、手拼 JSON。

> 项目形态限定：ddd 多模块分层项目，`PageResult` 这类 domain 签名要用的类放公共基础模块（团队 base 库既有 common、core jar 优先，无则自建 `<app>-common`），不能沉在 infra 本地；简单 CRUD 单体项目，项目内自建即可。「不依赖外部 base 包」指不引第三方或外部团队封装的 DAO 基建包，类本体始终是项目侧实现。

## 一、依赖与版本

- `mybatis-plus-spring-boot4-starter`（Boot 4）。
- Boot 3 存量项目用 `-spring-boot3-starter`。
  - 两者不通用：boot3 starter 在 Boot 4 下不装配。
- `mybatis-plus-jsqlparser`：新版 MP 将 JSqlParser 拆包，分页插件依赖它做 SQL 改写。
  - 不引入则分页、插件报找不到类。
- import 版本差异（真陷阱，3.5.17 起）：`IService`、`ServiceImpl` 的包路径变更。
  - 3.5.16 及更早为 `com.baomidou.mybatisplus.extension.service.*`。
  - 3.5.17 起（含 3.5.18）为 `com.baomidou.mybatisplus.spring.service.*`。
    - 类移入 `mybatis-plus-spring` 模块，旧包无兼容类。
  - 升级 MP 后 import 必须同步改，否则编译失败。
  - 依赖无需新增：starter 经 `mybatis-plus` 传递依赖 `mybatis-plus-spring`。

## 二、Mapper 与 Service 使用纪律

- 自定义、批量方法放 ServiceImpl，Mapper 不写 Wrapper 能表达的 SQL。
  - bulk UPDATE 走 `baseMapper.update(null, wrapper)` 拿受影响行数。
  - 带归属隔离的逻辑删除走 `baseMapper.delete(wrapper)`。
  - 幂等检查走 `baseMapper.exists(wrapper)`。
- JOIN 是 Mapper 唯一例外：Wrapper 无法表达 JOIN，联查 SQL 放 Mapper（`@Select` 注解或 XML）。
  - 联查只做过滤、去重、排序，返回单表 PO。
- 条件 wrapper 只拼 WHERE。
- orderBy 只在返回行的 page、list 调用处按需追加。
  - count、exists 复用带 ORDER BY 的 wrapper，PostgreSQL 严格模式报错（MySQL 宽容，只在 PG 炸）。

## 三、分页标准流

infra 一行流：

```java
Page<XxxPo> page = PageUtil.createPage(query.getPageNum(), query.getPageSize());
Page<XxxPo> result = xxxService.page(page, buildWrapper(query).orderByDesc(XxxPo::getCreatedAt));
return PageUtil.createPageResult(result, converter::po2Entity);
```

- 参数归一化收口在 `PageUtil`：null、非法转默认，pageSize 上限钳制。
- `PageResult` 五元组（pageNum、pageSize、total、pages、records），pages 构造时自动计算。
- 带 mapper 版直接完成 `Page<Po>` 到 `PageResult<Entity>`。
- 模板见 [`references/pagination.md`](references/pagination.md)。

## 四、审计字段 + 乐观锁 + 软删除

- MetaObjectHandler（项目自建）统一自动填充。
  - insert 填全套：created_at、created_by、updated_at、updated_by、deleted=0、record_ver=1。
  - update 只填 updated_at、updated_by。
  - 业务代码不手动 set。
- PO 注解：`@TableField(fill = FieldFill.INSERT / INSERT_UPDATE)` 标填充时机。
  - 乐观锁是 `@Version` 加 record_ver。
  - 软删除是 `@TableLogic` 加 deleted。
  - fill 注解字段名与处理器 strictFill 声明一一对应，否则不生效。
- 只增、只改少量字段的表可豁免 update 侧与 version 字段，删减时 PO 注释说明原因。
- 乐观锁与分页需在 MybatisPlusConfig 装配插件链：乐观锁在前、分页在后（分页必须最后），分页插件显式声明 DbType。

模板见 [`references/audit-and-lock.md`](references/audit-and-lock.md)；装配见 [`references/config.md`](references/config.md)。

## 五、JSON 扩展列

- Map 扩展属性（`Map<String,Object>`）→ 自定义 TypeHandler（`BaseTypeHandler<Map<String,Object>>`）。
  - 写 Map 转 JSON 字符串，读 JSON 转 Map。
  - null 语义：空 Map、null 转 NULL，读 null、空白转 null。
  - PO 上 `@TableField(typeHandler = ...)`。
- 结构化 JSON 列 → `JacksonTypeHandler`。
- 前提（高频坑）：读取要生效，PO 必须 `@TableName(value=..., autoResultMap = true)`。
  - 缺了它 select 不走 `@TableField(typeHandler=...)`。

模板见 [`references/json-fields.md`](references/json-fields.md)。

## 六、全局装配

MybatisPlusConfig 装配两个 Bean：

1. `MetaObjectHandler`（审计自动填充）
2. `MybatisPlusInterceptor`（乐观锁加分页：乐观锁在前、分页最后，分页插件显式 `DbType.POSTGRE_SQL`）

模板见 [`references/config.md`](references/config.md)。

## 七、DAO 单测

- PageUtil：纯逻辑单测，不起 Spring 容器，期望值独立计算，`@Nested` 加中文 `@DisplayName` 分组。
- MetaObjectHandler：被测实体带 `@TableName` 加 `@TableField(fill=...)`。
  - 启动时 `TableInfoHelper.initTableInfo` 注册元数据（strictFill 依赖 TableInfo）。
  - 当前用户经 SecurityContext 注入。
- TypeHandler：JDBC 三件套全部 mock，验证序列化、null 语义、非法 JSON 抛 SQLException。

模板见 [`references/dao-tests.md`](references/dao-tests.md)。

## 八、反模式

| 反例 | 正例 |
| --- | --- |
| 手写分页组装、手填审计字段、手拼 JSON | 复用项目自建 PageUtil、MetaObjectHandler、TypeHandler |
| count、exists 复用带 ORDER BY 的 wrapper | orderBy 只在返回行查询处追加（PostgreSQL 严格模式） |
| `@TableField(typeHandler)` 忘配 autoResultMap | select 走 typeHandler 的前提 |
| 引外部 base 包的 DAO 类（PageResult、分页工具、handler） | 项目自建，本 skill 模板落地 |
| 业务代码手动 set 审计字段 | MetaObjectHandler 统一填充 |
| MP 升级后不改 import | 包路径迁移见一，旧包无兼容类 |

## Checklist

- [ ] DAO 基础设施（PageResult、PageUtil、MetaObjectHandler、TypeHandler）项目自建，未引外部 base 包。
- [ ] PO fill 注解字段与 MetaObjectHandler strictFill 声明一一对应。
- [ ] JSON 列 PO 已配 `@TableName(autoResultMap = true)`。
- [ ] 插件链：乐观锁在前、分页最后，分页显式 DbType。
