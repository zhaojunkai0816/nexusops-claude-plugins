# 代码探索规范（CRG 优先）

> 方法论骨架（自包含、跨项目通用）。完整工具手册（30 个 MCP 工具参数/工作流/FAQ）在 `code-review-graph:code-review-graph` skill，本文件只定何时用、硬约束、降级与项目侧承载方式，不复制工具细节。

## 原则

结构性代码问题先查图谱，再 Grep。「找定义、谁调用我、我调用谁、改动波及谁、入口到这里走哪条路、这模块谁在用」这类问题，CRG 图谱一次定向查询就出答案（token 中位省 ~65x）；盲 Grep + 通读文件是下策（费 token 且答不了关系问题）。

图谱定位 ≠ 读码：图谱缩小范围，动手前仍 Read 实现与其测试确认现状。

## 判定表

| 问题形态 | 做法 |
| --- | --- |
| 找类/函数/文件在哪、大概叫什么 | CRG `semantic_search_nodes_tool` |
| 谁调用/谁被调用/谁引用/谁导入 | CRG `query_graph_tool`（callers_of/callees_of/references_to/imports_of/importers_of） |
| 改动影响面、审查上下文 | CRG `detect_changes_tool` / `get_impact_radius_tool` |
| 执行路径（入口→…→这里）、触发点 | CRG `list_flows_tool` + `get_flow_tool` |
| 模块划分、架构理解 | CRG `get_architecture_overview_tool` / communities |
| 有没有测试覆盖 | CRG `query_graph_tool(pattern="tests_for")` |
| 跨仓库找代码 | CRG `cross_repo_search_tool`（全注册表联合搜） |
| 非代码文本（配置值、字符串常量、文档、日志文案） | Grep（图谱不索引这些语义） |
| 项目机制/约定（rules/AGENTS.md 写的） | Read 项目文档（不是图谱的事） |

## 硬约束（P0）

1. 任何 CRG MCP 工具显式传 `repo_root=<仓库绝对路径>`（查哪个仓传哪个；唯一例外 `cross_repo_search_tool`/`list_repos_tool`）。多仓工作区必踩：serve 绑 `.mcp.json` 的 cwd（工作区根）→ 默认连空库 → 症状「返回源码片段但 0 nodes」。
2. `get_minimal_context_tool(task=...)` 先行，一切图谱任务的第一个调用。
3. `detail_level="minimal"` 默认，不够再升 standard。
4. 新鲜度：图谱只含已提交改动（git post-commit hook 自动增量）。查图前想反映未提交改动，先 `code-review-graph update --repo <path>` 或 MCP `build_or_update_graph_tool`。
5. register ≠ build：register 只写注册表不建图，空库必须 build（update 建不了空图）。

## 降级链（图谱不可用时不硬等）

- CRG 工具通常是 deferred（不在直接可调列表），先 ToolSearch 载入（`select:mcp__code-review-graph__<工具名>`）再调，deferred 未载入不算不可见。
- 调用报错才算不可用：权限被拒（缺权限白名单）/ `.mcp.json` 未配 / CLI 不在 PATH / 图谱未建（0 节点）→ 正常 Grep/Read 干活，同时 AskUserQuestion 问用户是否要接入。
- 用户不确认 → Grep/Read 继续干，不纠缠。

用户确认后 agent 自理接入：
- 自装 CLI。
- 最小 merge `.mcp.json`+`.mcp.json.example`：`{"command":"uvx","args":["code-review-graph","serve"],"type":"stdio"}`，`args` 必须含 `serve`（缺了 CLI 只打印帮助、连不上）；command 用 `uvx`，要求它在 PATH，GUI spawn 的 PATH 不含 `~/.local/bin` 时改本机 `.mcp.json` 为绝对路径。
- `.claude/settings.json` 权限白名单加 `mcp__code-review-graph`（subagent 免弹窗）。
- register+build、装 git post-commit hook。

全流程见 `code-review-graph:code-review-graph` skill 的「接入自理」。

## `/ainmm:project-new` 的项目侧承载（不产 rule 文件）

项目侧不产 `.claude/rules/code-exploration.md`：方法论在本 skill 与手册 skill（落 rules 属复述，占常驻上下文），repo_root 速查表的实际值多为机器私有路径（仓名可共享，绝对路径不该进 git）。承载两处：

- AGENTS.md「代码探索」段（接入时生成）：原则一句话 + 硬约束三句（含 deferred 先 ToolSearch 载入再调）+ 降级链一句话 + 手册指针，浓缩自本文件，判定表不复述（骨架见 `ainmm:project-harness` 的 references/templates/AGENTS.md.tmpl「代码探索」段）。
- repo_root 速查表真相源 = `project.yaml` 的 `nexusops.code_review_graph`（`repos` 列表；缺省项目根）+ `project.local.yaml` 里的 `repo_root` / `workspace_root` 覆盖与 `REPO_<仓库名大写>` KEY（仓外参考仓/基座仓）。查哪个仓传哪个路径，两处合起来就是全表。

存量迁移：旧版产物 `.claude/rules/code-exploration.md` 由 `/ainmm:harness-update` 的 crg 类提议迁移（速查表并进 `nexusops.code_review_graph`、原则并进 AGENTS.md 段后删除文件，`.gitignore` 对应行一并清），用户确认后执行。
