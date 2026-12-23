# nexusops-plugins

本仓是 nexusops 团队的 Claude Code 插件仓库。自研插件放在 `plugins/`，第三方插件原样收录在 `external_plugins/`，统一在 `.claude-plugin/marketplace.json` 注册分发。

## 技术栈

- 运行环境：Node.js ≥ 24、Python 3.11+、bash（跨平台走 Git Bash）
- 工具与检查：eslint、prettier、ruff（经 uvx 运行）、nexusops-plugins CLI、nexusops-knowledge CLI

## 目录结构

- `.claude-plugin/marketplace.json` —— 插件注册清单（name / version / description）
- `plugins/<name>/` —— 自研插件（`.claude-plugin/plugin.json` + 组件）
- `external_plugins/<name>/` —— 第三方收录插件（`upstream.json` 记录上游仓库、路径、sha 与改写规则）
- `scripts/` —— 本仓开发脚本
- `.githooks/` —— 提交门禁
- `project.yaml` / `project.example.yaml` —— 团队配置与字段表真相源
- `update-plugins.py` / `update-plugins-cli.py` —— 刷新本机已安装插件与全局 CLI 包

## 本地开发

| 任务 | 入口 |
| --- | --- |
| 装机体检 | `/project-workspace`（或 `bash scripts/setup-repo.sh`） |
| lint / 格式化 | `bash scripts/lint-repo.sh` |
| 测试 | `bash scripts/test-repo.sh`（`--node` / `--python`） |
| 全量总检 | `bash scripts/check-repo.sh` |
| 清单校验 | `python3 scripts/check-manifests.py`、`claude plugin validate plugins/<name>` |
| 上游同步 | `python3 scripts/sync-external-plugins.py check\|update\|diff [插件...]` |
| 发版 | `bash scripts/release-plugins.sh --patch\|--minor\|--major <插件...> --message "<信息>"` |
| 组件机检 | `python3 plugins/better-harness/scripts/component-check/check.py <目标>` |
| 本机插件刷新 | `python3 update-plugins.py` |
| 本机 CLI 刷新 | `python3 update-plugins-cli.py` |

- 第三方收录插件不参与本仓检查，脚本原样保留。
- 质量工具（crapper / dryer / mutator）装在 `~/.nexusops/tools`，日志写到 `~/.nexusops/logs`。

## 协作约定

- 默认只改工作区文件。commit、发版、合并、push 仅在用户明确要求时执行。
- 并行隔离或未提交改动重叠时，按 `better-project:worktree-integration` 建 worktree，建树后跑 `bash scripts/worktree-setup.sh`。合回 `dev`，禁止合并 `main`（仅用户明确要求时合）。
- 本地记忆用 `MEMORY.md` 索引与 `.claude/memory/` 正文，两者均在 gitignore 中，不入库。
- 过程产物 `.claude/todo/`、`.claude/plans/` 禁止入库。todo 文件名须为 `YYYYMMDD-<kebab-slug>.md`。

## 代码探索约定

- 优先用 code-review-graph。维护走 `code-review-graph install` / `build` / `update` / `status`，图谱在 `.code-review-graph/graph.db`。
- 调 `mcp__code-review-graph__*` 时显式传 `repo_root=<仓库绝对路径>`（例外：`cross_repo_search_tool` / `list_repos_tool`）。
- CRG MCP 工具是 deferred：先用 ToolSearch 载入。调用失败时回退 Grep / Read 并注明原因。
- 图谱只含已提交改动。查未提交改动前先跑 `code-review-graph update --repo <仓库路径>`。图谱只缩小阅读范围，动手前仍要读实现与测试。
