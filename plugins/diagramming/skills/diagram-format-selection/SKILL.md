---
name: diagram-format-selection
description: 通用图格式选型与交付路由。当用户要「画流程图/时序图/状态图/ER 图/类图/组件图/部署图/依赖图/时间线/用户旅程/思维导图」，或问「用什么格式画图、Mermaid 还是 Graphviz、DOT/PlantUML/Draw.io 怎么选、图怎么落盘/渲染」时使用。按图类型选格式，再交对应 skill 出图。不要用于：数据图表/仪表盘（dataviz）、UI 线框/视觉设计（product-design / ui-ux-pro-max / frontend-design）、C4/架构语义建模（architecture:c4-modeling）、代码结构图谱查询（code-review-graph:code-review-graph）。
user-invocable: true
---

# diagram-format-selection —— 图格式选型路由

当用户要画图但没说清格式，或问「用什么画」时，先确定**图要回答什么问题**，再选图类型与格式。不要从最熟悉的格式倒推问题。

## 强制共享门

首次路由时读：

- [../../references/format-selection.md](../../references/format-selection.md)
- [../../references/readability-and-layout.md](../../references/readability-and-layout.md)
- [../../references/delivery-recipes.md](../../references/delivery-recipes.md)

## 路由表

| 图要回答 | 图类型 | 走哪个 skill |
| --- | --- | --- |
| 业务怎么走、有哪些分支/失败路径 | 流程图 | `diagramming:mermaid-diagrams`（小图）/ `diagramming:graphviz-diagrams`（多分支稠密） |
| 谁在什么时候调用谁 | 时序图 | `diagramming:mermaid-diagrams`（≤10 参与方）；>10 参与方拆分多图或 `diagramming:drawio-delivery` 手绘（无 PlantUML 收录 skill） |
| 状态怎么迁移 | 状态图 | `diagramming:mermaid-diagrams`（小图）/ `diagramming:graphviz-diagrams` |
| 数据模型/表关系 | ER 图 | `diagramming:mermaid-diagrams`（≤8 实体）/ `diagramming:graphviz-diagrams`（跨域总览） |
| 类/组件结构 | 类图/组件图 | `diagramming:mermaid-diagrams`（简单类图）/ `diagramming:graphviz-diagrams`（组件/结构总览）；严格 UML 语义无 PlantUML 收录 skill，如实告知 |
| 部署在哪、怎么连 | 部署/拓扑图 | `diagramming:graphviz-diagrams` |
| 谁依赖谁、改动影响 | 依赖/影响图 | `diagramming:graphviz-diagrams` |
| 数据从哪来到哪去 | 血缘图 | `diagramming:graphviz-diagrams` |
| 阶段/路线/时间 | 时间线/甘特图 | `diagramming:mermaid-diagrams` |
| 用户经历哪些触点 | 用户旅程 | `diagramming:mermaid-diagrams` |
| 概念发散/组织关系 | 思维导图 | `diagramming:mermaid-diagrams`（小图）/ DOT |
| 要人工继续编辑 | 可编辑交付 | `diagramming:drawio-delivery`（仅明确要求） |
| C4 上下文/容器/组件 | Structurizr DSL | `architecture:c4-modeling`（语义建模不归本插件） |

## 工作流

判定入口——**输入**：图的目的（支持什么决策）、受众、投屏处（README 内嵌 / 独立文档 / 静态导出）；**输出**：格式选型结论（图类型 + 格式 + 理由）+ 落盘路径。

1. **明确问题与受众**：图要支持什么决策？谁看？范围多大？
2. **选图类型**：按上表；一个问题一张图。
3. **选格式**：按 [format-selection.md](../../references/format-selection.md) 的规模阈值与维护需求。
4. **交给对应 skill 出图**：本 skill 只路由，不写具体语法。
5. **交付**：图源落盘 + 摘要 + 未知项；渲染可选，按 [delivery-recipes.md](../../references/delivery-recipes.md) 降级。

## 边界

- **数据图表/仪表盘** → dataviz；本插件不做统计可视化。
- **UI 线框/视觉设计** → product-design、ui-ux-pro-max、frontend-design；本插件不做界面设计。
- **C4/架构语义、证据模型、架构评审** → architecture 插件；本插件只提供格式。
- **代码结构/调用关系查询** → code-review-graph；本插件消费其结果出图。

## 输出

- 选型结论：图类型 + 格式 + 理由（一句话）。
- 对应 skill 的产物（图源 + 摘要）。
- 如用户只需要建议，不强行生成文件；给选型与理由即可。

## 自查

- [ ] 先确定问题，再选格式。
- [ ] 规模与格式匹配（小图 Mermaid，大图 DOT）。
- [ ] 没有越界做数据图表/UI/C4 语义。
- [ ] 需要长期维护时给文本源，不只给 PNG。
- [ ] 交付按落盘与降级规则执行。
