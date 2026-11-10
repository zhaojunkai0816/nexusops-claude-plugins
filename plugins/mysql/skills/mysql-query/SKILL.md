---
name: mysql-query
description: MySQL 查询通道（直接用 mysql 客户端）——查表结构/元数据/数据、执行只读 SQL。当用户要「查 MySQL 表结构 / 看数据库表 / 连库核对数据 / 查 schema / 执行 SQL / MySQL 里有什么表 / 这个字段什么意思 / 对一下库里的数据」时使用。不要用于：库表设计与零停机迁移方法论（用 db:db-method）、源码里的 ORM/SQL 写法审查（用 java:java-coding-style 或 python:python-coding-method）。
allowed-tools: Bash
---

# mysql-query —— MySQL 查询通道

直接调本机 `mysql`（或 `mariadb`）客户端，**不写包装脚本**——标准命令 AI 直接会用。

## 前置检查（先做）

```bash
command -v mysql || command -v mariadb || echo "缺少 MySQL client，按 PREREQUISITES.md §6 安装"
```

没装就先把安装指引给用户（macOS `brew install mysql-client`；Debian/Ubuntu `apt install default-mysql-client`），不要静默跳过或伪造结果。

## 配置（机器私有，只用一个文件）

项目根 `project.local`（KEY=value，gitignore）是唯一的机器私有配置文件：

```bash
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=<账号>
MYSQL_PASSWORD=<密码>
MYSQL_DATABASE=<默认库，可选>
```

执行前 `source project.local`（或 `set -a; . ./project.local; set +a`）。密码经 `MYSQL_PWD` 环境变量传给客户端，**不进命令行参数、不进项目文件、不进插件仓库**。不再使用 `~/.my.cnf` 等第二个配置文件。

远程库把 `MYSQL_HOST` 指向远端；需要 SSH 隧道时先建隧道再指向本地转发端口。

## 常用命令

```bash
# 连通性
mysql --default-character-set=utf8mb4 -e "SELECT 1"

# 库 / 表
mysql --default-character-set=utf8mb4 -e "SHOW DATABASES"
mysql --default-character-set=utf8mb4 -e "SHOW TABLES"

# 表结构
mysql --default-character-set=utf8mb4 -e "SHOW CREATE TABLE db.table"

# 只读查询（先 LIMIT）
mysql --default-character-set=utf8mb4 -e "SELECT id, name FROM user LIMIT 20"
mysql --default-character-set=utf8mb4 -e "SELECT COUNT(*) FROM orders WHERE status = 'PAID'"

# 远程
mysql -h "$MYSQL_HOST" -P "${MYSQL_PORT:-3306}" -u "$MYSQL_USER" \
  --default-character-set=utf8mb4 -e "SELECT ..."
```

## 使用纪律

- **先只读**：默认用只读账号；写操作（INSERT/UPDATE/DELETE/DDL）走 `db:db-method` 的受控流程，不让 agent 裸写库。
- **大表加 LIMIT**：探索数据先 `LIMIT`，确认口径后再聚合。
- **跨库**：多库模式下 SQL 用 `库名.表名`；先 `SHOW DATABASES`。
- **结果如实报告**：连接失败/权限不足/库不存在，原样报 stderr 并给排查方向（host/port/账号/网络），不要猜数据。
- **不做迁移**：DDL/数据修复的方法论归 `db:db-method`。
