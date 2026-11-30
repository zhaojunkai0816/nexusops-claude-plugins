# code-review-graph

code-review-graph 图谱自动更新：提交代码后由 git post-commit hook 触发，对该仓库做增量更新。语义干净——提交哪个仓库就更新哪个仓库的图谱，不依赖 daemon 轮询、不依赖编辑器 PostToolUse hook。

## 使用手册 skill（agent 查图谱的方法论真相源）

`code-review-graph:code-review-graph` skill（`user-invocable: false`，Claude 涉图谱任务时自动加载）是 CRG 的完整使用手册：

- **30 个 MCP 工具全量参考**——选型、参数、返回结构、陷阱（`references/mcp-tools.md`）。
- **六大工作流**——接入自理（agent 确认后自装 CLI/配 .mcp.json+.mcp.json.example/加 permissions 权限白名单/register+build/装 hook，不甩给用户）、探索代码库、调试排障、变更审查、PR 审查、安全重构（`references/workflows.md`）。
- **CLI 参考 + FAQ**——repo_root 0 节点排查、build vs update、上游 `install` 残留清理、daemon status 陷阱、版本差异（`references/cli-and-faq.md`）。
- **硬约束**——任何 MCP 工具显式传 `repo_root=<仓库绝对路径>`（唯一例外 cross_repo_search/list_repos）；`get_minimal_context` 先行；`detail_level="minimal"` 默认。

## 工作原理

```
git commit <某子仓库> → post-commit hook
  → code-review-graph update --skip-flows（cwd=仓库根，自动检测当前仓库）
  → 该仓库图谱增量更新（签名+FTS，~0.2s）

未提交的改动不进图谱——查图谱前若想反映未提交改动，手动跑：
  code-review-graph update --repo <仓库路径>
```

**为什么不用 daemon / PostToolUse hook**：daemon 轮询会漏检源码改动、误报 git 操作引起的 mtime 变化（日志刷 `Removed:` 但文件没删）；编辑器 PostToolUse hook 依赖宿主注入链路，不可控。git post-commit 时点明确、实现简单、与编辑器解耦。

## 提交更新日志

每次提交触发 post-commit hook 时，往 `<仓库根>/.claude/logs/code-review-graph/post-commit.jsonl` 追加一行（整根 gitignore）：

```json
{"ts":"2026-11-30T08:00:00Z","status":"ok","ms":200,"commit":"12b8ac9"}
```

- `status`：`ok` 更新成功 / `fail` 更新失败 / `timeout` 超 60s 被兜底杀掉 / `cli-missing` 没装 CLI。
- 图谱是否随提交更新、有没有超时，查这份日志；日志写入失败静默，不影响提交。

## 入口 command（手动触发）

插件提供两个编排入口 command（仅用户 `/` 显式触发，Claude 不自动调），在 Claude Code 对话里输入即可：

### `/code-review-graph:setup` —— 首次接入一键建图

读项目 `.claude/code-review-graph.yaml`，对每个子仓库执行 `register` + `build`，再装 git post-commit hook（调 `install-git-hooks.sh`）+ 项目 `.claude/settings.json` 权限白名单加 `mcp__code-review-graph`（subagent 调用免弹窗——缺这步 agent 试一次被拒就回退 Grep/Read），验证图谱非空 / hook 已装 / 白名单已加。新项目第一次用 CRG 跑这个，避免漏步导致图谱空覆盖。假设全部仓库都没建图，全量 build。

### `/code-review-graph:doctor` —— 一键诊断

逐项检查 配置就绪 / 子仓库已注册 / 图谱非空 / git hook 已装 四项，输出 ✅/❌ 表 + 修复建议。图谱异常时跑这个定位问题。

> 两个入口都是只读 + 按提示执行，不会动其他项目的已注册仓库。配置变更（加仓）的幂等补差由手册 skill「接入自理」工作流覆盖。

## 配置

在项目根建 `.claude/code-review-graph.yaml`（不进 git）：

### 多仓库模式（工作区含多个 sibling 仓库）

```yaml
enabled: true
mode: multi
workspace_root: /path/to/workspace
repos:
  - repo-a
  - repo-b
  - repo-c
```

git hook 装到各子仓库的 `.git/hooks/post-commit`（跑 `install-git-hooks.sh`），提交哪个仓库就对该仓库 `code-review-graph update --skip-flows`（cwd 自动检测，不需 `--repo`）。

### 单仓库模式

```yaml
enabled: true
mode: single
repo_root: /path/to/your/repo
```

git hook 装到 `repo_root/.git/hooks/post-commit`，提交即更新该仓库图谱。

## 字段说明

| 字段 | 适用模式 | 说明 |
| --- | --- | --- |
| `enabled` | 两者 | `true` 启用，缺省/`false` 静默退出 |
| `mode` | — | `single` 或 `multi` |
| `workspace_root` | multi | repos 子目录的父路径 |
| `repos` | multi | 子目录名列表（YAML 多行列表） |
| `repo_root` | single | 唯一仓库根路径 |

> 配置用纯 YAML（非 frontmatter），Python `pyyaml` 解析。比 bash sed/awk 解析 YAML 稳，避免多行列表缩进坑。配置文件不进 git（项目 `.gitignore` 排除 `.claude/code-review-graph.yaml`）。

## 前置依赖

- 已安装 `code-review-graph`（在 PATH，`which code-review-graph` 可查）。用 uv 安装时建议统一到用户级目录：`UV_TOOL_DIR=~/.nexusops/tools/uv UV_TOOL_BIN_DIR=~/.nexusops/bin uv tool install code-review-graph`（`~/.nexusops/bin` 需在 PATH）；`uvx` 直跑仍可用。
- 多仓库模式：各子仓库已 `code-review-graph register` + `build`。本插件用 git hook 触发更新，不依赖 daemon。
- 单仓库模式：`repo_root` 已 register + build。

## 安装

1. 启用插件：见仓库根 [README.md](../../README.md)，启用 `code-review-graph@nexusops-plugins`。
2. 装 git hook 到各子仓库（在项目根跑）：

```bash
bash <plugin路径>/hooks/scripts/install-git-hooks.sh
```

安装器读 `.claude/code-review-graph.yaml`，列出将装的仓库清单等 y/n 确认后，把 `crg-git-post-commit.sh` 拷到每个配置仓库的 `.git/hooks/post-commit` 并赋可执行权限。幂等——重复跑覆盖为最新版本，只碰配置内仓库，不动其他项目。`/code-review-graph:setup` 调用时传 `--yes` 跳过确认（非交互场景）。

## MCP 工具使用（写入端 vs 读取端分离）

本插件只管**写入端**（git hook 提交即更新子仓库图谱）。**读取端**是 MCP server（`code-review-graph serve`，通常经项目 `.mcp.json` 配置），两者职责分离：

| 层 | 职责 | 触发 | 配置 |
| --- | --- | --- | --- |
| 写入端（本插件） | commit 后增量更新子仓库图谱 | git post-commit hook | 各子仓库 `.git/hooks/post-commit` |
| 读取端（MCP serve） | AI 调 `detect_changes`/`query_graph` 等查图谱 | MCP 工具调用 | 项目 `.mcp.json` |

> 插件本身不碰 `.mcp.json`、不启动 MCP server——那是项目侧配置。**agent 侧的接入自理**（检测未接入 → 用户确认 → 自装 CLI/最小 merge `.mcp.json`+`.mcp.json.example`/register+build/装 hook）由手册 skill 的「接入自理」工作流承载，不走本插件的 hooks/编排入口。插件只保证图谱建好并随提交更新，MCP 能否查到取决于调用时是否传对 `repo_root`（见 FAQ Q1）。

### 项目级 `.mcp.json` 模板（不写绝对路径）

`.mcp.json.example` 入库，`.mcp.json` 本地生成（gitignore）。command 直接用 `uvx`（Claude Code / ZCode 都按 PATH 解析）：

```json
{
  "mcpServers": {
    "code-review-graph": {
      "command": "uvx",
      "args": ["code-review-graph", "serve"],
      "type": "stdio"
    }
  }
}
```

要求 `uvx` 在 PATH。GUI 应用启动时若 PATH 不含 `~/.local/bin`，把本机 `.mcp.json`（gitignore）的 command 临时改成绝对路径，不要提交。`.claude/settings.json` 的 `permissions.allow` 加 `"mcp__code-review-graph"`，否则 subagent 调图谱会被权限拒绝。改完重开会话生效。

**CLI 与 MCP 读同一个图谱 DB**：日常查询也可以直接用 CLI（`code-review-graph query` / `impact` / `search` / `flows` / `detect-changes` 等），不配置 MCP 也能完成大多数查询（见 `references/cli-and-faq.md`）。

## FAQ（常见问题）

## Q1: MCP 返回源码片段但 0 nodes

**不是。** 这是最常见问题，根因是调 MCP 工具**没传 `repo_root`**。

CRG 2.3.6 的 `serve` 子命令**单 repo 绑定**——项目 `.mcp.json` 里 `cwd` 通常是工作区根，MCP server 默认 `repo_root=.` 连**工作区根目录**的 `.code-review-graph/graph.db`。但多仓库模式下，工作区根不是任何单一代码仓库，那个 DB 是空库（0 节点）；各子仓库图谱建在 `<子仓库>/.code-review-graph/graph.db`，MCP server 默认**不读**。

- `detect_changes`/`get_review_context` 会从 git diff 拿到**源码片段**（不依赖图谱），但查节点时落空 → **源码片段 + 0 nodes**
- **修法**：调任何 CRG MCP 工具都显式传 `repo_root=<子仓库绝对路径>`（查哪个仓传哪个），MCP 即刻路由到该仓图谱

```text
list_graph_stats_tool(repo_root="/path/to/your/repo")        ← 验证连通
detect_changes_tool(repo_root="/path/to/your/repo", ...)      ← 查改动
query_graph_tool(repo_root="/path/to/your/repo", ...)         ← 追调用链
```

> 例外：`cross_repo_search_tool` 跨库搜索**不需要** `repo_root`（它在全部已注册仓库图谱上联合搜，结果带 `repo` 标注）。

> 全部 30 个工具的参数/选型/陷阱与六大工作流见 **`code-review-graph:code-review-graph` 使用手册 skill**（上方「使用手册 skill」一节），本 FAQ 只留插件机制侧问题。

## Q2: 传了 `repo_root` 仍返回 0 节点的排查

按序排查：

1. **该子仓库没 build** —— `register` 只写注册表，不建图。在子仓库目录跑 `code-review-graph build`（或 `code-review-graph build --repo <path>`）。`update` 建不了空图，首次必须 `build`。
2. **MCP server 进程缓存旧连接** —— 重开 IDE 会话 / 重连 MCP server。
3. **`repo_root` 路径写错** —— 用绝对路径，确认 `<path>/.code-review-graph/graph.db` 存在且文件大小 >0。

跑 `/code-review-graph:doctor` 可一键诊断（含第⑤项 MCP 读取端验证）。

## Q3: `build` 与 `update` 的区别

| 命令 | 语义 | 何时用 |
| --- | --- | --- |
| `build --repo <path>` | **全量首次建图**（解析所有文件 → 建节点/边） | 空库 → 有图；首次接入、或图彻底坏了重建 |
| `update --repo <path>` | **增量更新**（只重解析 git diff 改动的文件） | 已有图的日常刷新；未提交改动想进图谱时手动跑 |

`update` 只处理"变化"，空库没有基线，所以建不了图——首次必须 `build`。`/code-review-graph:setup` 已封装 `register + build`；日常 commit 由 git hook 自动 `update --skip-flows`。

## Q4: daemon 的必要性

**写入端不需要**（git hook 已覆盖）。**读取端**：CRG 2.3.6 的 `serve` 是 MCP server 进程本身，不依赖 daemon；daemon（`code-review-graph daemon start`）是另一套（后台轮询更新），与本插件 git hook 机制**并存但不必需**。本插件设计上**不用 daemon**——git hook 提交即更新，时点更明确（见"设计要点"）。

> 若项目 Taskfile 封了 `code-review-graph:up` 起 daemon，那是该项目的额外配置，非本插件要求。daemon 停了不影响 MCP 查询（查询读的是静态 DB 文件，daemon 只管写入）。

## Q5: 图谱数据的存放与删除

每个子仓库的图谱在 `<子仓库>/.code-review-graph/graph.db`（SQLite）。工作区根也可能有一个 `.code-review-graph/graph.db`（MCP serve 在根启动时连它，多仓模式下通常是空库）。daemon 配置在 `~/.code-review-graph/`（registry.json/watch.toml/daemon-state.json/logs），**不存图谱数据**。

删 `<子仓库>/.code-review-graph/graph.db` → 该仓图谱丢失，需重新 `build`。不影响其他仓、不影响源码。

## Q6: 新仓库的接入步骤

三步走（缺一不可）：

1. `code-review-graph register <path> --alias <name>`（写注册表）
2. `cd <path> && code-review-graph build`（建图）
3. 把仓库加进 `.claude/code-review-graph.yaml` 的 `repos` 列表，重跑 `install-git-hooks.sh` 装 hook

或直接跑 `/code-review-graph:setup`（假设全部仓库都没建图，全量 build）；已接入工作区加仓走手册 skill「接入自理」工作流（register + build + 写进配置）。

## Q7: 上游 `install` 的重复产物清理

上游 `install` 会写：`.claude/settings.json` 的 PostToolUse/SessionStart hooks（与本插件 git post-commit 机制**重复更新**，建议移除）、`.claude/skills/` 4 个英文 skill（与本插件手册 skill 重复，可删）、git pre-commit 风险摘要 hook（可删）、`.mcp.json` 条目（保留，但 command 须绝对路径）。

一键清理：`code-review-graph uninstall --platform claude-code`（2.3.8+，保留图谱数据），再跑安装器补回我们的 hook（`install-git-hooks.sh`，见「安装」节）。详见手册 skill 的 `references/cli-and-faq.md` Q5。

## 设计要点

- **git hook 触发，不用 daemon**：提交即更新本仓库图谱，时点明确；不依赖 daemon 轮询（漏检/误报），也不依赖 PostToolUse hook（宿主注入不可控）。
- **配置与代码分离**：仓库列表在 `.claude/code-review-graph.yaml`（项目根、纯 YAML、不进 git），安装器只读配置不存配置。
- **失败静默**：CLI 不在 PATH / update 报错都不阻塞 git commit（hook 失败不应影响提交）。
- **自动检测仓库**：git hook 执行时 cwd = 仓库根，`update --skip-flows` 不带 `--repo` 自动认到当前仓库，脚本无需感知仓库身份。
- **未提交改动不进图谱**：git hook 只在 commit 触发。查图谱前想反映未提交改动，手动 `code-review-graph update --repo <path>`。
