# 工作流详版（六大工作流 + 接入自理 + Prompts 模板）

## 通用 token 效率规则（所有工作流共用）

- 一切图谱任务的第一个调用是 `get_minimal_context_tool(task="<任务>")`。
- 接受 `detail_level` 的工具默认传 `"minimal"`，不够再升 `"standard"`。
- 定向 `query_graph_tool`（callers_of 单点）优于宽泛列表（list 全量）。
- 预算：单任务约 **5 次图谱调用、800 token 图谱输出**；列表工具全有界，`*_total`/`truncated` 报全量。
- **图谱缩小范围，不替代读码**——动手前 Read 实现与其测试。

## 工作流一：接入与建图维护（agent 自理全流程）

### 检测与确认

检测四信号：

- MCP 工具列表里没有 `mcp__code-review-graph__*`
- `which code-review-graph` 空
- `.mcp.json` 无 `code-review-graph` 条目
- `list_graph_stats_tool` 无图/0 节点

任一命中 → **AskUserQuestion 问用户「要我接入 CRG 代码图谱吗」**（附收益一句话：结构化查询找调用链/影响面，token 省 ~65x）。确认后走下面五步，一步不甩给用户；不确认 → Grep/Read 干活。

### 五步自理

> **Windows 提示**：本文件 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

1. **装 CLI**（未装时）：`uv tool install code-review-graph`（无 uv 则 `pip install --user code-review-graph`），`which code-review-graph` 验证。团队既有装法是 uvx 直跑（`.mcp.json` 用 `uvx code-review-graph serve`），此时 CLI 可能不在 PATH——用 `uvx code-review-graph --version` 验证可用性即可，register/build 也用 `uvx code-review-graph ...` 前缀。
2. **配 `.mcp.json` + `.mcp.json.example`**（python3 最小 merge，只加不删）。`.mcp.json` **不进 git**（确认项目 `.gitignore` 含 `.mcp.json`，没有就补一行）；同时写/更新 **`.mcp.json.example` 样板进 git**——团队成员照抄改名即可。command 直接用 `uvx`（Claude Code / ZCode 都按 PATH 解析），**不写绝对路径、不写 wrapper**：

   ```json
   "code-review-graph": {
     "command": "uvx",
     "args": ["code-review-graph", "serve"],
     "type": "stdio"
   }
   ```

   要求 `uvx` 在 PATH。GUI 应用启动时若 PATH 不含 `~/.local/bin`，把**本机** `.mcp.json`（gitignore）的 command 临时改成绝对路径即可，不要提交。已有条目（无论形状）不覆盖，只校验 command 不是机器私有绝对路径（是则提示改本地）。merge 用 python3 `json` 读改写回 + round-trip 校验；文件不存在则新建。
   - 改完须重载会话才生效。
   - `.claude/settings.json` 的 `permissions.allow` 追加 `"mcp__code-review-graph"`（server 级一条放行全部图谱工具）。缺这步 subagent（后台/并行）调 CRG 的权限提示无法交互确认会被拒，agent 试一次就回退 Grep/Read，图谱形同虚设。
3. **register + build**（两步独立，缺一不可；register 只写注册表不建图，空库必须 build——update 建不了空图）：多仓工作区（sibling 多 git 仓）**每仓都做**；图谱各自在 `<子仓>/.code-review-graph/graph.db`。

   ```bash
   code-review-graph register <仓库绝对路径>            # 或 uvx code-review-graph register ...
   code-review-graph build --repo <仓库绝对路径>         # Java 多模块 1-3 分钟，React/Python 秒级
   ```
4. **写配置 + 装 git post-commit hook**（此后提交即自动增量更新，团队不用 daemon/PostToolUse）：
   - 项目根 `project.yaml` 的 `nexusops.code_review_graph` 补 `enabled: true`；多仓加 `repos` 目录名列表，仓库不在项目根下才写 `repo_root` / `workspace_root`（绝对路径放 `project.local.yaml`）。
   - 跑插件安装器：与本 skill 同插件，本 skill 目录**上两级**即插件根，`bash <插件根>/hooks/scripts/install-git-hooks.sh --yes`（幂等，经 CLI 读配置逐仓装；用户手动入口 `/code-review-graph:setup`）。
   - 拿不到安装器 → 直接拷 hook 脚本：`<插件根>/hooks/scripts/crg-git-post-commit.sh` 拷到各仓 `.git/hooks/post-commit` 并 `chmod +x`。
5. **验证**（全过才算接入成功）：每仓 `list_graph_stats_tool(repo_root=<绝对路径>)` 节点 >0、语言正确；`.mcp.json` 是本次新加的 → 提醒用户**重开会话/重载 MCP**（配置不热生效）。末尾给用户一张表：每仓路径/文件数/节点数/语言 + hook 状态。

### 日常维护

- **提交即更新**：post-commit hook 自动 `update --skip-flows`（~0.2s，签名+FTS）。未提交改动不进图。
- **查图前刷未提交改动**：`code-review-graph update --repo <path>` 或 MCP `build_or_update_graph_tool(repo_root=...)`（增量）。
- **换分支/rebase/大改集后**：`update --brief`（先增量再出风险面板）；怀疑图彻底不对 → `build --repo <path>` 全量重建。
- **删文件出图**：`code-review-graph forget <path> [--dry-run]`（免全量重建，自动修复引用/流/索引）。
- **想要流+社区数据**（hook 只更签名+FTS）：`code-review-graph postprocess` 或 MCP `run_postprocess_tool`。

## 工作流二：探索代码库（onboard / 找代码）

1. `get_minimal_context_tool(task="理解 <模块/系统> 的结构")`。
2. `get_architecture_overview_tool`（minimal 默认）拿社区结构 + 跨社区耦合警告。
3. `list_communities_tool(sort_by="size")` 找主要模块 → 对感兴趣社区 `get_community_tool(include_members=false)`。
4. `semantic_search_nodes_tool(query="<大概叫什么>")` 定位具体函数/类（有向量索引走语义，否则关键词）。
5. `query_graph_tool`：`children_of <文件>` 看文件里有什么；`callers_of`/`callees_of` 追关系；`imports_of`/`importers_of` 看依赖方向。
6. 理解动态链路：`list_flows_tool(sort_by="criticality")` → `get_flow_tool`（入口到目标的完整路径）。
7. 交接文档素材：`generate_wiki_tool`（每社区一页 markdown）。

先广（stats/架构）后窄（社区→符号→关系），不要一上来就 traverse 全图。

## 工作流三：调试排障（bug 定位）

1. `get_minimal_context_tool(task="<症状一句话>")`。
2. `semantic_search_nodes_tool` 找与症状相关的代码（报错类名/方法名/业务词）。
3. `query_graph_tool` 双向追链：`callers_of <疑似函数>`（谁触发）+ `callees_of`（它依赖谁）。
4. `get_flow_tool`（先 `list_flows_tool` 搜流名）拿触达路径——**入口就是 bug 被触发的地方**。
5. `detect_changes_tool(base="HEAD~N" 或 "origin/main")` 查近期改动是否引入（改动时间线 vs 症状出现时间）。
6. 拟修复前 `get_impact_radius_tool(changed_files=[<嫌疑文件>])` 评估改动波及面。
7. 定位后 **Read 实现与其测试**再动手；排障全流程方法论（严重度分轴/六步排查）用 `debug:debug-method`，本工作流只管图谱导航部分。

## 工作流四：变更审查（review-delta，未提交/最近改动）

1. `get_minimal_context_tool(task="审查当前改动")`。
2. `detect_changes_tool`（主入口）：风险分排序的受影响函数 + 测试缺口 + 受影响流/社区。churn（高频改动）风险默认含。
3. 需要流步骤明细 → `get_affected_flows_tool`；需要源码 → `get_review_context_tool`（图谱+按风险分配的源码片段，800 行预算）。
4. 高风险函数逐个 `query_graph_tool(pattern="tests_for", target=<函数>)` 核测试覆盖。
5. 输出按高/中/低风险分组：改了什么、影响要点、测试覆盖状态、建议修复 + 合并建议。给未测改动建议具体测试用例。

完整审查方法论（对抗性独立会话/精确 diff/双视角）用 `code-review:code-review-method`；本工作流是它「拿上下文」环节的图谱执行。

## 工作流五：PR/分支审查（review-pr）

1. `detect_changes_tool(base="origin/main")` —— 分支 ref 自动取 merge-base，正好等价 PR 的 Files changed。
2. `get_review_context_tool(base="origin/main", max_files=...)` 拿带源码的审查包。
3. `get_affected_flows_tool(base="origin/main")` 看关键业务路径是否被波及。
4. 顺带 `refactor_tool(mode="dead_code")` 查死代码引入；`get_knowledge_gaps_tool` 看波及处是否本就是无测试热点。
5. 输出风险评级（高/中/低）+ 各项证据（call site/流/缺口）+ merge 建议。

## 工作流六：安全重构

1. `get_minimal_context_tool(task="重构 <目标>")` 拿全局视角。
2. 摸依赖面：`get_impact_radius_tool(changed_files=[...])` + `get_affected_flows_tool` —— 波及大先想拆批。
3. 候选发现：`refactor_tool(mode="suggest")`（社区驱动的挪移/清理建议）、`mode="dead_code"`（无引用代码）、`find_large_functions_tool`（拆分候选）。
4. 改名：`refactor_tool(mode="rename", old_name=..., new_name=...)` → 检查返回 edit 列表（预览保存全量，截断只截显示）→ `apply_refactor_tool(refactor_id, dry_run=True)` 看 diff → **用户确认后** `dry_run=False` 落盘。
5. 落盘后 `detect_changes_tool` 复核实际影响与计划一致。

## MCP Prompts（5 个内建工作流模板）

MCP server 还注册了 5 个 prompt 模板（客户端支持 MCP prompts 时可直接调）：`review_changes`（提交前审查）、`architecture_map`（架构文档+Mermaid）、`debug_issue`（引导式排障）、`onboard_developer`（新人 onboarding）、`pre_merge_check`（PR 就绪检查+死代码）。Claude Code 不暴露 MCP prompts 入口时忽略即可——上述六大工作流已覆盖同等能力。

## 团队约定（与上游默认的差异）

- **图谱更新**：git post-commit hook（`update --skip-flows`），不用 daemon/watch、不装编辑器 PostToolUse hook——理由与时点语义见插件 README。
- **不跑 `code-review-graph install`**：它写的东西（`.claude/settings.json` hooks + 4 个英文 skill + pre-commit 风险摘要 hook）与我们的机制重复；MCP 配置由 agent 接入自理第 2 步最小 merge。存量清理见 [cli-and-faq.md](cli-and-faq.md) FAQ Q5。
- **多仓工作区**：`.mcp.json` cwd 是工作区根，serve 默认连根空库——一切查询显式传 `repo_root=<子仓绝对路径>`（取值看 `project.yaml` 的 `nexusops.code_review_graph.repos` 与 `workspace_root`，缺省项目根；仓外路径看 `project.local.yaml` 的 `env` KEY）。
