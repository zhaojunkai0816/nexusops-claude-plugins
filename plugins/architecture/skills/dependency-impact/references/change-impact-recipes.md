# 变更影响分析配方

> 项目已建 CRG 图谱时按本配方顺序取证。未建图谱回退 Grep、Read 并注明降级范围，判据见 dependency-impact「证据优先级」节。

## CRG 取证顺序

项目已建图谱时：

1. `get_minimal_context_tool(task="影响面")`：显式 `repo_root`、`detail_level="minimal"`，deferred 先 ToolSearch。
2. `detect_changes_tool(base=...)`：取风险分、受影响函数、受影响流、测试缺口。
3. `get_impact_radius_tool(base=..., max_depth=2)`：取波及节点与调用点。
4. `get_affected_flows_tool(base=...)`：取受影响执行流。
5. `query_graph_tool` 按 `callers_of`、`importers_of`、`references_to` 逐符号确认。
6. `get_hub_nodes_tool` 与 `get_bridge_nodes_tool`：确认改动是否触达热点与桥。
