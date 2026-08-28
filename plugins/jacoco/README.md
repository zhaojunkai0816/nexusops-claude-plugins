# jacoco 插件

本地 Java 覆盖率（**不依赖** TestLedger 平台）。

| Skill | 用途 |
| --- | --- |
| `jacoco` | maven 接入、HTML/CSV、ratchet 门禁 |
| `jacoco-cli` | `nexusops-jacoco` CLI / Node MCP 命令 |

**怎么用 CLI 循环补自动化** → 插件 **`autotest-loop`**（方法论，不是 `ledger`）。

## 安装 CLI

```bash
npm i -g nexusops-jacoco-cli
```

MCP：`node <jacoco-cli仓>/mcp/server.mjs`（cwd = 业务仓）。
