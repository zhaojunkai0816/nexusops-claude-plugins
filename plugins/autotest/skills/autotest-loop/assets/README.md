# `.autotest-loop/`

本仓本地覆盖率闭环工作区（对齐 `.code-review-graph`）。

| 路径 | 说明 |
| --- | --- |
| `coverage.db` | `nexusops-autotest-loop-cli` 默认库（gitignore，勿提交） |
| `process.md` | 补测轮次台账（人读） |
| `rounds/` | 每轮 analyze/suggest JSON 归档（gitignore `*.json`） |

配置钉在项目根 `project.yaml` 的 `nexusops.autotest_loop` 分节（exec / classfiles / label / db），CLI 裸命令自动注入；不配 db 时走解析链（cwd 既有 → 全局缺省）。工具优先全局 CLI（`nexusops-autotest-loop-cli`，缺失按 autotest:autotest-loop-cli 的装机指引补装）。MCP 可选，不是闭环前置条件。

初始化：skill autotest-loop（`scripts/init-autotest-loop.sh`）首次执行时脚手架。
