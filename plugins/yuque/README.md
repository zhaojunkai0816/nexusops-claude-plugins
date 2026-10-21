# yuque

语雀官方 MCP 接入插件——**MCP 型，零 skill 零 hook**，整个插件就是一份插件级 `.mcp.json`（同 devops 插件 Docker MCP 模式）：启用插件即在 Claude Code 会话注册语雀 MCP server，知识库/文档/小记/TOC/全文检索直达 AI 助手。

- 上游：语雀官方 [yuque/yuque-mcp-server](https://github.com/yuque/yuque-mcp-server)（MIT），npm 包 [`yuque-mcp`](https://www.npmjs.com/package/yuque-mcp)，`npx -y` 免全局安装。
- 仓库本身不自研内容，**不设 upstream.json**（无 skill 收录，devops 插件 .mcp.json 同例）。

## 配置（两步，token 不进插件仓库）

1. **签发 token**：语雀 [开发者设置](https://www.yuque.com/settings/tokens) 创建 personal access token。
2. **`/plugin` 配置面板填入**（1.1.0 起走官方 userConfig）：插件配置项「语雀 Personal Token」（sensitive——值进系统安全存储，不落任何明文文件），或 `/config` 面板同一入口。填完**重启 Claude Code**。

原理：`.mcp.json` env 里是 `${user_config.YUQUE_PERSONAL_TOKEN}` 官方替换引用，值由 Claude Code 从插件配置（安全存储）注入 MCP server。

> **存量迁移（0.x/1.0 用户）**：旧版走 `~/.claude/.env` 的 `YUQUE_PERSONAL_TOKEN`——1.1.0 起 env 引用已切 `${user_config.*}`，**旧 .env 条目不再生效**，需在配置面板重填一次（一次性）。

### ⚠️ 环境变量名：`YUQUE_PERSONAL_TOKEN`（不是 YUQUE_TOKEN）

服务端只认 `YUQUE_PERSONAL_TOKEN` 环境变量（已核源码 `dist/index.js:5`）——userConfig 的 key 即按此命名，注入后即同名环境变量，天然对上。自签发 CLI（`npx yuque-mcp install --token=...`）会把 token 明文写进各客户端配置文件，本插件不采用。

自建语雀（私有化部署）可另设 `YUQUE_BASE_URL` 指向自建 API 地址（shell profile `export` 进程环境透传，源码支持，默认官方云）。

## 官方信息

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/yuque/yuque-mcp-server>（语雀官方 org） |
| npm 包 | [@yuque-mcp](https://www.npmjs.com/package/yuque-mcp)（收录时 1.0.0） |
| 协议 | MIT |
| token 签发 | <https://www.yuque.com/settings/tokens> |
| API 文档 | <https://www.yuque.com/yuque/developer/api> |
| 生态站 | <https://yuque.github.io/yuque-ecosystem/> |

## 分工

- **本插件**：语雀 MCP 通道（读写字库/文档/小记/TOC/检索的工具集）。
- **yuque-personal 插件**（独立 marketplace）：个人知识流水 skill（日报捕捉/摘要/风格提取/过时检测）。
- 历史 `yuque-kb` 插件从未入库（本地缓存残留），若仍启用建议停用，统一走本插件的官方 MCP，避免双份语雀工具。
