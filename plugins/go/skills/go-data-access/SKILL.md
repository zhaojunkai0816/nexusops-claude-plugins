---
name: go-data-access
description: Go 数据访问纪律：sqlc 工作流与生成目录禁手改、pgx/pgxpool、事务边界、context 传递、连接池配置、N+1 与批量、分页、nullable/JSON 列、乐观锁/软删除、SQL 注入防护、迁移纪律（并发索引/expand-contract/项目 runner 优先）。当用户要「写 Go 数据层、sqlc 怎么用、pgx 事务、pgxpool 配置、Go N+1、Go 分页、Go 迁移、并发建索引、Go 乐观锁、Go 软删除、Go SQL 注入」或提到 Go 数据库访问时使用。不要用于：数据库选型/索引理论/零停机迁移方案（查 db:db-design-migration）、HTTP 契约（查 go:go-api-design）、通用编码规范（查 go:go-coding-method）。
user-invocable: false
paths:
  - "**/sqlc.yaml"
  - "**/migrations/**"
  - "**/store/**"
  - "**/repo/**"
  - "**/db/**"
---

# go-data-access —— Go 数据访问纪律

数据层是 Go 服务最容易埋雷的地方：事务边界错、连接泄漏、N+1、迁移不可逆。本 skill 定 sqlc/pgx 的用法与迁移纪律；数据库设计与零停机方案归 `db:db-design-migration`。

## 一、先确认项目形态

```bash
test -f sqlc.yaml && sed -n '1,60p' sqlc.yaml
ls internal/store internal/repo pkg/db 2>/dev/null
grep -n "pgxpool.New\|sql.Open\|gorm.Open" -r internal cmd | head
```

- **sqlc + pgx**（基线）：SQL 写在 `.sql` 文件，sqlc 生成类型安全方法，pgx 执行。
- **database/sql**：标准库，手写扫描；注意 `Rows` 关闭与 `Err` 检查。
- **GORM / ent**：项目已用则跟随，不混用两套 ORM。
- **迁移 runner**：项目自带（`cmd/migrate`、goose、golang-migrate、atlas）时按项目；不另起一套。

## 二、sqlc 工作流

1. 在 `pkg/db/queries/*.sql` 写查询，加 `-- name: ListIssues :many` 注释。
2. `sqlc.yaml` 配 `schema`（迁移目录）、`queries`、`gen.go`（`sql_package: pgx/v5`、输出目录）。
3. 跑 `sqlc generate`（版本 pin，如 `go run github.com/sqlc-dev/sqlc/cmd/sqlc@vX.Y.Z generate`）。
4. **生成目录禁手改**：`pkg/db/generated/` 只由生成器写；CI 用 `git diff --exit-code` 拦漂移。
5. 改表结构先改迁移，再改查询，再生成；顺序反了生成会失败。

- 查询命名按动词：`GetIssue` / `ListIssues` / `CreateIssue` / `UpdateIssueStatus`。
- 返回类型用生成 struct；不要手写 row 扫描。
- 复杂查询（动态过滤/聚合）sqlc 表达不了时，用 `db.QueryContext` 手写，仍走 pgx。

## 三、事务边界

- **事务在 service 层开**：一个业务用例一个事务；handler 不开事务，store 不自行嵌套。
- **`defer tx.Rollback()`**：成功后 `Commit`，`Rollback` 返回 `pgx.ErrTxClosed` 可忽略；错误分支必须回滚。
- **事务内用 `q.WithTx(tx)`**：sqlc 生成 `WithTx`，保证同一事务；不要事务内混用 pool 查询。
- **跨聚合一致性**：需要多表原子写时在同一事务；不靠「先写 A 再写 B，失败补偿」糊。
- **长事务禁止**：事务内不做 HTTP/RPC/文件 IO；先把外部数据取好再开事务。
- **隔离级别**：默认 read committed；需要防丢失更新用乐观锁或 `SELECT ... FOR UPDATE`，并写清理由。

```go
func (s *IssueService) Close(ctx context.Context, id string) error {
    tx, err := s.pool.Begin(ctx)
    if err != nil { return err }
    defer func() { _ = tx.Rollback(ctx) }()

    q := s.q.WithTx(tx)
    if err := q.MarkIssueClosed(ctx, id); err != nil { return err }
    if err := q.InsertActivity(ctx, ...); err != nil { return err }
    return tx.Commit(ctx)
}
```

## 四、连接池

- **pgxpool**：`pgxpool.New(ctx, dsn)` + `ParseConfig` 设 `MaxConns` / `MinConns` / `MaxConnLifetime` / `MaxConnIdleTime` / `HealthCheckPeriod`。
- **池大小按部署定**：`MaxConns` × 副本数 ≤ 数据库连接上限；不要每请求建池。
- **启动探活**：`pool.Ping(ctx)`，失败不启动或 readiness 不就绪。
- **关闭**：进程退出时 `pool.Close()`；与优雅停机一起收口。
- **超时**：查询用 `ctx` 带超时；不要依赖数据库默认 statement timeout 兜底。

## 五、查询纪律

- **N+1**：列表项关联数据用 join / `WHERE id = ANY($1)` 批量查，不在循环里单查。
- **分页**：优先游标（`(created_at, id) < ($1, $2) ORDER BY ... LIMIT $3`）；offset 只用于小数据。
- **批量写**：用 `CopyFrom`（pgx）或单条 `INSERT ... VALUES (...), (...)`；不要循环单插。
- **只取需要的列**：`SELECT *` 在大表/宽表上放大 IO 与扫描成本。
- **索引**：查询条件与排序字段要有索引；新索引走并发建（见迁移）。
- **NULL 处理**：sqlc 生成 `pgtype.*` 或指针；在 service 转成领域类型，不把 `pgtype` 泄漏到 API。

## 六、JSON / 特殊类型

- JSON 列用 `json.RawMessage` 或生成的自定义类型；不要在 SQL 里拼 JSON 字符串。
- 数组/枚举用数据库原生类型或明确编码；不要用逗号分隔字符串模拟数组。
- 时间统一 `timestamptz` + UTC；不用 `timestamp` 存跨时区业务时间。
- 金额用 `numeric` / 最小货币单位整数；**禁** float 存金额。

## 七、并发控制

- **乐观锁**：表带 `version`，更新 `WHERE id=$1 AND version=$2`，影响行数 0 即冲突返回 409。
- **软删除**：`deleted_at` 或 `deleted` 标记；所有查询默认过滤，唯一索引要包含删除维度或部分索引。
- **唯一约束**：靠数据库约束防重，不只靠应用层「先查再插」；冲突错误映射为 409。
- **幂等写入**：`ON CONFLICT DO NOTHING/UPDATE` + 幂等键，处理重试与重复投递。

## 八、SQL 注入与权限

- **禁字符串拼 SQL**：参数化查询 / sqlc；动态排序字段用白名单映射，不拼接用户输入。
- **最小权限**：应用账号只拿需要的表权限；迁移账号与应用账号分离（项目支持时）。
- **工作区/租户隔离**：查询必须带 `workspace_id` / `tenant_id`，从认证上下文取，不信任请求体。
- **敏感列**：加密/脱敏按项目安全规范；日志不打印完整 SQL 参数中的敏感值。

## 九、迁移

- **项目 runner 优先**：有 `cmd/migrate` / goose / golang-migrate / atlas 就按项目，不新增第二套。
- **前向优先**：生产迁移以 up 为主；down 必须真实可回滚，不能是空文件。
- **expand-contract**：破坏性变更分三步——加新列/新表 → 双写/回填 → 切读 → 删旧。大表禁止直接改类型/加 NOT NULL。
- **并发索引**：PostgreSQL 大表用 `CREATE INDEX CONCURRENTLY`，单独成文件、不在事务里；失败留下 INVALID 索引要能在重试前清理。
- **无锁 DDL**：加列带默认值在 PG 11+ 安全；改默认值/改类型仍要评估锁。
- **迁移测试**：改迁移跑项目迁移测试（如 `go test ./cmd/migrate ./internal/migrations`）；新迁移编号取当前最大 +1。

> sqlc/pgx 模板见 [`references/sqlc-pgx.md`](references/sqlc-pgx.md)；迁移检查表见 [`references/migrations.md`](references/migrations.md)——写数据层或改迁移时读。

## 十、产出前自查

- [ ] 查询走 sqlc 或参数化，无字符串拼 SQL。
- [ ] 事务在 service 层，`defer Rollback` 完整，事务内无外部 IO。
- [ ] `rows` / `tx` / `pool` 正确关闭，`rows.Err()` 检查。
- [ ] 列表批量取关联数据，无循环单查。
- [ ] 分页有上限，排序字段白名单。
- [ ] 工作区/租户过滤从认证上下文取。
- [ ] 迁移可回滚，大表索引用并发建，破坏性变更走 expand-contract。
- [ ] 生成代码零漂移。
