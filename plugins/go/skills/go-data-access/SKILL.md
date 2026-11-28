---
name: go-data-access
description: "Go 数据访问纪律：sqlc 生成工作流、pgx 连接与事务边界、查询与迁移团队裁定。当用户要「写 Go 数据层、sqlc 怎么用、pgx 事务、Go 迁移、并发建索引、Go 乐观锁、Go 软删除」或提到 Go 数据库访问时使用。"
user-invocable: false
paths:
  - "**/sqlc.yaml"
  - "**/migrations/**"
  - "**/store/**"
  - "**/repo/**"
  - "**/db/**"
---

# go-data-access —— Go 数据访问纪律

数据库设计与零停机方案归 `db:db-design-migration`。

## 一、先确认项目形态

```bash
test -f sqlc.yaml && sed -n '1,60p' sqlc.yaml
ls internal/store internal/repo pkg/db 2>/dev/null
grep -n "pgxpool.New\|sql.Open\|gorm.Open" -r internal cmd | head
```

- 基线组合 sqlc + pgx。
- 项目已用 database/sql 或 GORM / ent 则跟随，不混用两套 ORM。
- 确认迁移 runner 是哪套（`cmd/migrate`、goose、golang-migrate、atlas）。

## 二、sqlc 工作流

1. 在 `pkg/db/queries/*.sql` 写查询，加 `-- name: ListIssues :many` 注释。
2. `sqlc.yaml` 的 `schema` 指向迁移目录，`sql_package` 用 `pgx/v5`。
3. 跑 `sqlc generate`（版本 pin，如 `go run github.com/sqlc-dev/sqlc/cmd/sqlc@vX.Y.Z generate`）。
4. 生成目录 `pkg/db/generated/` 禁手改，只由生成器写。
5. CI 用 `git diff --exit-code` 拦生成漂移。
6. 改表结构先改迁移，再改查询，再生成，顺序反了生成失败。

- 查询命名按动词：`GetIssue` / `ListIssues` / `CreateIssue` / `UpdateIssueStatus`。
- 返回类型用生成 struct，不手写 row 扫描。
- 复杂查询（动态过滤/聚合）sqlc 表达不了时，用 `db.QueryContext` 手写，仍走 pgx。

## 三、事务边界

- 事务在 service 层开，一个业务用例一个事务。
- handler 不开事务，store 不自行嵌套。
- `defer tx.Rollback()`，成功后 `Commit`。
- 提交后的 `Rollback` 返回 `pgx.ErrTxClosed`，可忽略。
- 事务内用 `q.WithTx(tx)`，不混用 pool 查询。
- 多表原子写放同一事务，不靠「先写再补偿」糊。
- 事务内禁 HTTP/RPC/文件 IO。
- 外部数据先取好再开事务。
- 隔离级别默认 read committed。
- 防丢失更新用乐观锁或 `SELECT ... FOR UPDATE`，写清理由。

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

- 池大小按部署定：`MaxConns` × 副本数 ≤ 数据库连接上限，不每请求建池。
- 启动探活 `pool.Ping(ctx)`，失败不启动或 readiness 不就绪。
- 进程退出 `pool.Close()`，与优雅停机一起收口。
- 查询用 `ctx` 带超时，不靠数据库默认 statement timeout 兜底。

## 五、查询纪律

- 关联数据用 join 或 `WHERE id = ANY($1)` 批量查，不在循环单查（N+1）。
- 分页优先游标：`(created_at, id) < ($1, $2) ORDER BY ... LIMIT $3`。
- offset 分页只用于小数据。
- 批量写用 `CopyFrom` 或多值 `INSERT`，禁循环单插。
- 只取需要的列，宽表不 `SELECT *`。
- 查询条件与排序字段要有索引。
- 新索引走并发建，见迁移节。
- sqlc 的 NULL 生成 `pgtype.*` 或指针。
- `pgtype` 不泄漏到 API，service 层转领域类型。

## 六、JSON / 特殊类型

- JSON 列用 `json.RawMessage` 或生成的自定义类型。
- 禁在 SQL 里拼 JSON 字符串。
- 数组与枚举用数据库原生类型或明确编码。
- 禁逗号分隔字符串模拟数组。
- 时间统一 `timestamptz` + UTC，跨时区业务不用 `timestamp`。
- 金额用 `numeric` 或最小货币单位整数。
- 禁 float 存金额。

## 七、并发控制

- 乐观锁表带 `version` 列。
- 更新 `WHERE id=$1 AND version=$2`，影响行数 0 即冲突返回 409。
- 软删除用 `deleted_at` 或 `deleted` 标记，所有查询默认过滤。
- 唯一索引包含删除维度，或用部分索引。
- 防重靠数据库唯一约束，不只靠应用层先查再插。
- 唯一冲突错误映射 409。
- 幂等写入用 `ON CONFLICT DO NOTHING/UPDATE` + 幂等键，覆盖重试与重复投递。

## 八、SQL 注入与权限

- 禁字符串拼 SQL，一律参数化查询或 sqlc。
- 动态排序字段用白名单映射，不拼用户输入。
- 应用账号只拿需要的表权限。
- 迁移账号与应用账号分离（项目支持时）。
- 查询必须带 `workspace_id` / `tenant_id` 过滤。
- 过滤值从认证上下文取，不信任请求体。
- 敏感列加密脱敏按项目安全规范。
- 日志不打印 SQL 参数中的敏感值。

## 九、迁移

- 用第一节确认的项目 runner，不新增第二套。
- 生产迁移前向优先，以 up 为主。
- down 必须真实可回滚，禁空文件。
- 破坏性变更走 expand-contract：加新列/新表 → 双写/回填 → 切读 → 删旧。
- 大表禁直接改类型或加 NOT NULL。
- PostgreSQL 大表用 `CREATE INDEX CONCURRENTLY`，单独成文件、不在事务。
- 失败留下的 INVALID 索引，重试前先清理。
- PG 11+ 加列带默认值安全，改默认值与改类型仍要评估锁。
- 改迁移跑项目迁移测试（如 `go test ./cmd/migrate ./internal/migrations`）。
- 新迁移编号取当前最大 +1。

> sqlc/pgx 模板见 [`references/sqlc-pgx.md`](references/sqlc-pgx.md)，迁移检查表见 [`references/migrations.md`](references/migrations.md)，写数据层或改迁移时读。

## 十、产出前自查

- [ ] 查询走 sqlc 或参数化，无字符串拼 SQL。
- [ ] 事务在 service 层，`defer Rollback` 完整，事务内无外部 IO。
- [ ] `rows` / `tx` / `pool` 正确关闭，`rows.Err()` 检查。
- [ ] 列表批量取关联数据，无循环单查。
- [ ] 分页有上限，排序字段白名单。
- [ ] 工作区/租户过滤从认证上下文取。
- [ ] 迁移可回滚，大表索引用并发建，破坏性变更走 expand-contract。
- [ ] 生成代码零漂移。
