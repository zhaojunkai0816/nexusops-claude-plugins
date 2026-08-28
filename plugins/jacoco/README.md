# jacoco 插件

本地 Java 覆盖率：JaCoCo maven 报告 + **nexusops-jacoco** CLI / Node MCP（存库、分析、补测建议、对比）。

> 与 TestLedger 平台 `ledger coverage *` **互补**：本插件管本机 `.exec`；平台管团队快照。

## 安装工具

```bash
npm install -g nexusops-jacoco-cli
# 或 clone: git@codeup.aliyun.com:nexusops/tool/nexusops-jacoco-cli.git
```

MCP（可选，Cursor / Claude Code）：

```json
{
  "mcpServers": {
    "nexusops-jacoco": {
      "command": "node",
      "args": ["/绝对路径/nexusops-jacoco-cli/mcp/server.mjs"]
    }
  }
}
```

相对路径相对业务仓 cwd；先 `npm install` 装 `@modelcontextprotocol/sdk`。

## Skills

| Skill | 何时用 |
| --- | --- |
| `jacoco` | maven 接入、HTML/CSV 报告、ratchet 门禁 |
| `jacoco-cli` | CLI 命令总览 + MCP 工具对照 |
| `ai-feedback-loop` | AI 反哺测试端到端 5 步 |
| `build-coverage` | store 存库 |
| `analyze-coverage` | report / show / analyze |
| `suggest-tests` | suggest 补测建议 |
| `diff-coverage` | 两构建对比 |
| `trend-coverage` | 趋势 |
| `query-coverage-db` | 直接 SQL 查 coverage.db |

## 边界

- 不替代 `ledger`（推送 / trigger / 平台 tree）
- MCP 只转发 CLI，覆盖率算法在 Java fat jar
