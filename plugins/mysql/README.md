# mysql

MySQL 查询通道——**skill，零常驻进程**。agent 直接用本机 `mysql`/`mariadb` 客户端查表结构、元数据与数据；不注册 MCP server，也不写包装脚本。

## 能力

skill 教 agent 用标准客户端命令：

| 能力 | 命令 |
| --- | --- |
| 连通性 | `mysql -e "SELECT 1"` |
| 库 / 表 | `SHOW DATABASES` · `SHOW TABLES` |
| 表结构元数据 | `SHOW CREATE TABLE <db.table>` |
| 只读查询 | `SELECT ... LIMIT N` |
| 远程 | `mysql -h <host> -P <port> -u <user> -e "..."` |

用法与纪律见 [skills/mysql-query/SKILL.md](skills/mysql-query/SKILL.md)。

## 前置检查

```bash
command -v mysql || command -v mariadb || echo "缺少 MySQL client"
```

没装先装 MySQL 客户端（`brew install mysql-client` / `apt install default-mysql-client`），不静默跳过。

## 配置（机器私有，只用一个文件）

项目根 `project.local.yaml`（KEY=value，gitignore）是唯一配置文件：`MYSQL_HOST` / `MYSQL_PORT` / `MYSQL_USER` / `MYSQL_PASSWORD` / `MYSQL_DATABASE`；执行前 `source project.local.yaml`。

密码经 `MYSQL_PWD` 传给客户端，**不进命令行、不进项目文件、不进插件仓库**。不需要 `~/.my.cnf`；高级项（SSL/超时/字符集）也写进 `project.local.yaml` 或 mysql 命令参数。

## 安全建议

给 agent 用**只读账号**（仅 SELECT 权限）。写操作走受控流程（`db:db-design-migration` 的迁移方法论），不要让 agent 裸写库。

## 官方信息

| 项 | 值 |
| --- | --- |
| 客户端 | MySQL client / MariaDB client（`mysql` 或 `mariadb`） |
| 生态参考 | <https://dev.mysql.com/doc/refman/8.0/en/mysql.html> |
| 配置 | 项目根 `project.local.yaml`（唯一配置文件，gitignore） |

## 分工

- **本插件**：MySQL 查询通道（agent 运行时看表/查数/核对数据）。
- **db 插件**：库表设计与零停机迁移**方法论**（选型矩阵/Expand-Contract/回滚脚本）——设计迁移方案归它，连库执行核查走本插件。
- Java 项目联调：`java` 插件 MyBatis 规范 + 本插件查表验证，互不重叠。
