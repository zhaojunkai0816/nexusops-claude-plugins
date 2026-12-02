# db

数据库设计与迁移方法论插件，补 agile-dev:architect 的数据层深度。PG 为主，注明 MySQL 差异。

## 组件

- `skills/db-design-migration/`（数据层方案设计时自动加载）：schema 设计与选型、表命名归属、索引与多租户策略、Expand-Contract 零停机迁移、产出物组织。判据在 `references/` 三文件。
- `skills/db-performance-testing/`（SQL 性能取证时自动加载）：执行计划判读、慢查询日志、索引失效写法、查询次数。

## 边界

- 执行迁移与 DBA 运维转 devops-engineer / DBA 流程，本插件方案导向。
- SQL 写法规范（mybatis-plus 等）转 java 插件。
- 接口并发与容量转 `performance:performance-testing`。连接池与数据库参数调优不归本插件。
