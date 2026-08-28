# autotest-loop 插件

**方法论**：用本地覆盖率 **CLI**（`nexusops-jacoco`）推动自动化测试覆盖——分析缺口 → 建议 → 写测 → diff 验收。MCP 可选。

| | |
| --- | --- |
| 主文档 | [docs/autotest-loop.md](docs/autotest-loop.md) |
| 项目目录 | [docs/project-dir.md](docs/project-dir.md) → `.autotest-loop/` |
| 初始化 | [`bin/init-autotest-loop.sh`](bin/init-autotest-loop.sh) |
| 读 config 跑 CLI | [`bin/cli-from-config.sh`](bin/cli-from-config.sh) |
| Skill | `autotest-loop`（首次进仓脚手架完整目录；不挂样例路径） |
| 采集 `.exec` | 插件 **jacoco** → skill `jacoco` |
| 命令细节 | 插件 **jacoco** → skill `jacoco-cli` |

## 安装

```text
/plugin install jacoco@nexusops-plugins
/plugin install autotest-loop@nexusops-plugins
```

平台推送 / Job / 凭证规程不在本插件。
