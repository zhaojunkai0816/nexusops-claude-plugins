# mysql

MySQL MCP 接入插件——**MCP 型，零 skill 零 hook**，整个插件就是一份插件级 `.mcp.json`（同 devops Docker MCP / yuque MCP 模式）：启用插件即在 Claude Code 会话注册 MySQL MCP server，AI 助手可直接列表/读数/执行 SQL。

- 上游：社区开源 [designcomputer/mysql_mcp_server](https://github.com/designcomputer/mysql_mcp_server)（MIT），PyPI 包 [`mysql-mcp-server`](https://pypi.org/project/mysql-mcp-server/)（收录时 0.4.4，Python ≥ 3.11），`uvx mysql_mcp_server` 免安装（**需本机有 [uv](https://docs.astral.sh/uv/)**，devops 插件 Docker MCP 同依赖）。
- 仓库本身不自研内容，**不设 upstream.json**（无 skill 收录）。

## 配置（1.1.0 起走官方 userConfig，连接信息不进插件仓库）

`.mcp.json` env 块用 `${user_config.MYSQL_*}` 官方替换引用，**host/port/database 有内置默认**；在 `/plugin`（或 `/config`）面板的插件配置里按需填：

| 配置项 | 必填 | 说明 |
| --- | --- | --- |
| `MySQL 用户名` | **是**（实际使用时） | 唯一必填项，缺了 server 启动报 `MYSQL_USER is required` |
| `MySQL 密码`（sensitive，进安全存储） | 否 | 空串=无密码（源码允许） |
| `默认数据库` | 否 | 不配 = 多库模式（list 列全库，SQL 用 库名.表名 跨库查） |
| `MySQL Host` / `MySQL Port` | 否 | 默认 localhost / 3306 |

高级项（SSL/超时/字符集/SSH 隧道/SSE 传输）源码全支持，见上游 README——需要时在 shell profile `export` 对应 `MYSQL_*` 变量，env 块未列出的变量经进程环境透传同样生效。改完**重启 Claude Code**。

> **存量迁移（1.0 用户）**：旧版走 `~/.claude/.env` 的 `MYSQL_*`——1.1.0 起五个基本项已切 `${user_config.*}`，**旧 .env 条目不再生效**，需在配置面板重填一次（一次性；高级项仍走进程环境透传不受影响）。

### ⚠️ 为什么必须走 env 块：项目 `.env` 不生效

上游 README 明确警告：**Claude Code / Claude Desktop 从自己的工作目录启动 server，项目目录的 `.env` 不会被找到**（`python-dotenv` 读的是进程 CWD），会报 `Missing required database configuration`。凭据要么进 MCP 配置的 env 块（本插件 env 块用 `${user_config.*}` 官方引用，真实值只存插件配置/安全存储），要么用进程环境透传——本仓库规矩选前者，token/密码不落任何项目文件。

### 空值行为（源码核实，0.4.4）

`MYSQL_DATABASE` 留空 = 未设置 = 多库模式；`MYSQL_PASSWORD` 空串 = 无密码；`MYSQL_USER` 留空时 server 启动报 `MYSQL_USER is required`——这是唯一必填项。

## MCP 提供的能力

| 能力 | 说明 |
| --- | --- |
| 表资源（resources） | 列出可用表；多库模式列全部用户库（系统库过滤） |
| `execute_sql` | 执行单条 SQL：SELECT / SHOW / DESCRIBE + DML（INSERT/UPDATE/DELETE，带 destructive 提示）；多语句不支持 |
| `get_schema_info` | 表结构元数据（列/类型/可空/默认值/注释），支持 库名.表名 |

**安全建议**：给 agent 用**只读账号**（仅 SELECT 权限）——上游不做语句白名单，DML 直接放行；写操作走受控流程（db 插件的迁移方法论）而不是让 agent 裸写库。

## 官方信息

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/designcomputer/mysql_mcp_server>（MIT © 2024 Dana K. Williams） |
| PyPI | [mysql-mcp-server](https://pypi.org/project/mysql-mcp-server/)（收录时 0.4.4，2026-10 核对） |
| 环境 | Python ≥ 3.11 + uv（uvx 拉取运行） |

## 分工

- **本插件**：MySQL 查询通道（agent 运行时看表/查数/核对数据）。
- **db 插件**：库表设计与零停机迁移**方法论**（选型矩阵/Expand-Contract/回滚脚本）——设计迁移方案归它，连库执行核查走本插件。
- Java 项目联调：java 插件 MyBatis 规范 + 本插件查表验证，互不重叠。
