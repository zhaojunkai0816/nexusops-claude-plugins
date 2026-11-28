# MCP 工具全量参考（30 个，CRG 2.3.9）

工具名以 MCP 实际注册为准（`mcp__code-review-graph__<name>`）。通用约定先行，逐工具只写增量。

## 通用约定

- **`repo_root`**：几乎每个工具都有，**显式传仓库绝对路径**（硬约束 1；唯一例外：`cross_repo_search_tool`/`list_repos_tool`）。
- **`base`**：接受 diff 基线的工具（detect_changes / get_review_context / get_impact_radius / get_minimal_context / get_affected_flows），分支 ref 解析为与 HEAD 的 merge-base；commit id / `HEAD~N` 原样；默认 `HEAD~1`。
- **`detail_level`**：接受的工具默认传 `"minimal"`，不够再 `"standard"`。
- **分页契约**（所有列表类工具）：默认值偏小，传 cap 参数（`max_results`/`limit`/`max_flows` 等）放宽到硬上限或收窄；截断必报告——响应带 `total` 或 `*_total`（未截断全量）+ `truncated: true`；cap 拒绝 <1 和布尔值。**分页/resolution 类参数为 2.3.8+ 增补**，旧版本（≤2.3.6）不存在，传了可能报参数错——`code-review-graph --version` 先确认。
- **`context_savings`**：review/impact 类响应可能带估算的 token 节省元数据，仅供参考。

## 一、核心与建图（5）

### `build_or_update_graph_tool`

```
full_rebuild=False | repo_root | base=None | postprocess="full"|"minimal"|"none"
recurse_submodules=None | embedding_provider=None + embedding_model=None（2.3.8+，成对传，刷新既有向量索引）
```

建图/增量更新二合一：图存在则增量（默认），`full_rebuild=True` 全量重解析。`postprocess`：`full`=流+社区+FTS，`minimal`=签名+FTS（快），`none`=裸解析。部分文件解析失败时 `status="partial"` 且 summary 点名文件（旧图行保留）。**何时用**：空图首建（full_rebuild=True）、把未提交改动刷进图（增量）、大重构后全量重建。首建走它前先想 `/code-review-graph:setup`（还管 register+hook）。

### `run_postprocess_tool`

```
flows=True | communities=True | fts=True | repo_root | embedding_provider/embedding_model（2.3.8+）
```

单独重跑后处理（流/社区/FTS）。**何时用**：`build --skip-postprocess` 之后补、或调了 `--skip-flows` 的增量更新后想要流/社区数据时。

### `embed_graph_tool`

```
repo_root | model | provider: local|openai|google|minimax|voyage
```

为节点算向量嵌入，启用 `semantic_search_nodes_tool` 的语义模式。local 需 `pip install "code-review-graph[embeddings]"`；云厂商走环境变量（README 有键名），默认打印外发警告（`CRG_ACCEPT_CLOUD_EMBEDDINGS=1` 消除）。换 provider/model 不会迁移旧向量，需重嵌。

### `list_graph_stats_tool`

```
repo_root
```

图谱统计：节点/边/文件/语言/最后更新时间。**何时用**：验证连通（传对 repo_root 没？）、建图后核对、诊断第一步。

### `get_docs_section_tool`

```
section_name: usage|review-delta|review-pr|commands|legal|watch|embeddings|languages|troubleshooting
```

读上游内嵌文档的某节（~百 token 级）。**何时用**：要官方原文的精确表述时；比 WebFetch 上游仓库快。

## 二、上下文与查询（5）

### `get_minimal_context_tool`

```
task="" | changed_files=None（缺省从 git 检测）| repo_root | base="HEAD~1"
```

**一切图谱任务的第一个调用**：图谱统计 + 风险分 + 按任务推荐的工具链，~100 token。传 `task` 描述你要干什么。

### `query_graph_tool`

```
pattern: callers_of|references_to|callees_of|imports_of|importers_of|children_of|tests_for|inheritors_of|file_summary
target: 节点名/全限定名/文件路径 | repo_root | detail_level | max_results=100（2.3.8+）
resolution: all|direct|unresolved（2.3.8+）
```

关系查询主力。`callers_of`/`callees_of`/`references_to` **一行一个 call site**（同一调用者多次调用出多行），行带 `call_site`（line，跨文件时带 file）；纯名字匹配出的行带 `target_resolution: "unresolved"`（同名歧义警告，换全限定名消歧）；响应带 `distinct_nodes` + `resolution_split`。

dotted 全限定名（`Details.QueryHandler.Handle`，2.3.9+ 走符号索引）最准。**陷阱**：target 只写短名可能命中多个同名符号——先 `semantic_search` 拿准名字再查。

### `traverse_graph_tool`

```
query（起点定位）| depth=3（1-6）| mode: bfs|dfs | token_budget=2000 | repo_root
```

自由图遍历：按 query 找起点，向外交 BFS/DFS，token 预算内收集邻域。**何时用**：不确定要哪种 pattern、想看「这块代码周围长什么样」时。

### `semantic_search_nodes_tool`

```
query | kind: File|Class|Function|Type|Test | limit=20 | repo_root | provider/model（复用嵌入时）
detail_level
```

语义搜节点：有匹配的向量索引走相似度，否则自动回落 FTS 关键词（2.3.9 起关键词也是分词 AND→OR 放宽，带 camelCase 切分与精确标识符加权）。**何时用**：只知道「大概叫什么/干什么」不知道确切名时。

### `find_large_functions_tool`

```
min_lines=50 | kind: File|Class|Function|Test | file_path_pattern（子串过滤）| limit=50 | repo_root
```

按行数找超大函数/类/文件。**何时用**：拆分候选、review 时点名肥函数。

## 三、变更分析（3）

### `detect_changes_tool`（代码审查主入口）

```
base="HEAD~1" | changed_files=None（缺省 git 检测）| include_source=False（片段共享 600 行预算）
max_depth=2 | repo_root | detail_level | max_results=25 / max_flows=20（2.3.8+）
```

把改动文件映射到受影响函数/流/社区 + 测试覆盖缺口 + 风险分与优先级。内嵌流只有元数据（要步骤明细用 `get_affected_flows_tool`）；`changed_functions_total`/`test_gaps_total`/`affected_flows_total` 报全量。churn（改动频率）风险默认含（MCP 端），git log 超时则 `churn_status: "unavailable"` 降级。

### `get_review_context_tool`

```
changed_files | max_depth=2 | include_source=True | max_lines_per_file=200（≤500）
repo_root | base="HEAD~1" | detail_level | max_results=100 / max_files=25（2.3.8+）
```

审查上下文包：影响分析 + 源码片段。文件按风险排序，800 行片段预算按 diff hunk（扩到完整定义）轮转分配，单文件 ≤40% 预算；`source_regions.incomplete` 标没装下的文件。**何时用**：要「图谱结构 + 真实源码」一把抓时（detect_changes 不带源码）。

### `get_impact_radius_tool`

```
changed_files | max_depth=2 | repo_root | base="HEAD~1" | detail_level
resolution: all|direct（2.3.8+，direct=只看已绑定节点的调用）
```

纯波及面（BFS 深度可控）。一跳受影响节点带 `call_site`/`call_site_count`；`unresolved_call_sites` 计「点名了改动符号但从未绑定」的调用处——**空 radius 不等于无影响**，先看这个计数。

## 四、执行流（3）

### `list_flows_tool`

```
sort_by: criticality|depth|node_count|file_count|name | limit=50（≤200）
kind（入口类型过滤，如 "Test"/"Function"）| repo_root | detail_level
```

列执行流（入口→…的调用链），按 criticality 排序即业务关键路径在前。

### `get_flow_tool`

```
flow_id | flow_name（部分匹配；给了 id 则忽略）| include_source=False
repo_root | max_steps=50（≤200）/ max_source_lines=400（≤2000，共享）（2.3.8+）
```

单条流全路径（每步函数名/文件/行号）。`include_source=True` 每步带片段（贵，慎用）。**何时用**：调试找「bug 从哪个入口被触达」、理清一条业务链路。

### `get_affected_flows_tool`

```
changed_files | base="HEAD~1" | repo_root | detail_level | max_flows=50（2.3.8+）
```

改动波及哪些流。standard 模式带完整 steps（可见流上限 25、共享 400 步预算）；minimal 只要元数据（上限 500）。

## 五、社区（3）

### `get_architecture_overview_tool`

```
repo_root | detail_level="minimal"（默认即 minimal）| max_results / max_members（2.3.8+）
```

社区结构架构总览 + 跨社区耦合警告。minimal 每对社区一行（默认就省 token）。

### `list_communities_tool`

```
sort_by: size|cohesion|name | min_size=0 | repo_root | detail_level
max_results=50 / max_members=10（2.3.8+；size 报真实成员数，members_truncated 标截断）
```

列模块簇（Leiden 社区检测或按文件分组）。onboard 理解模块划分用。

### `get_community_tool`

```
community_name（部分匹配）| community_id | include_members=False | repo_root | max_members=25
```

单社区详情（大小/内聚度/主导语言/成员）。

## 六、架构健康（5）

### `get_hub_nodes_tool`

```
top_n=10（≤100）| repo_root | detail_level（minimal=名/类型/度数）
```

最高连接度节点（改动波及面最大处）。审查重点盯防对象。

### `get_bridge_nodes_tool`

```
top_n=10（≤100）| repo_root | detail_level
```

桥节点（betweenness 高，断则多区域失联；>5000 节点用采样近似）。

### `get_knowledge_gaps_tool`

```
repo_root | max_per_category=15（≤50）| detail_level（minimal 去 file 路径）
```

结构弱点：孤立节点/薄社区（<3 成员）/无测试热点/单文件社区。

### `get_surprising_connections_tool`

```
top_n=15（≤100）| repo_root | detail_level
```

复合意外分排序的「不该有却有」的耦合（跨社区/跨语言/测试边界外等）。

### `get_suggested_questions_tool`

```
repo_root
```

由图谱自动生成值得问的审查问题（桥该有测试吗/意外耦合为何存在…）。没头绪时来一发。

## 七、重构（2）

### `refactor_tool`

```
mode: rename|dead_code|suggest | old_name/new_name（rename）| kind/file_pattern（dead_code）
repo_root | max_results / detail_level（2.3.8+）
```

改名预览（返回 edit 列表 + `refactor_id`）/ 死代码检测（无 caller/测试/import 且非入口）/ 社区驱动重构建议（挪错位的函数、删死代码）。**截断只截响应**——存的预览保全部 edit，apply 时应用全集。

### `apply_refactor_tool`

```
refactor_id | repo_root | dry_run=False | max_diff_files=25（2.3.8+）
```

应用预览（10 分钟有效）。**先 `dry_run=True` 看 diff，人确认了再落盘**。

## 八、Wiki 与多仓（4）

### `generate_wiki_tool`

```
repo_root | force=False
```

按社区生成 markdown wiki 到 `.code-review-graph/wiki/`（内容没变的页跳过）。onboard 交接文档素材。

### `get_wiki_page_tool`

```
community_name | repo_root | max_chars=20000（≤80000；total_chars 报全长）
```

读单个社区页（先 generate 过）。

### `list_repos_tool`

```
（无参数）
```

列全局注册表（`~/.code-review-graph/registry.json`）里所有仓。跨仓搜索前先看有哪些可搜。

### `cross_repo_search_tool`

```
query | kind | limit=20（每仓）| max_results=50（合并后，≤100）（2.3.8+）
repos: list[str]（2.3.9+，注册表别名/目录名，精确大小写敏感，可缩范围）
```

**唯一不需要 repo_root 的查询**：全注册表（或 `repos` 限定）联合混合搜索，结果带 repo 标注。别名匹配优先于目录名；没匹配上的名字进 `unknown`，多义名进 `ambiguous`。
