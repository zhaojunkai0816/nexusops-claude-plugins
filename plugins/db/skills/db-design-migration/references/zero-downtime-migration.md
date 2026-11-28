# 零停机迁移详解

> db-design-migration SKILL.md 三的展开。示例以 PostgreSQL 为主，MySQL 差异逐处注明。
> 适用边界：本参考纪律适用于「**有迁移工具 / 有存量数据**」的演进场景——全新空库初建不适用（一个 DDL 文件直接建库，不预铺版本化迁移体系，见 [schema-deliverables.md](schema-deliverables.md)）。

## 铁律：Expand-Contract 两版上线

```
版本 N（Expand，向后兼容）        版本 N+1（Contract，破坏性）
├─ 加可空列/带默认值列             ├─ 确认旧代码全下线
├─ 加表/加索引（并发建）           ├─ 删旧列/收紧 NOT NULL/删旧表
├─ 双写开始（如换表）              └─ 停双写/删触发器
└─ 新旧代码都能跑
```

**为什么**：一次发版里「改列 + 新代码」同时上，滚动发布期间旧实例还在跑——旧代码写不进新约束、新代码读不到旧列，必挂。破坏性操作（DROP COLUMN / SET NOT NULL / 改类型）只能在「没有代码再用旧形态」之后。

### 典型三阶段（加派生列例）

```sql
-- Phase 1 EXPAND（随版本 N 上线，秒级）
ALTER TABLE users ADD COLUMN email_verified BOOLEAN;
CREATE INDEX CONCURRENTLY idx_users_email_verified ON users(email_verified);  -- 不锁写

-- Phase 2 分批回填（上线后慢慢跑，行锁短持有）
DO $$
DECLARE batch INT := 10000; n INT;
BEGIN
  LOOP
    UPDATE users SET email_verified = (email_token IS NOT NULL)
    WHERE id IN (SELECT id FROM users WHERE email_verified IS NULL LIMIT batch);
    GET DIAGNOSTICS n = ROW_COUNT;
    EXIT WHEN n = 0;
    COMMIT;                       -- 每批一提交
    PERFORM pg_sleep(0.1);        -- 让出资源
  END LOOP;
END $$;

-- Phase 3 CONTRACT（版本 N+1，旧代码全下线后）
ALTER TABLE users DROP COLUMN email_token;
```

> MySQL：无 `CREATE INDEX CONCURRENTLY`，用 `ALTER TABLE ... ADD INDEX, ALGORITHM=INPLACE, LOCK=NONE`（online DDL，5.7+ 大多支持）；大表或 INPLACE 不支持的操作用 gh-ost/pt-osc（影子表+binlog 回放）。

## 安全加 NOT NULL 列（三步走）

直接 `SET NOT NULL` 要全表扫描验证现有行，且老代码可能还在写 NULL：

```sql
-- 1. 加可空列（版本 N）
ALTER TABLE t ADD COLUMN c VARCHAR(100);
-- 2. 分批回填（同上）
-- 3. 加约束（PG 12+：NOT VALID 秒级，VALIDATE 可并发扫）
ALTER TABLE t ADD CONSTRAINT chk_c NOT VALID CHECK (c IS NOT NULL);
ALTER TABLE t VALIDATE CONSTRAINT chk_c;
-- 4. 版本 N+1（无代码写 NULL 后）再正式 SET NOT NULL
```

> MySQL 无 NOT VALID 分离——online DDL 的 `MODIFY ... NOT NULL` 8.0 支持 INPLACE；大表建议用默认值 + 应用层校验先行，NOT NULL 延后。

## Blue-Green 双写换表（改类型/改主键/大重构）

列类型改不了在线（`MODIFY TYPE` 常要重写全表），换新表：

```sql
-- 1. 建 v2 表（含约束与索引）
CREATE TABLE v2_orders (...新结构..., CHECK (total_amount >= 0));

-- 2. 触发器双写（旧表为主写）
CREATE FUNCTION sync_orders() RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO v2_orders (...) VALUES (NEW...)
  ON CONFLICT (id) DO UPDATE SET ...;
  RETURN NEW;
END $$ LANGUAGE plpgsql;
CREATE TRIGGER trg AFTER INSERT OR UPDATE ON orders
  FOR EACH ROW EXECUTE FUNCTION sync_orders();

-- 3. 分批回填历史（ON CONFLICT DO NOTHING，与触发器幂等共存）
-- 4. 核对（行数 + 抽样 checksum）
-- 5. 切读（应用配置切到 v2）→ 观察 → 切写 → 版本 N+1 删旧表与触发器
```

要点：切读切写**分两步**、各留观察期；核对不过绝不切；回滚 = 配置切回旧表（旧表此时仍是主写或可一键追平）。

## 迁移配套（每次必须带）

### 前置校验（不过不上）

```sql
-- 必填列有无 NULL
SELECT COUNT(*) FROM users WHERE email IS NULL;
-- 唯一性预检（加唯一约束前）
SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;
```

### 后置核对

- 行数比对（含 v2 双写核对：`SELECT COUNT(*) FROM a FULL JOIN b USING(id) WHERE a.id IS NULL OR b.id IS NULL`）。
- 抽样字段比对 / 聚合 checksum（`SUM(hashtext(...))` 类）。
- 应用冒烟：主读写路径 + 报表各跑一遍。

### 回滚脚本

```bash
# !/bin/bash
set -e
V=$1; DB=$2
# 校验当前版本（防回错版本）
[ "$(psql -d $DB -t -A -c "SELECT version FROM schema_migrations ORDER BY applied_at DESC LIMIT 1")" = "$V" ] || exit 1
pg_dump -d $DB -f "pre_rollback_${V}.sql"        # 回滚前先备份
psql -d $DB -f "migrations/${V}.down.sql"
psql -d $DB -c "DELETE FROM schema_migrations WHERE version='$V';"
```

> 回滚只能回 **Contract 类**（加错列/索引，drop 回去）；**回填/双写改数据**的迁移回滚 = 从备份恢复——所以备份先行、回填可重跑（幂等）、双写期不删旧。

## 大表操作速查

| 操作 | PG | MySQL |
| --- | --- | --- |
| 加普通列/默认值列 | 快（元数据） | 8.0 快（instant） |
| 加索引 | `CONCURRENTLY` | `INPLACE, LOCK=NONE` 或 gh-ost |
| 改列类型 | 多数要重写表 → 换表双写 | 同左，gh-ost |
| 加 NOT NULL | 回填 + CHECK NOT VALID 三步 | 回填 + online MODIFY |
| 大批量回填 | 分批 UPDATE + sleep | 同左，注意 binlog 放大 |
| 删列 | 元数据级，但等旧代码下线 | 同左 |
