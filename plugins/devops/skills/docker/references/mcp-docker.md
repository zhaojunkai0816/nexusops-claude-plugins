# Docker MCP 服务器配置（mcp-server-docker）

> 触发条件：给 agent 接 Docker 的 MCP 工具、写 `mcpServers` 配置、远程操作 Docker daemon。
> 插件已随附插件级 `.mcp.json`（注册 `mcp-server-docker`，插件启用即加载，工具以 `mcp__docker__` 前缀出现）；本文件是工具面说明与手动配置写法。

## 一、工具面（18 个，ckreiling/mcp-server-docker）

- 容器：`list_containers` / `create_container` / `run_container` / `recreate_container` / `start_container` / `stop_container` / `remove_container` / `fetch_container_logs`
- 镜像：`list_images` / `pull_image` / `push_image` / `build_image` / `remove_image`
- 网络：`list_networks` / `create_network` / `remove_network`
- 卷：`list_volumes` / `create_volume` / `remove_volume`

工具面覆盖本插件编排场景（镜像/compose/卷/网络）全流程。外部 PyPI 依赖，配置引用不 vendor 源码（GPL-3.0 无传染）。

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
- **与 CLI 的关系**：MCP 是交互式操作的结构化工具面（list/build/logs 免手拼命令）；compose 文件本身怎么写、部署脚本怎么组织仍看 [`compose/compose.md`](compose/compose.md) 与 `devops:deploy`，MCP 不替代规范，MCP 部署的 compose yml 同样要过本 skill 的红线。
