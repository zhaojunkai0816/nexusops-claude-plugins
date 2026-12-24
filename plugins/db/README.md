# db

数据库设计与迁移方法论插件。PG 为主，注明 MySQL 差异。

## 安装与用法

- 安装：`claude plugin install db@nexusops-plugins`。声明它为依赖的插件随安装带入，也可单独装。
- 用法：设计数据层方案或写迁移时加载 `db:db-design-migration`；排查慢 SQL 时加载 `db:db-performance-profiling`。两个 skill 都不进 `/` 菜单，由模型按任务自动加载。

## 组件

- `skills/db-design-migration/`（数据层方案设计时自动加载）：schema 设计与选型、表命名归属、索引与多租户策略、Expand-Contract 零停机迁移、产出物组织。判据在 `references/` 三文件。
- `skills/db-performance-profiling/`（SQL 性能取证时自动加载）：执行计划判读、慢查询日志、索引失效写法、查询次数。
