# chrome-devtools-mcp

Chrome DevTools 官方工具收录（Google Chrome DevTools Team 出品，Apache 2.0）。**本插件默认不启用**（`defaultEnabled: false`），且插件层不注册常驻 MCP server：命令由 `chrome-devtools-mcp` npm 包的 `chrome-devtools` CLI 提供，附 7 个调试 skill。

## 默认状态与启用

- **默认关**：安装后不启用，不会给任何会话拉起进程。
- **要用时**：在项目层启用插件（Claude Code 的 `.claude/settings.json` `enabledPlugins` / ZCode 设置→插件），按需选用下面的 CLI 或项目级 MCP。
- **要 MCP 形态**：在**项目级** `.mcp.json` 自行配置（插件层不代配）：

  ```json
  {
    "mcpServers": {
      "chrome-devtools": {
        "command": "npx",
        "args": ["chrome-devtools-mcp@1.9.0"]
      }
    }
  }
  ```

  `.mcp.json` 本地 gitignore、`.mcp.json.example` 入库；Claude Code 还需在 `.claude/settings.json` 的 `permissions.allow` 放行对应 MCP 工具。只在需要深度取证的会话/项目里配，不要全局常开。

## 它是什么

`chrome-devtools` CLI 驱动 Chrome 做浏览器自动化、网络/性能/内存/a11y 取证，命令间共享浏览器状态。附 7 个配套 skill：

| Skill | 用途 |
| --- | --- |
| `chrome-devtools-cli` | **CLI 使用总纲**（`chrome-devtools <tool>` 命令、快照、交互、输出格式） |
| `chrome-devtools` | 调试/自动化方法论（工具选择、页面生命周期、并行调用） |
| `a11y-debugging` | a11y 审查与调试（语义 HTML / ARIA / 焦点 / 键盘 / 触达目标 / 对比度） |
| `cookie-debugging` | Cookie / 会话 / 认证问题排查 |
| `debug-optimize-lcp` | LCP / Core Web Vitals 性能调优 |
| `memory-leak-debugging` | JS 内存泄漏排查（堆快照对比） |
| `troubleshooting` | 连接 / 初始化故障排查 |

skill 里的工具名（`take_snapshot` / `evaluate_script` / `performance_start_trace` 等）在 CLI 下对应 `chrome-devtools take_snapshot` / `chrome-devtools evaluate_script` / `chrome-devtools performance_start_trace`，参数语义一致。

## 安装

```bash
npm i -g chrome-devtools-mcp@1.9.0   # 提供 chrome-devtools 命令（需 Node）
chrome-devtools status               # 验证
```

插件默认不启用；启用后零常驻进程，首次调用时后台浏览器服务隐式启动。需要 MCP 时按项目 `.mcp.json` 配置。

## 为什么不默认注册 MCP

- **进程成本**：MCP server 每个会话常驻一个子进程；CLI 按需启动。默认关闭，避免叠加卡死。
- **能力等价**：同一 npm 包提供 CLI 与 MCP 两套入口，工具面一致。
- **token**：CLI 输出可落文件，agent 按需读取。
- **需要 MCP 时**：项目级 `.mcp.json` 按需配置即可（见上节），不写进插件层。

## 分工

- a11y 审查**执行方法论**（WCAG 逐条清单 / 走查脚本 / 缺陷分级）→ `a11y:a11y-audit-method`（本 marketplace）
- a11y 独立会话**深审执行者** → `agile-dev:uiux-reviewer`（a11y 深审模式，跨插件加载上两条）
- 浏览器**深度取证**（性能 trace / 堆快照 / Lighthouse / 网络 / cookie）→ 本插件
- 浏览器**日常自动化与 E2E** → `playwright-cli`（跨浏览器、省 token）；两者互补

## 收录信息

- 上游：<https://github.com/ChromeDevTools/chrome-devtools-mcp>（Apache 2.0，作者署上游 Chrome DevTools Team）
- 收录版本 **1.9.0**（tag `chrome-devtools-mcp-v1.9.0`，skills path 级 commit `6a67552`）；本插件 `1.9.1` 为插件层形态修订（默认不启用 + 插件层不注册 MCP），上游内容未变
- 同步范围：`skills/` 整目录 + LICENSE；`.claude-plugin/plugin.json` 为插件层配置，update 不动
- 收录纪律：skill 内容原样保留不改，适配只动插件层（本 README / 注册信息）
