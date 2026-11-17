# 变更影响分析配方

## CRG 取证顺序

项目已建图谱时：

1. `get_minimal_context_tool(task="影响面")` —— 显式 `repo_root`、`detail_level="minimal"`；deferred 先 ToolSearch。
2. `detect_changes_tool(base=...)` —— 风险分、受影响函数、受影响流、测试缺口。
3. `get_impact_radius_tool(base=..., max_depth=2)` —— 波及节点与调用点。
4. `get_affected_flows_tool(base=...)` —— 受影响执行流。
5. `query_graph_tool` 的 `callers_of` / `importers_of` / `references_to` —— 逐符号确认。
6. `get_hub_nodes_tool` / `get_bridge_nodes_tool` —— 改动是否触达热点/桥。

## 影响登记

| 字段 | 说明 |
| --- | --- |
| 受影响对象 | 模块/服务/契约/表/部署单元 |
| 路径 | 从改动点到对象的跳数/调用链 |
| 类型 | 直接/间接/数据/部署/测试 |
| 风险 | 正确性/数据/发布/测试缺口 |
| 证据 | 图谱结果/文件:行/配置 |
| 动作 | 回归/契约核对/迁移评审/公告 |

## 排序规则

1. 公共契约/数据 schema 改动优先。
2. 跨信任/跨团队边界优先。
3. 测试缺口大的优先补测。
4. 部署顺序/回滚复杂的优先编排。
5. 文件数量不作为优先级依据。
