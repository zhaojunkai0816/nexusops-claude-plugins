# CRG 代码图谱接入（四件套）

> SKILL.md 步骤 11 读本文件：写入端、读取端、AGENTS.md 段、验证的落地细节。仅 Q3 确认「接入」或「已就绪」时执行。

目标四件齐备：写入端（图谱 + git hook）+ 读取端（MCP 配置 + 权限白名单）+ AGENTS.md「代码探索」段（步骤 6 已落）+ 验证。agent 自理，不拿「请自己跑命令」打发用户。

## 写入端：`.claude/code-review-graph.yaml`

- 不存在则按步骤 3 判定的布局生成。
  - multi 写 `enabled` / `mode` / `workspace_root` / `repos`。
  - single 写 `enabled` / `mode` / `repo_root`。
  - monorepo → single，repo_root = 仓根不拆库。
- 字段语义与模板见 `code-review-graph` 插件 README「配置」节。
- 配置不进 git。
- `repo_root` / `workspace_root` 写实际绝对路径。
- 仓外路径扫不到 → 提示用户填 `project.local.yaml` KEY 后再补，不臆造路径。
- 已存在只对账提示差异（sibling 仓可提议补进 `repos`，确认后改）。

## 读取端：`.mcp.json` + `.mcp.json.example`

- python3 最小 merge + round-trip 校验。
- 仅缺 `mcpServers.code-review-graph` 条目时添加。
- command 用 `uvx`，不写绝对路径。
- GUI PATH 不含 `~/.local/bin` → 只改本机 `.mcp.json` 为绝对路径。
- 已有条目只校验 command 是 `uvx` 或绝对路径。
- example 样板同步进 git。
- `.gitignore` 排除 `.mcp.json`（缺则补）。

## 读取端：settings.json 权限白名单

- `permissions.allow` 追加 `"mcp__code-review-graph"`（server 级一条）。
- python3 最小 merge，文件不存在则新建。
- 项目约定 settings.json 不进 git → 写 `.claude/settings.local.json`。
- 缺这步 subagent 每次调 CRG 弹权限，后台 agent 被拒后回退 Grep / Read，图谱形同虚设。

## register + build + git post-commit hook

- 用 Skill 工具加载 `code-review-graph:code-review-graph`，按其「接入自理」执行幂等三态。
- CLI 未装先 `uv tool install code-review-graph`。
- register ≠ build，两步独立都跑。
- 不便自理时告知用户跑 `/code-review-graph:setup`（仅手动触发，Claude 不能代调）。

## 验证

- 每仓 MCP `list_graph_stats_tool(repo_root=<绝对路径>)` 节点 >0 且语言正确。
- settings 白名单在位。
- `.mcp.json` 条目本次新加 → 提醒用户重开会话 / 重载 MCP 才生效。

完成判据：四件逐一验证通过，或按装配方案注明跳过依据。
