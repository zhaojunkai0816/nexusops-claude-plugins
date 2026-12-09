---
name: mybatis
description: "MyBatis / MyBatis-Plus DAO 层编码纪律：DAO 基础设施自建（PageResult/PageUtil/审计填充器/JSON TypeHandler）、分页、审计字段、乐观锁软删除、全局装配、DAO 单测、MP 版本迁移。当用户要「写 DAO、持久化、Mapper/Service 怎么用、分页怎么传、审计字段谁填、乐观锁、软删除、JSON 列、批量更新、MP 升级」，或提到 MyBatis、MyBatis-Plus、@Version、@TableLogic、MetaObjectHandler、分页插件 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# MyBatis / MyBatis-Plus DAO 层纪律

## 前置：DAO 基础设施由项目自建

DAO 层依赖一组通用类：分页结果 `PageResult`、分页工具 `PageUtil`、审计填充器 `MetaObjectHandler`、JSON 扩展列 `TypeHandler`。这些类是项目自带的 DAO 层基础设施，由项目自己实现，不依赖任何外部 base 包。新项目照本 skill 的 references 模板落地；写 DAO 前先确认项目已经具备这些类，缺哪个按对应 reference 补齐，再统一复用。禁退回手写分页、手填审计字段、手拼 JSON。

> 项目形态会影响这些类放哪。ddd 多模块分层项目里，`PageResult` 这类 domain 签名要用的类放公共基础模块（团队 base 库已有 common、core jar 就优先用，没有就自建 `<app>-common`），不能沉在 infra 本地；简单 CRUD 单体项目，项目内自建即可。「不依赖外部 base 包」指不引第三方或外部团队封装的 DAO 基建包，类本体始终是项目侧实现。

## 一、依赖与版本

- 用 `mybatis-plus-spring-boot4-starter`（Boot 4）。Boot 3 存量项目用 `-spring-boot3-starter`，两者不通用，boot3 starter 在 Boot 4 下不装配。
- 引 `mybatis-plus-jsqlparser`。新版 MP 把 JSqlParser 拆了包，分页插件依赖它改写 SQL；不引则分页和插件报找不到类。
- 注意 import 的版本差异，这是真陷阱，从 3.5.17 起生效。`IService`、`ServiceImpl` 的包路径变了：3.5.16 及更早是 `com.baomidou.mybatisplus.extension.service.*`；3.5.17 起（含 3.5.18）是 `com.baomidou.mybatisplus.spring.service.*`，类移进了 `mybatis-plus-spring` 模块，旧包没有兼容类。升级 MP 后 import 必须同步改，否则编译失败。依赖不用新增，starter 经 `mybatis-plus` 已经传递依赖 `mybatis-plus-spring`。

## 二、Mapper 与 Service 的使用纪律

- 自定义、批量方法放在 ServiceImpl 里，Mapper 不写 Wrapper 能表达的 SQL。bulk UPDATE 用 `baseMapper.update(null, wrapper)` 拿受影响行数；带归属隔离的逻辑删除用 `baseMapper.delete(wrapper)`；幂等检查用 `baseMapper.exists(wrapper)`。
- JOIN 是 Mapper 的唯一例外。Wrapper 表达不了 JOIN，联查 SQL 放 Mapper（`@Select` 注解或 XML）。联查只做过滤、去重、排序，返回单表 PO。
- 条件 wrapper 只拼 WHERE。
- orderBy 只在返回行的 page、list 调用处按需追加。count、exists 复用带 ORDER BY 的 wrapper，在 PostgreSQL 严格模式下报错；MySQL 宽容，只在 PG 炸。

## 三、分页标准流

infra 层一行流：

```java
Page<XxxPo> page = PageUtil.createPage(query.getPageNum(), query.getPageSize());
Page<XxxPo> result = xxxService.page(page, buildWrapper(query).orderByDesc(XxxPo::getCreatedAt));
return PageUtil.createPageResult(result, converter::po2Entity);
```

- 参数归一化收口在 `PageUtil`：null 和非法值转默认，pageSize 上限钳制。
- `PageResult` 是五元组（pageNum、pageSize、total、pages、records），pages 在构造时自动计算。
- 带 mapper 的版本直接完成 `Page<Po>` 到 `PageResult<Entity>` 的转换。
- 模板见 [`references/pagination.md`](references/pagination.md)。

## 四、审计字段、乐观锁与软删除

- `MetaObjectHandler`（项目自建）统一自动填充。insert 填全套：created_at、created_by、updated_at、updated_by、deleted=0、record_ver=1；update 只填 updated_at、updated_by。业务代码不手动 set。
- PO 上用 `@TableField(fill = FieldFill.INSERT / INSERT_UPDATE)` 标填充时机。乐观锁是 `@Version` 加 record_ver，软删除是 `@TableLogic` 加 deleted。fill 注解的字段名要和处理器 strictFill 声明一一对应，否则不生效。
- 只增、只改少量字段的表可以豁免 update 侧和 version 字段，删减时在 PO 注释里说明原因。
- 乐观锁和分页要在 MybatisPlusConfig 里装配插件链：乐观锁在前、分页在后（分页必须最后），分页插件显式声明 DbType。

模板见 [`references/audit-and-lock.md`](references/audit-and-lock.md)；装配见 [`references/config.md`](references/config.md)。

## 五、JSON 扩展列

- Map 扩展属性（`Map<String,Object>`）用自定义 TypeHandler（`BaseTypeHandler<Map<String,Object>>`）：写 Map 转 JSON 字符串，读 JSON 转 Map。null 语义按空 Map、null 转 NULL，读 null 和空白转 null。PO 上标 `@TableField(typeHandler = ...)`。
- 结构化 JSON 列用 `JacksonTypeHandler`。
- 有一个高频坑：读取要生效，PO 必须标 `@TableName(value=..., autoResultMap = true)`。缺了它，select 不走 `@TableField(typeHandler=...)`。

模板见 [`references/json-fields.md`](references/json-fields.md)。

## 六、全局装配

MybatisPlusConfig 装配两个 Bean：`MetaObjectHandler` 负责审计自动填充；`MybatisPlusInterceptor` 负责乐观锁加分页，乐观锁在前、分页最后，分页插件显式 `DbType.POSTGRE_SQL`。

模板见 [`references/config.md`](references/config.md)。

## 七、DAO 单测

- PageUtil 是纯逻辑，单测不起 Spring 容器，期望值独立计算，用 `@Nested` 加中文 `@DisplayName` 分组。
- MetaObjectHandler 的测试，被测实体要带 `@TableName` 加 `@TableField(fill=...)`，启动时用 `TableInfoHelper.initTableInfo` 注册元数据（strictFill 依赖 TableInfo），当前用户经 SecurityContext 注入。
- TypeHandler 的测试，JDBC 三件套全部 mock，验证序列化、null 语义、非法 JSON 抛 SQLException。

模板见 [`references/dao-tests.md`](references/dao-tests.md)。

## 八、反模式

| 反例 | 正例 |
| --- | --- |
| 手写分页组装、手填审计字段、手拼 JSON | 复用项目自建的 PageUtil、MetaObjectHandler、TypeHandler |
| count、exists 复用带 ORDER BY 的 wrapper | orderBy 只在返回行查询处追加（PostgreSQL 严格模式） |
| `@TableField(typeHandler)` 忘配 autoResultMap | select 走 typeHandler 的前提 |
| 引外部 base 包的 DAO 类（PageResult、分页工具、handler） | 项目自建，本 skill 模板落地 |
| 业务代码手动 set 审计字段 | MetaObjectHandler 统一填充 |
| MP 升级后不改 import | 包路径迁移见第一节，旧包无兼容类 |

## 验证清单

- [ ] DAO 基础设施（PageResult、PageUtil、MetaObjectHandler、TypeHandler）项目自建，未引外部 base 包。
- [ ] PO fill 注解字段与 MetaObjectHandler strictFill 声明一一对应。
- [ ] JSON 列 PO 已配 `@TableName(autoResultMap = true)`。
- [ ] 插件链：乐观锁在前、分页最后，分页显式 DbType。
