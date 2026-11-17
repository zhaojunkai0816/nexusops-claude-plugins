---
name: db-performance-testing
description: 数据库性能取证：EXPLAIN / EXPLAIN ANALYZE 执行计划判读（索引命中、扫描行数、回表、filesort/temporary）、PostgreSQL 与 MySQL 差异、慢查询日志、大表数据量下的查询耗时、参数化查询与索引选择性验证。当用户要「SQL 慢、慢查询、EXPLAIN、执行计划、索引没命中、全表扫描、filesort、临时表、大表查询优化、数据库性能测试」时使用。不要用于：库表设计与迁移（查 db:db-design-migration）、接口/服务负载压测（查 performance:performance-testing，k6）、ORM 层 N+1 与分页写法（查 python:python-data-access / java:mybatis）、连接池与数据库参数调优、NoSQL。
user-invocable: false
---

# db-performance-testing —— SQL 与索引怎么取证

本 skill 管**单条 SQL 的执行成本与索引命中**。并发压力与容量从接口层用 k6 打（`performance:performance-testing`）；表结构与索引设计归 `db:db-design-migration`。

## 一、先决条件：数据量必须贴近生产

- 在空库 / 几百行数据上测执行计划没有意义——优化器会选完全不同的路径（全表扫描反而更快）。
- 至少准备同数量级数据（如百万行表就造百万行），字段分布也要接近（高/低区分度、NULL 比例）。
- 测试库/测试实例独立，造数脚本可重复执行并清理。

## 二、看执行计划

### PostgreSQL

```sql
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT * FROM orders WHERE tenant_id = 42 AND status = 'PAID' ORDER BY created_at DESC LIMIT 20;
```

重点看：

- **Seq Scan vs Index Scan / Index Only Scan**：大表上出现 Seq Scan 且 `rows` 很大，通常是索引缺失或条件不匹配。
- **`rows` 估算 vs 实际行数**：偏差几个数量级 → 统计信息过期（`ANALYZE`）或条件写法让优化器估不准。
- **统计信息保鲜**：大批量导入/更新后主动 `ANALYZE`，不等查询变慢；「偏差多大该跑」无万能阈值，结合表规模与更新频率实测校准。
- **Buffers**：`shared read` 高 = 大量读盘/缓存未命中；`shared hit` 高是缓存命中。
- **Sort / Hash**：`Sort Method: external merge Disk` = 排序落盘，考虑索引排序或减少排序量。
- **Nested Loop 内层执行次数**：内层扫描次数远大于外层行数，常是缺索引或连接条件问题。

### MySQL 8

```sql
EXPLAIN ANALYZE
SELECT * FROM orders WHERE tenant_id = 42 AND status = 'PAID' ORDER BY created_at DESC LIMIT 20;
```

重点看：

- **`type`**：`ALL`（全表）→ `index`（全索引扫描）→ `range` → `ref` → `eq_ref` → `const`，越靠右越好；核心查询出现 `ALL` 要解释原因。
- **`key` / `possible_keys`**：`key` 为空或不是预期索引 = 没命中。
- **`rows`**：预估扫描行数，乘以过滤比例判断是否可接受。
- **`filtered`**：过滤后剩余比例，过低说明索引选择性差。
- **`Extra`**：`Using filesort`（额外排序）、`Using temporary`（临时表）在核心链路上要消除或解释。
- **`Using index`**：覆盖索引，免回表。

## 三、索引失效的常见写法

高发三例（先查这三个）：

| 写法 | 问题 | 改法 |
| --- | --- | --- |
| 函数/运算包列：`WHERE YEAR(created_at) = 2024`、`price * 2 > 100` | 列被加工，索引无法走序 | 函数/运算移到常量侧（范围条件 `created_at >= '2024-01-01' AND < '2025-01-01'`、`price > 50`） |
| `WHERE name LIKE '%abc'` | 前导通配无法走 B-tree | 前缀匹配 / 全文检索 / 搜索引擎 |
| 隐式类型转换 `WHERE user_id = '123'`（列是整数） | 可能失效 | 参数类型与列一致 |

其余写法（低区分度单列、联合索引违反最左前缀等）同理——本质都是让优化器算不出索引的选择性或走不了索引序；联合索引顺序设计归 `db:db-design-migration`。

## 四、慢查询日志

- **PostgreSQL**：`log_min_duration_statement = 200ms`，用 `pg_stat_statements` 按总耗时/平均耗时/调用次数排序。
- **MySQL**：`slow_query_log=ON` + `long_query_time=0.2`，用 `pt-query-digest` 或 `performance_schema` 聚合。
- 排序看**总耗时**（调用次数 × 平均耗时），不要只看单次最慢——高频中速查询往往才是主要成本。
- 慢查询数与 Top SQL 纳入发布前检查；新增慢查询要能解释。

## 五、查询次数（与接口层配合）

- 一次请求的 SQL 次数应接近常数；随返回条数线性增长 = N+1。
- ORM 侧取证与改法：Python 查 `python:python-data-access`，Java 查 `java:mybatis`。
- 本文只负责「单条 SQL 本身快不快」，不负责「一个请求查了多少次」。

## 六、判定与产物

- 单条查询目标（按业务定）：核心链路 < 50ms，普通查询 < 200ms；超过要能解释原因（数据量、排序、聚合）。
- 结论四要素：SQL、执行计划关键行（type/key/rows/Extra 或 Scan/Buffers）、数据量、实测耗时；缺一不成立。
- 结论落点真相源见 `performance:performance-testing` §七：过程产物落 `.claude/specs/<specId>/performance/`；索引设计结论进项目数据模型文档。
- 并发与吞吐结论交给 k6（`performance:performance-testing`），不从单条 SQL 推断。

## 红线

- **禁**空库 / 小数据量结论当性能结论。
- **禁**只看 `EXPLAIN` 不看 `ANALYZE` 的实际行数与耗时（估算可能错）。
- **禁**为消 `filesort` 盲目加索引——先看排序量、覆盖索引与业务是否真的需要该排序。
- **禁**在生产直接跑 `EXPLAIN ANALYZE` 于大表重查询（会真实执行），先确认影响或走只读从库。
