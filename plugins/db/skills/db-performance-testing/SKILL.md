---
name: db-performance-testing
description: "数据库性能取证：判读执行计划定位单条 SQL 的索引命中与扫描成本，覆盖 PostgreSQL 与 MySQL。当用户要「SQL 慢、慢查询、看 EXPLAIN、执行计划、索引没命中、全表扫描、filesort、临时表、大表查询优化、数据库性能测试」时使用。"
user-invocable: false
---

# SQL 性能取证

## 一、先决条件：数据量贴近生产

- 空库或几百行上测执行计划无意义，优化器会选完全不同路径。
- 准备同数量级数据（百万行表造百万行），字段分布贴近生产（区分度、NULL 比例）。
- 测试实例独立，造数脚本可重复执行并清理。

## 二、看执行计划

### PostgreSQL

```sql
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT * FROM orders WHERE tenant_id = 42 AND status = 'PAID' ORDER BY created_at DESC LIMIT 20;
```

核心信号：

- 大表出现 Seq Scan 且 `rows` 很大：索引缺失或条件不匹配。
- `rows` 估算与实际行数差几个数量级：统计信息过期，跑 `ANALYZE`。该跑阈值按表规模与更新频率实测校准。
- `Buffers` 的 `shared read` 高：大量读盘，缓存未命中。
- `Sort Method: external merge Disk`：排序落盘，考虑索引排序或减少排序量。
- Nested Loop 内层扫描次数远大于外层行数：缺索引或连接条件问题。

### MySQL 8

```sql
EXPLAIN ANALYZE
SELECT * FROM orders WHERE tenant_id = 42 AND status = 'PAID' ORDER BY created_at DESC LIMIT 20;
```

核心信号：

- `type` 为 `ALL` 且属核心查询：全表扫描，要给出原因。
- `key` 为空或非预期索引：索引未命中。
- `Extra` 出现 `Using filesort` 或 `Using temporary`：核心链路要消除或解释。
- `Using index`：覆盖索引，免回表。

在生产大表上禁裸跑 `EXPLAIN ANALYZE`，它会真实执行。先确认影响或走只读从库。

## 三、索引失效的常见写法

先查这三类：

| 写法 | 问题 | 改法 |
| --- | --- | --- |
| 函数或运算包列（`YEAR(created_at)=2024`） | 列被加工，走不了索引序 | 运算移到常量侧，改写成范围条件 |
| 前导通配（`LIKE '%abc'`） | B-tree 无法走前导匹配 | 前缀匹配、全文检索或搜索引擎 |
| 隐式类型转换（`user_id = '123'`，列是整数） | 可能失效 | 参数类型与列一致 |

低区分度单列、联合索引违反最左前缀同理：优化器算不出选择性或走不了索引序。联合索引顺序设计转 `db:db-design-migration`。

## 四、慢查询日志

- PostgreSQL：设 `log_min_duration_statement = 200ms`。
- PG 聚合用 `pg_stat_statements`，按总耗时、平均耗时、调用次数排序。
- MySQL：设 `slow_query_log=ON` 与 `long_query_time=0.2`。
- MySQL 聚合用 `pt-query-digest` 或 `performance_schema`。
- 排序看总耗时（调用次数乘平均耗时），高频中速查询常是主要成本。
- 慢查询数与 Top SQL 纳入发布前检查，新增慢查询要能解释。

## 五、查询次数

- 一次请求的 SQL 次数应接近常数，随返回条数线性增长即 N+1。
- ORM 侧取证与改法：Python 转 `python:python-data-access`，Java 转 `java:mybatis`。

## 六、判定与产物

- 单条查询目标按业务定：核心链路 < 50ms，普通查询 < 200ms。超过要能解释数据量、排序或聚合。
- 结论四要素：SQL、执行计划关键行（type/key/rows/Extra 或 Scan/Buffers）、数据量、实测耗时。
- 过程产物落 `.claude/specs/<specId>/performance/`，索引设计结论进项目数据模型文档。
- 并发与吞吐结论交 k6（`performance:performance-testing`），不从单条 SQL 推断。
