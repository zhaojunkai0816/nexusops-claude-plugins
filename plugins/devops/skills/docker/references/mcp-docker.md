# Docker MCP 服务器配置与选型

> 触发条件：给 agent 接 Docker 的 MCP 工具、写 `mcpServers` 配置、选 Docker MCP server、远程操作 Docker daemon。
> 插件已随附插件级 `.mcp.json`（注册 `mcp-server-docker`，插件启用即加载，工具以 `mcp__docker__` 前缀出现）；本文件是选型依据与手动配置写法。

## 一、候选选型

| | `mcp-server-docker`（ckreiling，**本插件主配**） | `docker-mcp`（QuantGeekDev，轻量替代） |
| --- | --- | --- |
| 启动 | `uvx mcp-server-docker` | `uvx docker-mcp` |
| 工具面 | 18 个：容器（list/create/run/recreate/start/stop/remove/logs）+ 镜像（list/pull/push/build/remove）+ 网络（list/create/remove）+ 卷（list/create/remove） | 4 个：create-container / deploy-compose / get-logs / list-containers |
| 短板 | 不支持 `--privileged`/`--cap-add` 等敏感参数 | 无卷/网络管理，无 healthcheck/restart/资源限额 |
| 适用 | 完整覆盖本插件编排场景（镜像/compose/卷/网络） | 只需起容器/部署 compose/看日志的轻量场景 |

选型判据：工具面要盖住 compose/卷/网络就选 `mcp-server-docker`；两项目都是外部 PyPI 依赖，配置引用不 vendor 源码，license 不传染。

## 二、配置写法

插件级（本插件已随附，`.mcp.json` 放插件根目录，与 yuque-personal 同形态）：

```json
{
  "mcpServers": {
    "docker": {
      "command": "uvx",
      "args": ["mcp-server-docker"],
      "env": {}
    }
  }
}
```

手动加进宿主配置（Claude Desktop：macOS `~/Library/Application Support/Claude/claude_desktop_config.json` / Windows `%APPDATA%\Claude\claude_desktop_config.json`）时 server 名可自取。

**远程 daemon**：`env` 加 `"DOCKER_HOST": "ssh://user@host.example.com"`，走 SSH 免暴露 TCP 端口。

## 三、前提与边界

- **前提**：`uv`（提供 `uvx`）+ 可用 Docker daemon（本地 socket 或 DOCKER_HOST）。uv 缺失则服务器拉起失败，删掉 `.mcp.json` 退回纯 docker CLI 即可，规范与模板不受影响。
- **安全**：MCP 工具链路里不过密钥（与 deploy skill「密钥不落仓库」同一条纪律）；`--privileged`/`--cap-add` 类敏感参数 server 不支持，需要时退回 CLI；远程 SSH 凭据走 ssh-agent 不进 env 明文。
- **与 CLI 的关系**：MCP 是交互式操作的结构化工具面（list/build/logs 免手拼命令）；compose 文件本身怎么写、部署脚本怎么组织仍看 [`compose/compose.md`](compose/compose.md) 与 `devops:deploy`，MCP 不替代规范，`deploy-compose` 部署的 yml 同样要过本 skill 的红线。
