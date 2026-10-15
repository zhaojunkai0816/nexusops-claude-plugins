# Ant Design MCP Server 配置指南

> 本文收录官方 MCP 配置信息（2026-10-15 核对）。官方真相源：
>
> - MCP 文档：<https://ant-design.antgroup.com/docs/react/mcp-cn>
> - CLI 文档：<https://ant-design.antgroup.com/docs/react/cli-cn>
> - 仓库：<https://github.com/ant-design/ant-design-cli>
> - npm 包：`@ant-design/cli`（收录时 latest **6.6.6**；`antd mcp` 命令需 **≥ 6.3.5**；Node ≥ 20）

## 本插件已内置 MCP（零配置）

插件级 `.mcp.json` 已注册 antd MCP server，**启用本插件即自动可用**（Claude Code 会话级一次拉起，与 devops 插件 docker MCP 同模式）：

```json
{
  "mcpServers": {
    "antd": {
      "command": "npx",
      "args": ["-y", "@ant-design/cli", "mcp"]
    }
  }
}
```

- `npx -y` 方式**无需全局安装** CLI；首次启动拉包，之后走 npx 缓存。
- MCP 里的知识查询与 CLI 命令同源（同一包内置离线数据），二选一即可，MCP 适合 IDE 内常驻、CLI 适合脚本化与 agent 精确调用。

## 官方配置变体

### 已全局安装 CLI 时（跳过 npx）

```json
{
  "mcpServers": {
    "antd": {
      "command": "antd",
      "args": ["mcp"]
    }
  }
}
```

### 锁定 antd 版本（对齐项目实际版本，推荐多版本共存团队）

```json
{
  "mcpServers": {
    "antd": {
      "command": "npx",
      "args": ["-y", "@ant-design/cli", "mcp", "--version", "5.20.0"]
    }
  }
}
```

不指定时自动探测顺序：`--version` 参数 → 项目 `node_modules/antd` → `package.json` 依赖声明 → 默认回退版本。

### 用 `antd setup` 自动写入其他客户端配置

```bash
antd setup --client claude                      # Claude Code（写 MCP 配置 + 装内置 skill）
antd setup --client cursor --mode both          # Cursor，mcp | skill | both 三种模式
antd setup --client vscode --write-instructions # VS Code
antd setup --client codex                       # Codex
antd setup --client claude --dry-run            # 预览将写入的内容，不改文件
antd setup --client claude --check              # 校验现有配置
```

官方声明支持的客户端：Cursor、Windsurf、Claude Code、VS Code、Codex、Gemini CLI、Trae、Qoder、Neovate Code。本仓库 Claude Code 场景走插件级 `.mcp.json`（上面零配置节），`antd setup` 留给 Cursor / VS Code 等其他客户端。

## MCP 提供的能力（8 工具 + 2 提示词）

| 工具 | 功能 | 对应 CLI 命令 |
| --- | --- | --- |
| `antd_list` | 列出可用组件 | `antd list` |
| `antd_info` | 组件属性规格（类型/默认值/废弃状态） | `antd info <Component>` |
| `antd_doc` | 组件完整文档 | `antd doc <Component>` |
| `antd_demo` | 可运行的代码示例 | `antd demo <Component> [name]` |
| `antd_token` | Design Token 值（v5+） | `antd token [Component]` |
| `antd_design_md` | 设计语言文档（面向 AI 设计工具） | `antd design.md` |
| `antd_semantic` | DOM 结构与语义化 classNames/styles 钩子 | `antd semantic <Component>` |
| `antd_changelog` | 跨版本 API 变更分析 | `antd changelog [v1] [v2] [component]` |

提示词（prompts）：`antd-expert`（antd 专家问题定位）、`antd-page-generator`（页面生成辅助）。

注意：`doctor` / `env` / `usage` / `lint` / `migrate` 是**项目分析类命令，不在 MCP 工具集内**——需走 CLI（本插件 skill 的 allowed-tools 已放行 `antd *`）。

## 前提与备选

- CLI ≥ 6.3.5（`antd mcp` 起始版本，npx 方式始终拉 latest 天然满足）；Node ≥ 20。
- 客户端不支持 MCP 时的官方备选：llms.txt / llms-full.txt（见官方 MCP 文档）。
- 社区替代 `@jzone-mcp/antd-components-mcp` 存在，本插件收录**官方版** `@ant-design/cli`，不混用。
