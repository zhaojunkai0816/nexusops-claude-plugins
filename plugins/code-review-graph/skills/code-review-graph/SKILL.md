---
name: code-review-graph
description: CRG（code-review-graph）知识图谱完整使用手册——30 个 MCP 图谱工具 + CLI 的选型、参数、硬约束与六大工作流（探索代码库/调试排障/变更审查/PR 审查/安全重构/架构健康）。当用户要「探索代码/理解代码库结构/找定义/找调用链/影响面分析/变更审查拿上下文/安全重构/找死代码/架构概览/跨仓搜代码/建图谱」，或提到 CRG、code-review-graph、代码图谱、mcp__code-review-graph__ 工具时使用。不要用于：非代码文本搜索（配置值/字符串/文档，直接 Grep）；图谱未建且用户不打算建（降级 Grep/Read，见正文降级链）；完整排障方法论（用 debug:debug-method）；审查方法论与流程编排（用 code-review:code-review-method）——本 skill 只管「怎么查图谱」。
user-invocable: false
---

# code-review-graph 使用手册（agent 查图谱方法论真相源）

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

CRG 把代码库解析成结构图谱（节点=文件/类/函数/类型/测试，边=调用/导入/继承/包含/测试覆盖），存在各仓库 `.code-review-graph/graph.db`（SQLite）。查图谱拿结构上下文比通读源码省 token（官方基准中位 ~65x），且能回答 Grep 答不了的问题（谁调用我、改动波及谁、入口到这里的执行路径）。

本手册覆盖 MCP 工具 30 个 + CLI。**细节按需读 reference，不一次全载**：

- 全部工具参数/返回/陷阱：[references/mcp-tools.md](references/mcp-tools.md)
- 六大工作流详版 + MCP Prompts 模板 + token 预算策略：[references/workflows.md](references/workflows.md)
- CLI 命令参考 + FAQ（排障/版本差异/上游 install 残留清理）：[references/cli-and-faq.md](references/cli-and-faq.md)

## 硬约束（P0，每次查图谱前对照）

1. **任何 MCP 工具显式传 `repo_root=<仓库绝对路径>`**，查哪个仓传哪个。唯一例外：`cross_repo_search_tool` / `list_repos_tool`（跨注册表，不需要）。多仓工作区必踩坑：`.mcp.json` 的 cwd 通常是工作区根，serve 默认连**工作区根的空库** → 症状是「返回源码片段但 0 changed/impacted nodes」——不是 bug，是没传 `repo_root`。
2. **`get_minimal_context_tool(task="<任务>")` 是一切图谱任务的第一个调用**——返回图谱统计 + 风险分 + 建议工具链，~100 token 起步。
3. **`detail_level="minimal"` 默认**，工具接受该参数时都传；minimal 不够才升 "standard"。
4. **新鲜度**：图谱只含**已提交**改动（本团队体系靠 git post-commit hook 提交即增量更新）。查图谱前想反映未提交改动，先手动刷新：`code-review-graph update --repo <path>`（CLI）或 `build_or_update_graph_tool(repo_root=...)`（MCP，增量）。
5. **`base` 语义**：分支 ref（如 `origin/main`）自动解析为与 HEAD 的 merge-base（对齐 GitHub "Files changed"）；`HEAD~3` 等 rev 原样用。
6. **`build` 全量 ≠ `update` 增量**：空库必须 `build`（update 没有基线建不了图）；已有图日常 `update`。
7. **图谱定位 ≠ 读码**：图谱缩小范围，动手前仍 Read 实现与其测试确认现状。
8. **MCP 工具是 deferred（不在直接可调列表）**：先 ToolSearch 载入（如 `select:mcp__code-review-graph__get_minimal_context_tool`）再调——**未载入不算「不可见」**；只有调用报错（权限被拒/图谱未建）才算不可用，才回退 Grep 并注明原因。

## 场景 → 工具速查

| 场景 | 首选 | 备选/补充 |
| --- | --- | --- |
| 任务起步拿全局上下文 | `get_minimal_context_tool` | `list_graph_stats_tool`（纯验证连通） |
| 找类/函数/文件在哪 | `semantic_search_nodes_tool`（有向量索引走语义，否则 FTS 关键词） | `query_graph_tool` 的 `file_summary` / `children_of` |
| 谁调用它 / 它调用谁 | `query_graph_tool`：`callers_of` / `callees_of` | `references_to`（引用处）；一行一个 call site |
| 谁 import 我 / 我 import 谁 | `query_graph_tool`：`importers_of` / `imports_of` | — |
| 有没有测试覆盖 | `query_graph_tool`：`tests_for` | `detect_changes_tool` 的 test_gaps 段 |
| 继承/实现体系 | `query_graph_tool`：`inheritors_of` | — |
| 改动影响面 / 审查上下文 | `detect_changes_tool`（主入口：风险分+受影响函数/流/社区+测试缺口） | `get_review_context_tool`（含源码片段）、`get_impact_radius_tool`（纯波及）、`get_affected_flows_tool`（受影响流明细） |
| 理解执行路径（入口→…→这里） | `get_flow_tool`（先 `list_flows_tool` 找流） | `traverse_graph_tool`（自由 BFS/DFS，带 token 预算） |
| 理解架构 / 模块划分 | `get_architecture_overview_tool` | `list_communities_tool` + `get_community_tool` |
| 架构风险体检 | `get_hub_nodes_tool`（热点）/ `get_bridge_nodes_tool`（桥） | `get_surprising_connections_tool`、`get_knowledge_gaps_tool`、`get_suggested_questions_tool` |
| 重构（改名/死代码/建议） | `refactor_tool`（rename/dead_code/suggest）→ `apply_refactor_tool`（可 dry_run） | `find_large_functions_tool`（拆分候选） |
| 跨仓库搜代码 | `cross_repo_search_tool`（全注册表联合搜，结果带 repo 标注；`repos` 参数可限定） | `list_repos_tool`（先看注册了哪些仓） |
| 生成/读架构 wiki | `generate_wiki_tool` / `get_wiki_page_tool` | CLI `wiki` |
| 建图 / 刷新 / 重跑后处理 | `build_or_update_graph_tool` | `run_postprocess_tool`、`embed_graph_tool`（语义索引） |

## 六大工作流（精简版，详版见 references/workflows.md）

1. **建图维护**：`list_graph_stats_tool` 看现状 → 空图 `build_or_update_graph_tool(full_rebuild=True)` → 再查 stats 验证节点/边/语言。首次接入（含装 CLI/配 .mcp.json/装 hook）按上文「接入自理」全流程走，详版见 workflows.md 工作流一。
2. **探索代码库**：`get_minimal_context_tool` → `get_architecture_overview_tool`（minimal）→ `list_communities_tool` 找模块 → `semantic_search_nodes_tool` 定位符号 → `query_graph_tool` 追关系。先广后窄。
3. **调试排障**：`get_minimal_context_tool(task=症状)` → `semantic_search_nodes_tool` 找相关代码 → `query_graph_tool` 双向追调用链 → `get_flow_tool` 找触发路径（入口=bug 触发点）→ `detect_changes_tool(base=...)` 查近期是否改动引入 → `get_impact_radius_tool` 评估修复波及。
4. **变更审查（delta）**：`get_minimal_context_tool` → `detect_changes_tool`（风险分+测试缺口）→ 高风险函数逐个 `tests_for` 核覆盖 → 不清楚波及再 `get_impact_radius_tool` → 按高/中/低风险分组输出发现。
5. **PR/分支审查**：`detect_changes_tool(base="origin/main")`（merge-base 语义正好匹配 PR diff）→ `get_review_context_tool(base=同)` 拿带源码的上下文 → `get_affected_flows_tool` 看关键路径 → `refactor_tool(mode="dead_code")` 顺带查死代码。
6. **安全重构**：`refactor_tool(mode="suggest")` 拿候选 / `dead_code` 找无引用 → 改名 `refactor_tool(mode="rename")` 看 edit 列表 → `apply_refactor_tool(dry_run=True)` 预览 diff → 确认后落盘 → `detect_changes_tool` 复核影响与计划一致。大改前先 `get_impact_radius_tool` + `get_affected_flows_tool` 摸清依赖面。

**Token 预算**（上游经验值）：单任务 ≤5 次图谱调用、图谱输出 ≤800 token；列表类工具全部有界（`*_total` 报全量、`truncated` 标截断），默认值就偏小，需要更多再传 cap 参数。

## CLI 互补（agent 少用，人/脚本用）

MCP 是 agent 的读取端；CLI 另有三类用途：

- **建图维护**：`build`/`update`/`postprocess`/`forget`/`register`/`repos`/`status`；
- **人看面板**：`detect-changes --brief` 风险面板、`visualize --seed-symbol <sym>` 邻域图、`wiki`；
- **只读查询的脚本化**：`query`/`impact`/`search`/`flows`/`dead-code`。

**本团队体系约定**：图谱更新靠 git post-commit hook（`update --skip-flows`），**不跑** `code-review-graph install`（会写 PostToolUse/SessionStart hooks + 4 个英文 skill + pre-commit hook，与我们的机制重复——存量清理见 cli-and-faq.md FAQ）、不用 daemon/watch。完整 CLI 参考见 [references/cli-and-faq.md](references/cli-and-faq.md)。

## 接入自理（检测到未接入时，agent 主动补全，不是甩给用户）

检测信号任一命中——MCP 工具不可见（`.mcp.json` 无 CRG 条目）/ CLI 不在 PATH / `list_graph_stats_tool` 报无图或 0 节点——先 **AskUserQuestion 问用户「要不要我接入 CRG 代码图谱」**（一句话说明收益与将做的事），**用户确认后自理全流程**，不拿「请自己跑 /code-review-graph:setup」打发：

1. **CLI 未装** → 自行安装：`uv tool install code-review-graph`（无 uv 则 `pip install --user code-review-graph`），装完 `which code-review-graph` 确认。
2. **`.mcp.json` 无条目** → 自行最小 merge：只加 `mcpServers.code-review-graph`，不动其他条目；**command 直接用 `uvx`**（Claude Code / ZCode 都按 PATH 解析，不写绝对路径、不写 wrapper）。
   - GUI 应用启动时若 PATH 不含 `~/.local/bin`，把本机 `.mcp.json` 的 command 临时改绝对路径即可（本地文件 gitignore，不提交）。
   - 同时同步 **`.mcp.json.example` 样板进 git** 并确认 `.gitignore` 排除 `.mcp.json`。
   - 改完 MCP 配置须重载会话才生效。
   - **同项目 `.claude/settings.json` 的 `permissions.allow` 追加 `"mcp__code-review-graph"`**（python3 最小 merge，server 级一条放行全部图谱工具）。
   - 缺这步时 subagent（后台/并行）调 CRG 的权限提示无法交互确认会被拒，agent 试一次就回退 Grep/Read，图谱形同虚设。
3. **register + build 各仓**（两步独立，register 只写注册表不建图；空库必须 build，update 建不了空图）：`code-review-graph register <path>` → `code-review-graph build --repo <path>`；多仓工作区每仓都做。
4. **git post-commit hook**：跑插件安装器 `bash <插件根>/hooks/scripts/install-git-hooks.sh --yes`（幂等，读项目 `.claude/code-review-graph.yaml` 逐仓装；插件根 = 本 skill 目录上两级）；拿不到安装器则手动写 hook 脚本（内容见 [references/workflows.md](references/workflows.md) 附录）；用户手动入口为 `/code-review-graph:setup`。
5. **验证**：`list_graph_stats_tool(repo_root=<绝对路径>)` 节点 >0、语言正确；MCP 配置是新加的提醒用户重开会话。

用户**不确认** → 降级：Grep/Read 正常干活，不再纠缠。

## 排障速查

- **返回源码片段但 0 nodes** → 没传 `repo_root`（硬约束 1）。
- **传了 repo_root 仍 0 节点** → 该仓没 build（register 过≠建过图，回接入自理第 3 步）/ MCP server 缓存旧连接（重开会话）/ 路径写错（确认 `<path>/.code-review-graph/graph.db` 存在且 >0 字节）。
- **MCP 0 工具且无报错** → `.mcp.json` 的 command 不是绝对路径（接入自理第 2 步）。
- **agent 一律走 Grep/Read 不查图谱** → 权限白名单缺 `mcp__code-review-graph`（接入自理第 2 步）/ 工具 deferred 未载入（硬约束 8）。
- 更多排障（解析失败/锁/图损坏/embeddings/daemon status 陷阱） → [references/cli-and-faq.md](references/cli-and-faq.md)。

## 何时读 reference

- 要某工具的**完整参数、返回结构、边界与陷阱** → [references/mcp-tools.md](references/mcp-tools.md)（按八大组组织，调用前查）。
- 要**按场景走完整流程**（onboard/调试/审查/重构的步骤组合与输出格式） → [references/workflows.md](references/workflows.md)。
- 要**CLI 用法、FAQ、版本差异**（2.3.8+ 分页参数、上游 install 残留清理） → [references/cli-and-faq.md](references/cli-and-faq.md)。
