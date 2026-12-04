# 依赖与变更影响(dependency-impact)

回答:谁依赖谁?这个改动会影响什么?有没有环、越界、单点?

## 证据优先级

1. CRG 图谱:项目已建图谱时的首选确定性证据源。
   - 探索协议按 `code-review-graph:code-review-graph` 执行。
   - 图谱不可用(未建、权限拒绝)才回退 Grep、Read,并在产物注明降级范围。
2. 构建与配置:包清单、模块边界、服务注册、路由、IaC、CI 配置。
3. 代码与测试:import、调用、共享库、集成测试。
4. 文档:ADR、设计文档、所有权说明。

证据类型、节点/边字段与置信度按 [../SKILL.md](../SKILL.md)「证据模型」「证据与置信度」两节执行。

## 工作流

1. 定义分析对象:一个改动、一个模块、一个服务、一次重构,还是一次架构评审。范围决定深度。
2. 建依赖图,标方向、同步异步与协议。
   - 节点为模块、服务、包、数据存储。
   - 边为 depends-on、calls、imports、reads、writes、deploys-to。
   - 画图前读本文「依赖图」节,结构问题信号以该表为准。
   - 图用 `diagramming:diagram-method` 的 graphviz 视图,C4 容器关系按 [c4-modeling.md](c4-modeling.md)。
3. 查结构问题:环、分层越界、跨域直连、双向依赖、所有权错位、扇出异常、单点、跨信任边界依赖。
4. 算影响面:从改动点做正向与反向遍历,按「影响分层判据」定档,逐条落「影响登记格式」字段。
   - 已建图谱时,CRG 取证顺序读本文「变更影响分析」节。
5. 排优先级:按正确性风险、数据风险、部署风险、测试缺口排序,不按文件数量排序。
6. 给动作:每个高影响项给验证、回归、协调建议。
   - 不确定的影响标 unknown,配验证任务。
7. 交付:依赖图与影响图落盘,附影响清单与证据强度。

## 依赖图

DOT 模板：

```dot
digraph deps {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge [fontname="Helvetica", fontsize=10];

  subgraph cluster_web { label="前端"; web [label="Web 应用"]; }
  subgraph cluster_order { label="订单域"; order [label="订单服务"]; orderdb [label="订单库", shape=cylinder]; }
  subgraph cluster_pay { label="支付域"; pay [label="支付服务"]; paydb [label="支付库", shape=cylinder]; }
  subgraph cluster_shared { label="共享"; common [label="公共包"]; }

  web -> order [label="calls (HTTP)"];
  order -> pay [label="calls (gRPC)"];
  order -> orderdb [label="reads/writes"];
  pay -> paydb [label="reads/writes"];
  order -> common [label="imports"];
  pay -> common [label="imports"];
}
```

结构问题识别：

| 问题 | 信号 | 风险 |
| --- | --- | --- |
| 环 | A→B→A | 发布耦合、初始化顺序、测试困难 |
| 分层越界 | 低层依赖高层/跨层直连 | 架构约束失效 |
| 双向依赖 | 双方互调 | 边界模糊、难以独立演进 |
| 跨域直连数据库 | 服务直接读别人库 | 所有权破坏、schema 变更爆炸 |
| 扇出异常 | 一个节点大量出边 | 单点复杂、改动影响面大 |
| 共享库滥用 | 所有服务依赖同一个大包 | 隐式耦合、升级同步成本 |
| 所有权错位 | 代码归属与团队边界不一致 | 沟通与发布瓶颈 |

规则：

- 边标方向与关系类型，不画无向「相关」边。
- 模块粒度与问题匹配：看发布耦合用服务级，看代码耦合用模块级或包级。
- 依赖图不混业务流与部署图，需要时分开画。
- 环与越界有证据才报，命名推断标 low。
- 大图分簇：按域、团队、部署单元。
- 图例解释形状与线型。

## 影响分层判据

按可达性定档,不按对象类型平铺:

- 直接:1 跳可达的直接调用方或导入方,以及同一契约、表、部署单元的直接读写方。
- 间接:2–3 跳可达且路径无直接契约绑定的对象。
- 传递:超过 3 跳,或经数据 schema、事件、部署顺序、跨团队所有权传导的对象,按传导路径登记。
- 测试缺口不单列为层,作为独立字段登记,补测交 `tdd:tdd-method` 或 `autotest:test-design`。

## 影响登记格式

| 字段 | 说明 |
| --- | --- |
| 受影响对象 | 模块/服务/契约/表/部署单元 |
| 路径 | 从改动点到对象的跳数/调用链 |
| 类型 | 直接/间接/数据/部署/测试 |
| 风险 | 正确性/数据/发布/测试缺口 |
| 证据 | 图谱结果/文件:行/配置 |
| 动作 | 回归/契约核对/迁移评审/公告 |

排序规则(按序优先):

1. 公共契约与数据 schema 改动优先。
2. 跨信任与跨团队边界优先。
3. 测试缺口大的优先补测。
4. 部署顺序与回滚复杂的优先编排。

## 变更影响分析

项目已建 CRG 图谱时按本节顺序取证。未建图谱回退 Grep、Read 并注明降级范围，判据见「证据优先级」节。

1. `get_minimal_context_tool(task="影响面")`：显式 `repo_root`、`detail_level="minimal"`，deferred 先 ToolSearch。
2. `detect_changes_tool(base=...)`：取风险分、受影响函数、受影响流、测试缺口。
3. `get_impact_radius_tool(base=..., max_depth=2)`：取波及节点与调用点。
4. `get_affected_flows_tool(base=...)`：取受影响执行流。
5. `query_graph_tool` 按 `callers_of`、`importers_of`、`references_to` 逐符号确认。
6. `get_hub_nodes_tool` 与 `get_bridge_nodes_tool`：确认改动是否触达热点与桥。

## 规则

- 图与清单一致:每个高影响项都要能在图上找到路径,或注明是图外证据,因为找不到路径的影响项评审者无法复核。
- 不把文件数当影响面:一个公共契约改动可能比 50 个孤立文件更危险。
- 区分确认与推断:CRG 图谱只是已提交代码的结构证据。
- 未提交改动必须刷新图谱(`build_or_update_graph_tool`)或明确说明未覆盖,因为不刷新会把现状当成完整影响面。
- 测试缺口单列:不把「没测试」混成「没影响」,因为缺测试的对象同样要登记补测动作,否则下游误以为改动安全。
- 不越界:本视图只给影响与建议。修代码归开发角色,审查归 `code-review:code-review-method`。

## 产物

- `dependency-map.dot|mmd`:依赖图源(落盘)。
- `impact-map.dot|mmd`:影响路径图(落盘,按需)。
- `impact-report.md`:分析对象、依赖发现、结构问题、影响分层、测试缺口、优先级、验证动作、证据强度与未知项。
