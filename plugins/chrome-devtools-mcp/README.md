# chrome-devtools-mcp

Chrome DevTools 官方 MCP 插件（Google Chrome DevTools Team 出品，Apache 2.0），本 marketplace 收录版。

## 它是什么

MCP server 型插件：安装后 Claude Code 经 `npx chrome-devtools-mcp@<version>` 拉起 Chrome DevTools MCP server，提供浏览器自动化 / 网络 / 性能 / 快照 / lighthouse 等 MCP 工具；附 7 个配套 skill：

| Skill | 用途 |
| --- | --- |
| `chrome-devtools` | MCP 工具使用总纲（调试 / 自动化 / 网络分析） |
| `a11y-debugging` | a11y 审查与调试（web.dev 准则：语义 HTML / ARIA / 焦点 / 键盘 / 触达目标 / 对比度） |
| `chrome-devtools-cli` | 用 shell 命令跑 Chrome DevTools CLI 自动化 |
| `cookie-debugging` | Cookie / 会话 / 认证问题排查 |
| `debug-optimize-lcp` | LCP / Core Web Vitals 性能调优 |
| `memory-leak-debugging` | JS 内存泄漏排查（堆快照对比） |
| `troubleshooting` | 连接 / 初始化故障排查 |

## 分工

- a11y 审查**执行方法论**（WCAG 逐条清单 / 走查脚本 / 缺陷分级）→ `a11y:a11y-audit-method`（本 marketplace）
- a11y 独立会话**深审执行者** → `agile-dev:uiux-reviewer`（a11y 深审模式，跨插件加载上两条）
- 浏览器**实操工具**（MCP server：快照 / lighthouse / 网络 / 堆分析）→ 本插件
- web 应用交互实测引导 → `webapp-testing`（浏览器操作用本插件 MCP 或 playwright-cli）

## 安装

```text
/plugin install chrome-devtools-mcp@nexusops-plugins
```

改完重启 Claude Code 生效。MCP server 首次调用时由 npx 拉起（需本机 Node 环境）。

## 收录信息

- 上游：https://github.com/ChromeDevTools/chrome-devtools-mcp （Apache 2.0，作者署上游 Chrome DevTools Team）
- 收录版本 **1.9.0**（tag `chrome-devtools-mcp-v1.9.0`，skills path 级 commit `6a67552`）；上游已发更高版本，升级走 `python3 scripts/upstream.py update chrome-devtools-mcp`（整 skills/ 目录替换 + LICENSE 重放）
- 同步范围：`skills/` 整目录 + LICENSE；`.claude-plugin/plugin.json`（含 `mcpServers`）为插件层配置，update 不动，升版时随上游同步手改
- 收录纪律：skill 内容原样保留不改，适配只动插件层（本 README / 注册信息）
