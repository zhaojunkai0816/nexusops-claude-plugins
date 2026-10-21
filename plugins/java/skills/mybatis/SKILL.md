---
name: mybatis
description: MyBatis-Plus DAO 层编码指引：PO/Mapper/IService/RepositoryImpl 标准栈、分页（PageResult/PageUtil）、审计字段自动填充（MetaObjectHandler+@TableField(fill)）、乐观锁 @Version、软删除 @TableLogic、JSON 扩展列（自定义 TypeHandler/JacksonTypeHandler）、MybatisPlusConfig 插件链、DAO 单测。当用户要「写 DAO/持久化、MyBatis-Plus、Mapper/IService/Repository、PO、分页、PageResult/PageUtil、审计字段、乐观锁、软删除、扩展属性、JSON 列、TypeHandler、LambdaQueryWrapper/LambdaUpdateWrapper、批量更新、exists 幂等」，或提到 MyBatis-Plus、分页、audit 字段、@Version、@TableLogic、MetaObjectHandler、分页插件时使用。 不要用于：表结构设计与零停机迁移（查 db:db-design-migration）、Redis 缓存（查 java:redis-cache）、敏感字段加密体系（查 java:java-sensitive-data）。
user-invocable: false
paths:
  - "**/*.java"
---

# mybatis —— MyBatis-Plus DAO 层编码指引

> 项目用 MyBatis-Plus 做持久化。本 skill 给 DAO 层（infra 持久化）标准写法：分层栈、分页、审计字段、乐观锁/软删除、JSON 扩展列、全局装配、自定义批量方法、单测。自包含、不读项目本地文件。
> 关联：DDD infra 层 repo 四件套组织见同插件 `java:ddd-code-style` 的 references/mybatis-plus；Po↔Entity 转换与 MapStruct 陷阱见 `java:mapstruct`；枚举 code 边界见 java-coding-style 的 references/enum-convention；应用层防护（分布式锁/幂等，与 DB 乐观锁构成三层防线）见 `java:java-concurrency-guard`；敏感字段加密 TypeHandler 与盲索引见 `java:java-sensitive-data`。

## 〇、DAO 基础设施自建原则（硬约束）

DAO 层依赖一组通用类：分页结果 `PageResult`、分页工具 `PageUtil`、审计填充器 `MetaObjectHandler`、JSON 扩展列 `TypeHandler`。**这些类是项目自带的 DAO 层基础设施，由项目自己实现，不依赖任何外部 base 包**——新项目照本 skill 的 references 模板落地。判定口诀：写 DAO 前先确认项目已具备这些类，缺哪个按对应 reference 补齐再统一复用；**禁**退回手写分页 / 手填审计字段 / 手拼 JSON。

## 一、标准栈：PO / Mapper / IService / RepositoryImpl

infra 层每个聚合一个 repo 四件套（详细组织见 `java:ddd-code-style` 的 references/mybatis-plus）：

```
<aggregate>/repo/
├── po/XxxPo.java                    持久化对象（@TableName 对应表）
├── mapper/XxxMapper.java            extends BaseMapper<XxxPo>（保持空）
├── service/XxxService.java          extends IService<XxxPo>
├── service/impl/XxxServiceImpl.java extends ServiceImpl<XxxMapper, XxxPo>
└── repository/XxxRepositoryImpl.java  @Repository，注入 XxxService 查库
```

核心原则（判定口诀）：
- **RepositoryImpl 注入 IService，不直接注入 Mapper**。Mapper 只被 ServiceImpl 持有（`ServiceImpl<XxxMapper, XxxPo>`），对 RepositoryImpl 不可见。
- **Po ↔ Entity 经 Converter 转换，Po 不外泄**到 domain/biz/web。
- **自定义 / 批量方法放 ServiceImpl**，Mapper 保持空：bulk UPDATE 走 `baseMapper.update(null, wrapper)` 拿受影响行数；带归属隔离的逻辑删除走 `baseMapper.delete(wrapper)`；幂等检查走 `baseMapper.exists(wrapper)`。
- **条件 wrapper 只拼 WHERE（buildWrapper）**；orderBy 只在返回行的 page/list 调用处按需追加——count/exists 复用带 ORDER BY 的 wrapper，PostgreSQL 严格模式报「column must appear in GROUP BY」（MySQL 宽容，只在 PG 炸）。

## 二、分页标准流

三层职责：web 收 pageNum/pageSize（Integer 入参）→ biz 透传 QueryDto（可追加过滤条件）→ infra 归一化参数 + 查库 + 转 `PageResult<Entity>`。

infra 一行流：

```java
Page<XxxPo> page = PageUtil.createPage(query.getPageNum(), query.getPageSize());
Page<XxxPo> result = xxxService.page(page, buildWrapper(query).orderByDesc(XxxPo::getCreatedAt));
return PageUtil.createPageResult(result, converter::po2Entity);
```

要点：参数归一化收口在 `PageUtil`（null/非法→默认、pageSize 上限钳制）；`PageResult` 五元组（pageNum/pageSize/total/pages/records）+ pages 自动计算；带 mapper 版直接完成 `Page<Po> → PageResult<Entity>`。模板见 [references/pagination.md](references/pagination.md)。

## 三、审计字段 + 乐观锁 + 软删除

- **MetaObjectHandler**（项目自建）统一自动填充：insert 填 created_at/created_by/updated_at/updated_by/deleted=0/record_ver=1；update 只填 updated_at/updated_by。业务代码不手动 set。
- **PO 注解**：`@TableField(fill = FieldFill.INSERT / INSERT_UPDATE)` 标填充时机；`@Version` + record_ver 乐观锁；`@TableLogic` + deleted 软删除。**fill 注解字段名与处理器 strictFill 声明一一对应**，否则不生效。
- **只增 / 只改少量字段的表可豁免** update 侧与 version 字段（如只增表不设 updated_by/record_ver），删减时 PO 注释说明原因。
- **乐观锁与分页需在 MybatisPlusConfig 装配插件链**：乐观锁在前、分页在后（分页必须最后），分页插件显式声明 DbType。

模板见 [references/audit-and-lock.md](references/audit-and-lock.md)；装配见 [references/config.md](references/config.md)。

## 四、JSON 扩展列

- **Map&lt;String,Object&gt; 扩展属性** → 自定义 TypeHandler（`BaseTypeHandler<Map<String,Object>>`）：写 Map→JSON 字符串，读 JSON→Map；空 Map/null→写 NULL，读 null/空白→null。PO 上 `@TableField(typeHandler = ...)`。
- **结构化 JSON 列** → `JacksonTypeHandler`。
- **前提（高频坑）**：`@TableField(typeHandler=...)` 的读取要生效，PO 必须 `@TableName(value=..., autoResultMap = true)`，否则 select 不走 typeHandler。

模板见 [references/json-fields.md](references/json-fields.md)。

## 五、全局装配

MybatisPlusConfig 装配两个 Bean：

1. `MetaObjectHandler`（审计自动填充）
2. `MybatisPlusInterceptor`（乐观锁 + 分页：乐观锁在前、分页最后，分页插件显式 `DbType.POSTGRE_SQL`）

依赖：`mybatis-plus-spring-boot3-starter` + `mybatis-plus-jsqlparser`（新版 MP 将 JSqlParser 拆包，分页插件依赖它）。模板见 [references/config.md](references/config.md)。

## 六、DAO 单测

- **PageUtil**：纯逻辑单测，不起 Spring 容器，期望值独立计算（不复用被测内部实现），`@Nested` + 中文 `@DisplayName` 分组。
- **MetaObjectHandler**：被测实体带 `@TableName + @TableField(fill=...)`，启动时 `TableInfoHelper.initTableInfo` 注册元数据（strictFill 依赖 TableInfo）；当前用户经 SecurityContext 注入。
- **TypeHandler**：PreparedStatement / ResultSet / CallableStatement 全部 mock，验证序列化、null 语义、非法 JSON 抛 SQLException。

模板见 [references/dao-tests.md](references/dao-tests.md)。

## 七、反模式

- ❌ RepositoryImpl 直接注入 Mapper / 手写 SQL 字符串 → ✅ 注入 IService 用高阶方法（save/list/exists/count/removeByIds/lambdaQuery）。
- ❌ 手写分页组装 / 手填审计字段 / 手拼 JSON → ✅ 复用项目自建 PageUtil / MetaObjectHandler / TypeHandler。
- ❌ count/exists 复用带 ORDER BY 的 wrapper → ✅ orderBy 只在返回行查询处追加（PostgreSQL 严格模式）。
- ❌ `@TableField(typeHandler)` 忘配 `autoResultMap` → ✅ select 走 typeHandler 的前提。
- ❌ 引用外部 base 包的 DAO 类（PageResult / 分页工具 / handler）→ ✅ 项目自建，本 skill 模板落地。

## Checklist

- [ ] 项目已具备 DAO 基础设施（PageResult / PageUtil / MetaObjectHandler / JSON TypeHandler），缺则按 references 模板补齐。
- [ ] repo 四件套齐全；RepositoryImpl 注入 IService 未直接注入 Mapper；Po 经 Converter 不外泄。
- [ ] 分页走 PageUtil（参数归一化）+ PageResult 返回，未手写。
- [ ] 审计字段经 MetaObjectHandler 自动填充；PO fill 注解与处理器字段一一对应；只增表豁免 update/version 有注释。
- [ ] 乐观锁 @Version + 软删除 @TableLogic 注解正确；插件链装配（乐观锁在前、分页最后 + 显式 DbType）。
- [ ] JSON 扩展列用 TypeHandler + `@TableName(autoResultMap = true)`。
- [ ] 自定义 / 批量方法放 ServiceImpl（affected rows / exists 语义），Mapper 保持空。
- [ ] 单测覆盖 PageUtil / MetaObjectHandler / TypeHandler 纯逻辑，期望值独立计算。
