# db

数据库设计与迁移方法论 skill 插件。补 agile-dev:architect 数据层深度。素材源自 CodeBuddy `database-migrations`（sql-migrations）+ `database-design`（database-architect）蒸馏改造：Expand-Contract/Blue-Green 保留可执行 SQL 模板，选型矩阵/索引/多租户从知识型能力清单转为按节对照的决策框架，PG 为主并注明 MySQL 差异（团队栈）。

## 组件

- `skills/db-design-migration/`（`user-invocable: false`，数据层方案设计时 Claude 自动加载）
  - **SKILL.md**：核心纪律（访问模式先行/schema 是 API/零停机默认/不过度设计）+ 判例 + 验证清单
  - `references/schema-design.md`：选型矩阵 / 3NF 与反规范化（冗余必标维护方）/ 索引从查询推导 / 多租户三模式
  - `references/schema-deliverables.md`：知识/工程分层（可执行 DDL 归工程侧不进知识文档）/ 按业务域拆分（README 总览 + 每域一文件）/ 字段字典单一真相源 / 空库不预铺迁移体系
  - `references/zero-downtime-migration.md`：Expand-Contract 两版上线 / NOT NULL 三步 / Blue-Green 双写换表 / 前置校验+后置核对+回滚脚本 / 大表操作 PG-MySQL 速查（适用边界：有迁移工具/有存量数据的演进场景）
- `skills/db-performance-testing/`（`user-invocable: false`，SQL 性能取证时 Claude 自动加载）
  - **SKILL.md**：EXPLAIN / EXPLAIN ANALYZE 判读（索引命中、扫描行数、回表、filesort/temporary）、PG 与 MySQL 差异、慢查询日志、索引失效常见写法、查询次数与接口层分工、判定与产物；表结构与索引设计仍归 `db-design-migration`，接口负载压测归 `performance:performance-testing`

## 边界

- 执行迁移 / DBA 运维 → devops-engineer / DBA 流程（本插件方案导向）
- SQL 写法规范（mybatis-plus 等）→ java 插件
- 单条 SQL 执行计划 / 慢查询 / 索引命中取证 → `db-performance-testing`（本插件）；接口并发与容量 → `performance:performance-testing`；连接池与数据库参数调优 → 不归本插件
