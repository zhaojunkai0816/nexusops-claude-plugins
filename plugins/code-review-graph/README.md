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

## mod：图谱新鲜度守护（自动追平 + 实时呈现 + 交互操作台）

插件带一个 mod（`hooks/register.ts`，Claude Code v2.1.287+ 自动加载，旧版本静默忽略），补 post-commit hook 覆盖不到的场景（hook 未装 / 提交时 CLI 缺失 / 仓外提交 / 切分支）：

- **检测时机**：会话启动后首查（~100ms）→ 周期复查（180s）→ Bash 跑完 git 提交/拉取/变基/切分支类命令后去抖 3s 即时复查（等 post-commit hook 跑完）。
- **检测方式**：`code-review-graph status` 的 `Built at commit` 对 `git rev-list --count <图谱commit>..HEAD`，得落后 commit 数。
- **自动追平**：落后即自动跑 `code-review-graph update --skip-flows --repo <仓> --base <图谱commit>`（base 必须显式给图谱 commit——CLI 默认 `HEAD~1`，落后多提交会漏中间的），追平即恢复常亮。实测 65 commits 落后约 2s 追平。
- **实时呈现**（1.3.0 起）：
  - **常驻状态行**（输入框上方，健康也常亮不再隐身）：`图谱新鲜 · dev@12b8ac9`（单仓带分支@commit）/ `图谱新鲜 2/3` / `图谱落后 N commits · 自动更新中` / `自动更新未追平，手动: …` / `图谱未建 · 接入: …`，随每轮检查刷新。
  - **带状区自适应工具栏**（1.6.0 起）：状态行文本按健康度**着色**（变基红/落后黄/未建 dim）+ 右侧按钮随状态自适应——**落后仓存在时多一枚 [更新落后] 一键修**（全部增量更新，不用开面板），平时只有 [面板]（点击直开，免敲 /crg）。带状区渲染时自动清掉纯文本状态行（**谁渲染谁清**，同一信息绝不双行），不渲染带状区的 surface 保留纯文本状态行 + /crg。
  - **`/crg` 侧栏仪表盘**（状态页范式）：总览条（非零计数段 + `r` 键立即检查）→ 仓库卡按**严重度排序**（落后降序 → 变基 → 未建 → 新鲜垫底）；问题仓两行卡（图标+名+彩色徽标，dim 详情行），健康仓单行收起；状态**图标+颜色+文字三重编码**（`●▲✕○`，色弱可读）；相对更新时间（刚刚/N 分钟前/N 小时前）；底部图例。宽全屏终端停靠会话记录旁；开过一次跨会话自动恢复（`$.store` 记偏好，关掉即取消）。VS Code 扩展（v2.1.299+）在聊天面板内呈现（mono/weight 等 prop 被忽略时语义不丢——图标与文字承载状态）。
- **面板交互操作台**（1.4.0 起，点击直接干活，不经 Claude）：
  - 每仓行尾按钮：**[更新]**（增量 `update --base <图谱commit>`，幂等，健康仓也可手动刷）/ **[建图]**（未建仓，全量 `build`——增量 update 建不了空图）/ **[重建]**（已变基仓）+ **[诊断]**（**面板内**开操作菜单：`status 详情` / `全量重建` / `取消`——选择留在面板，不弹主会话对话框、不进会话流）。
  - **未接入发现**：multi 工作区下面板扫出 workspace_root 里**没进配置**的 git 仓（一层子目录、上限 8 个），**[接入并建图]** 一键 `register` + `build` + 把仓库名写进 `.claude/code-review-graph.yaml` 的 `repos`（按钮文案即确认，不弹窗；python+pyyaml 追加，safe_dump 会重排格式——配置由 :setup 生成无注释，介意手写注释者勿用此按钮）。接入即纳入状态行与自动守护。
  - **反馈全在面板内，不弹 toast 不进会话流**：点击瞬间按钮转 dim「更新中… / 建图中… / 接入中…」态（「立即检查」转「检查中…」），命令输出落面板**底部输出区**（跨刷新留存；标题 `✓` 绿 / `exit N` 红，超 12 行标截尾提示，[清空] 可清），操作后视图/状态行联动刷新——CLI 跑几秒到几十秒期间不再「点了像没点」。
  - **纪律**：动作必须**显式点击**才执行（onPress 不顺手干别的）；同仓操作进行中连点只执行一次（护栏，按钮处于「…中…」态即提示）；手动更新是用户意图，不受自动更新「同一 HEAD 只试一次」护栏限制。底部图例与仓库行同色编码（绿/黄/红/灰）。
- **查询结果附着标注**（1.6.0 起）：Claude 调 CRG MCP 工具查图谱时若**目标仓落后/未建/已变基**，在结果块现场追加警示行 + [立即更新/建图/重建]（`tool.call` 记 tool_use_id→repo_root 映射、`ToolResult` 按 id 归仓，引擎原渲染原样保留）——防「拿过期图谱结论改代码」的静默错误，按钮就在信息被消费的地方。目标仓健康/非守护仓 → 直通零噪音。
- **手动兜底**：自动更新没追平（失败 / 图谱 commit 已不可达如 rebase 后 / 配置 `auto_update: false`）→ 状态行落回手动提示（`/crg` 面板，仓库行 [更新]/[重建] 一键修）。同一 HEAD 只自动尝试一次，不重复烧。
- **静默边界**：未配置 / 未启用 → 状态行与面板数据静默清空；未建图在状态行给一行接入指引、面板标注 `未建图` 行，结构性诊断仍走 `/code-review-graph:doctor`。一切失败静默，不阻塞任何操作。mod 测试：`claude plugin test plugins/code-review-graph`。

## 入口 command（手动触发）

插件提供两个编排入口 command（仅用户 `/` 显式触发，Claude 不自动调），在 Claude Code 对话里输入即可：

### `/code-review-graph:setup` —— 首次接入一键建图

读项目 `.claude/code-review-graph.yaml`，对每个子仓库执行 `register` + `build`，再装 git post-commit hook（调 `install-git-hooks.sh`）+ 项目 `.claude/settings.json` 权限白名单加 `mcp__code-review-graph`（subagent 调用免弹窗——缺这步 agent 试一次被拒就回退 Grep/Read），验证图谱非空 / hook 已装 / 白名单已加。新项目第一次用 CRG 跑这个，避免漏步导致图谱空覆盖。假设全部仓库都没建图，全量 build。

### `/code-review-graph:doctor` —— 一键诊断

逐项检查 配置就绪 / 子仓库已注册 / 图谱非空 / git hook 已装 四项，输出 ✅/❌ 表 + 修复建议。图谱异常时跑这个定位问题。

> 两个入口都是只读 + 按提示执行，不会动其他项目的已注册仓库。配置变更（加仓）的幂等补差由 `/crg` 面板「接入并建图」与手册 skill「接入自理」工作流覆盖。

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
| `auto_update` | mod | 缺省 `true`：检测到落后自动跑增量更新追平；`false` 只在状态行给手动提示 |

> 配置用纯 YAML（非 frontmatter），Python `pyyaml` 解析。比 bash sed/awk 解析 YAML 稳，避免多行列表缩进坑。配置文件不进 git（项目 `.gitignore` 排除 `.claude/code-review-graph.yaml`）。

## 前置依赖

- 已安装 `code-review-graph`（在 PATH，`which code-review-graph` 可查）。用 uv 安装时建议统一到用户级目录：`UV_TOOL_DIR=~/.nexusops/tools/uv UV_TOOL_BIN_DIR=~/.nexusops/bin uv tool install code-review-graph`（`~/.nexusops/bin` 需在 PATH）；`uvx` 直跑仍可用。
- 多仓库模式：各子仓库已 `code-review-graph register` + `build`。本插件用 git hook 触发更新，不依赖 daemon。
- 单仓库模式：`repo_root` 已 register + build。
- mod 图谱新鲜度守护：Claude Code **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+ 状态行可见）。旧版本忽略 mod 组件，其余功能不受影响。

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

### Q1: CRG MCP 工具返回源码片段但 0 changed/impacted nodes，是插件坏了吗？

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

### Q2: 传了 `repo_root` 仍返回 0 节点？

按序排查：

1. **该子仓库没 build** —— `register` 只写注册表，不建图。在子仓库目录跑 `code-review-graph build`（或 `code-review-graph build --repo <path>`）。`update` 建不了空图，首次必须 `build`。
2. **MCP server 进程缓存旧连接** —— 重开 IDE 会话 / 重连 MCP server。
3. **`repo_root` 路径写错** —— 用绝对路径，确认 `<path>/.code-review-graph/graph.db` 存在且文件大小 >0。

跑 `/code-review-graph:doctor` 可一键诊断（含第⑤项 MCP 读取端验证）。

### Q3: `build` 和 `update` 有什么区别？为什么 `update` 建不了空图？

| 命令 | 语义 | 何时用 |
| --- | --- | --- |
| `build --repo <path>` | **全量首次建图**（解析所有文件 → 建节点/边） | 空库 → 有图；首次接入、或图彻底坏了重建 |
| `update --repo <path>` | **增量更新**（只重解析 git diff 改动的文件） | 已有图的日常刷新；未提交改动想进图谱时手动跑 |

`update` 只处理"变化"，空库没有基线，所以建不了图——首次必须 `build`。`/code-review-graph:setup` 已封装 `register + build`；日常 commit 由 git hook 自动 `update --skip-flows`。

### Q4: 还需要 daemon 吗？

**写入端不需要**（git hook 已覆盖）。**读取端**：CRG 2.3.6 的 `serve` 是 MCP server 进程本身，不依赖 daemon；daemon（`code-review-graph daemon start`）是另一套（后台轮询更新），与本插件 git hook 机制**并存但不必需**。本插件设计上**不用 daemon**——git hook 提交即更新，时点更明确（见"设计要点"）。

> 若项目 Taskfile 封了 `code-review-graph:up` 起 daemon，那是该项目的额外配置，非本插件要求。daemon 停了不影响 MCP 查询（查询读的是静态 DB 文件，daemon 只管写入）。

### Q5: 图谱数据存在哪？删了会怎样？

每个子仓库的图谱在 `<子仓库>/.code-review-graph/graph.db`（SQLite）。工作区根也可能有一个 `.code-review-graph/graph.db`（MCP serve 在根启动时连它，多仓模式下通常是空库）。daemon 配置在 `~/.code-review-graph/`（registry.json/watch.toml/daemon-state.json/logs），**不存图谱数据**。

删 `<子仓库>/.code-review-graph/graph.db` → 该仓图谱丢失，需重新 `build`。不影响其他仓、不影响源码。

### Q6: 新仓库怎么加入？

三步走（缺一不可）：① `code-review-graph register <path> --alias <name>`（写注册表）→ ② `cd <path> && code-review-graph build`（建图）→ ③ 把仓库加进 `.claude/code-review-graph.yaml` 的 `repos` 列表，重跑 `install-git-hooks.sh` 装 hook。或直接跑 `/code-review-graph:setup`（假设全部仓库都没建图，全量 build）；已接入工作区加仓用 `/crg` 面板「接入并建图」一键（register + build + 写进配置）。

### Q7: 项目跑过上游 `code-review-graph install`，留下重复东西怎么办？

上游 `install` 会写：`.claude/settings.json` 的 PostToolUse/SessionStart hooks（与本插件 git post-commit 机制**重复更新**，建议移除）、`.claude/skills/` 4 个英文 skill（与本插件手册 skill 重复，可删）、git pre-commit 风险摘要 hook（可删）、`.mcp.json` 条目（保留，但 command 须绝对路径）。一键清理：`code-review-graph uninstall --platform claude-code`（2.3.8+，保留图谱数据），再跑安装器补回我们的 hook（`install-git-hooks.sh`，见「安装」节）。详见手册 skill 的 `references/cli-and-faq.md` Q5。

## 设计要点

- **git hook 触发，不用 daemon**：提交即更新本仓库图谱，时点明确；不依赖 daemon 轮询（漏检/误报），也不依赖 PostToolUse hook（宿主注入不可控）。
- **配置与代码分离**：仓库列表在 `.claude/code-review-graph.yaml`（项目根、纯 YAML、不进 git），安装器只读配置不存配置。
- **失败静默**：CLI 不在 PATH / update 报错都不阻塞 git commit（hook 失败不应影响提交）。
- **自动检测仓库**：git hook 执行时 cwd = 仓库根，`update --skip-flows` 不带 `--repo` 自动认到当前仓库，脚本无需感知仓库身份。
- **未提交改动不进图谱**：git hook 只在 commit 触发。查图谱前想反映未提交改动，手动 `code-review-graph update --repo <path>`。
