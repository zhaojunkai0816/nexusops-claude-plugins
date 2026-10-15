# yuque

语雀官方 MCP 接入插件——**MCP 型，零 skill 零 hook**，整个插件就是一份插件级 `.mcp.json`（同 devops 插件 Docker MCP 模式）：启用插件即在 Claude Code 会话注册语雀 MCP server，知识库/文档/小记/TOC/全文检索直达 AI 助手。

- 上游：语雀官方 [yuque/yuque-mcp-server](https://github.com/yuque/yuque-mcp-server)（MIT），npm 包 [`yuque-mcp`](https://www.npmjs.com/package/yuque-mcp)，`npx -y` 免全局安装。
- 仓库本身不自研内容，**不设 upstream.json**（无 skill 收录，devops 插件 .mcp.json 同例）。

## 配置（三步，token 不进插件仓库）

1. **签发 token**：语雀 [开发者设置](https://www.yuque.com/settings/tokens) 创建 personal access token。
2. **写入全局凭据**（二选一，禁写进本插件目录）：
   - `~/.claude/.env` 加一行：`YUQUE_PERSONAL_TOKEN=<你的token>`（Claude Code 启动时自动加载）；
   - 或 shell profile `export YUQUE_PERSONAL_TOKEN=<你的token>`。
3. **重启 Claude Code**（装插件 + 环境变量都需重启生效）。

原理：`.mcp.json` 里写的是 `${YUQUE_PERSONAL_TOKEN}` 展开引用，Claude Code 从进程环境取值注入，真实 token 只存在于用户全局目录（本仓库 rule「配置与凭据分离」）。

### ⚠️ 环境变量名：`YUQUE_PERSONAL_TOKEN`（不是 YUQUE_TOKEN）

网上流传的配置片段常写 `YUQUE_TOKEN`——**无效**，服务端会报 `Error: YUQUE_PERSONAL_TOKEN environment variable or --token argument is required`。已核源码（`dist/index.js:5`）：只认 `YUQUE_PERSONAL_TOKEN` 环境变量，或 `--token=` 启动参数。自签发 CLI（`npx yuque-mcp install --token=...`）会把 token 明文写进各客户端配置文件，本插件不采用——token 落 `~/.claude/.env` 更干净。

自建语雀（私有化部署）可另设 `YUQUE_BASE_URL` 指向自建 API 地址（源码支持，默认官方云）。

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
