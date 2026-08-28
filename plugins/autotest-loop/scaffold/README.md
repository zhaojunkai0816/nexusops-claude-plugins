# `.autotest-loop/`

本仓本地覆盖率闭环工作区（对齐 `.code-review-graph`）。

| 路径 | 说明 |
| --- | --- |
| `config.yaml` | 钉死本仓 `exec` / `classfiles` / `label` / `db` |
| `coverage.db` | `nexusops-jacoco` 默认库（gitignore，勿提交） |
| `process.md` | 补测轮次台账（人读） |
| `rounds/` | 每轮 analyze/suggest JSON 归档（gitignore `*.json`） |

**工具优先 CLI**（jacoco 插件 `bin/nexusops-jacoco`）。MCP 可选，不是闭环前置条件。

初始化：插件 `bin/init-autotest-loop.sh`，或由 skill **autotest-loop** 首次执行时脚手架。
