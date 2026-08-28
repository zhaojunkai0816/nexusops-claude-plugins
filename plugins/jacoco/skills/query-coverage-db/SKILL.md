---
name: query-coverage-db
description: 直接查覆盖率 SQLite 库。绕过 CLI 命令，用 SQL 或数据库管理软件查 coverage.db，灵活查询历史构建、失配类、未覆盖行、按包/模块聚合等 CLI 没覆盖的查询。当用户说"查数据库""看库""SQL 查覆盖率""用 DBeaver/Navicat 看""库文件在哪""数据库连接信息"时使用。
---

# Query Coverage DB

覆盖率存的是 SQLite 单文件库（`coverage.db`），可直接用 SQL 或数据库管理软件查，灵活度高于 CLI 命令。

## 库文件位置

- 默认：项目根 `coverage.db`（store 命令不指定 `--db` 时）
- 自定义：store/show/history/diff 的 `--db <路径>` 指定的位置
- 找所有库：`find . -name "coverage.db"`

## 连接信息（给数据库管理软件）

| 项 | 值 |
|----|-----|
| 类型 | SQLite |
| 文件路径 | `<库路径>/coverage.db` |
| 用户名/密码/主机/端口 | **全部留空**（SQLite 无认证） |
| JDBC URL | `jdbc:sqlite:<库路径>/coverage.db` |

**软件推荐**：DB Browser for SQLite（`brew install --cask db-browser-for-sqlite`）/ DBeaver / TablePlus / 命令行 `sqlite3`（macOS 自带）。

## 库结构（5 张表）

```sql
build          (id, build_label, stored_at, classes, mismatch, lines_covered, lines_missed)  -- 构建记录
class_coverage (build_id, class_name, class_id, no_match, total_lines, lines_covered_count, lines_missed_count, line_rate)  -- 类级覆盖率
line_coverage  (build_id, class_name, line_nr, covered)  -- 行级覆盖(0/1)
metadata       (key, value)  -- schema_version 等
sqlite_sequence -- 系统表，忽略
```

## 常用 SQL

```sql
-- 所有构建（时间转人读）
SELECT build_label, datetime(stored_at/1000,'unixepoch','localtime') stored, classes, mismatch, lines_covered, lines_missed FROM build;

-- 覆盖率最低的 20 个类（最该补测试）——把 <build_id> 换成 build.id
SELECT class_name, line_rate, lines_missed_count, no_match FROM class_coverage WHERE build_id=<id> ORDER BY line_rate LIMIT 20;

-- 失配类（覆盖率不可信的，35 个）
SELECT class_name FROM class_coverage WHERE build_id=<id> AND no_match=1;

-- 某类哪些行没覆盖
SELECT line_nr FROM line_coverage WHERE build_id=<id> AND class_name='<类名>' AND covered=0 ORDER BY line_nr;

-- 按包聚合覆盖率（CLI 暂不支持，SQL 灵活）
SELECT substr(class_name,1,40) pkg, AVG(line_rate) avg_rate, COUNT(*) classes
FROM class_coverage WHERE build_id=<id> GROUP BY substr(class_name,1,40) ORDER BY avg_rate;

-- 历次构建覆盖率趋势
SELECT build_label, 1.0*lines_covered/(lines_covered+lines_missed) rate FROM build ORDER BY stored_at;
```

## 命令行快速看

```bash
sqlite3 coverage.db
.headers on
.mode column
SELECT build_label, classes, mismatch FROM build;
SELECT class_name, line_rate FROM class_coverage WHERE no_match=1 LIMIT 5;
.quit
```

## CLI vs 直接 SQL

| 场景 | 用什么 |
|------|--------|
| 存/看历史/单构建明细/对比 | CLI 命令（store/history/show/diff） |
| 按包/模块聚合、自定义查询、趋势统计 | 直接 SQL |
| 给 AI 分析（结构化） | CLI `--format json` |
| 人浏览数据 | DB Browser for SQLite / sqlite3 |

## Tips

- 库是单文件，可复制/备份/邮件传，无服务器依赖。
- `stored_at` 是毫秒时间戳，SQL 转人读用 `datetime(stored_at/1000,'unixepoch','localtime')`。
- `no_match=1` 的类覆盖率不可信，分析时排除或单独看。
- 想给团队共享：库文件提交进 git（不大，几 MB）或放共享盘。

## 何时用

- CLI 命令满足不了的查询（聚合/趋势/自定义过滤）
- 用图形软件浏览数据
- 给不熟命令行的同事看覆盖率
- 跨构建统计（CLI 只做两两 diff，多构建统计用 SQL）
