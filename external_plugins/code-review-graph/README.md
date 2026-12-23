# code-review-graph

code-review-graph 官方 skill 集——vendor 收录自 [tirth8205/code-review-graph](https://github.com/tirth8205/code-review-graph)（MIT），`skills/` 整目录原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步（`skills_root: true`）。

## 是什么

上游仓库本体是本地代码图谱 CLI / MCP 工具（PyPI 包 `code-review-graph`）：把仓库解析成结构图谱（节点 = 文件 / 类 / 函数 / 类型 / 测试，边 = 调用 / 导入 / 继承 / 包含 / 测试覆盖），存 `<仓库>/.code-review-graph/graph.db`。本插件只收录它的 7 个场景 skill：

| skill | 场景 |
| --- | --- |
| `build-graph` | 建图 / 增量更新图谱 |
| `explore-codebase` | 探索代码库、找定义与调用关系、架构概览 |
| `debug-issue` | 沿调用链 / 执行流排查问题 |
| `refactor-safely` | 依赖分析驱动的安全重构、死代码、改名预览 |
| `review-changes` | 变更集风险打分与影响面审查 |
| `review-delta` | 仅审查上次提交以来的改动和爆炸半径 |
| `review-pr` | PR / 分支 diff 审查 |

插件不含 hook、command、常驻 MCP server；图谱接入与维护走官方 CLI：`code-review-graph install`、`build`、`update`、`status`。

## 使用前提

- CLI 在 PATH（`which code-review-graph` 可查）：`uv tool install code-review-graph`。
- 读取端 MCP server 在消费项目 `.mcp.json` 配置（`code-review-graph serve`），或由官方 `code-review-graph install` 按平台一键写 MCP 配置 / hooks，并往 `CLAUDE.md` / `AGENTS.md` 注入使用指令。具体以 [官方文档](https://github.com/tirth8205/code-review-graph/blob/main/docs/INDEX.md) 为准。
- 调 MCP 工具前确认已 `build`；空图先跑 `code-review-graph build --repo <仓库路径>`（`update` 没有基线建不了空图）。
- 项目侧注意事项写项目 `AGENTS.md`，不改上游 skill。

## 官方信息

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/tirth8205/code-review-graph>（`skills/`） |
| 包 | `code-review-graph`（PyPI） |
| 协议 | MIT（LICENSE 随 copy_extra 落在 `skills/LICENSE`） |

## 分工

- 代码审查方法论归 `code-review` 插件；本插件只提供基于图谱的场景工作流。
- 架构表达与可视化归 `architecture`；图谱结构数据由本插件消费。