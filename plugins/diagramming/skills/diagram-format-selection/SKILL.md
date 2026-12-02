---
name: diagram-format-selection
description: "通用图格式选型与交付路由。当用户要「画流程图/时序图/状态图/ER 图/类图/组件图/部署图/依赖图/时间线/用户旅程/思维导图」，或问「用什么格式画图、Mermaid 还是 Graphviz、DOT/PlantUML/Draw.io 怎么选、图怎么落盘/渲染」时使用。"
user-invocable: true
---

# 图格式选型路由

先确定图要回答什么问题，再选图类型与格式。不要从最熟悉的格式倒推问题。

## 共享门

按当前阶段命中才读，不无脑全量加载。

- [format-selection.md](../../references/format-selection.md)：
  格式未定、要查规模阈值或图类型对应格式时读，只做路由、格式已定则跳过。
- [readability-and-layout.md](../../references/readability-and-layout.md)：
  出图阶段判断布局、视觉编码、可读性时读，只做选型不读。
- [delivery-recipes.md](../../references/delivery-recipes.md)：
  要落盘、导出或渲染降级时读，只回选型建议不生成文件则跳过。

只给选型结论、不落盘不出图：三份都不必读。

## 路由表

| 图要回答 | 走哪个 skill |
| --- | --- |
| 业务流程、分支、失败路径 | `diagramming:mermaid-diagrams` |
| 服务调用时序 | `diagramming:mermaid-diagrams` |
| 状态迁移 | `diagramming:mermaid-diagrams` |
| 数据模型、表关系 | `diagramming:mermaid-diagrams` |
| 类图、组件结构 | `diagramming:mermaid-diagrams` |
| 部署、运行时拓扑 | `diagramming:graphviz-diagrams` |
| 依赖、影响、血缘 | `diagramming:graphviz-diagrams` |
| 时间线、甘特、路线 | `diagramming:mermaid-diagrams` |
| 用户旅程 | `diagramming:mermaid-diagrams` |
| 概念发散、组织关系 | `diagramming:mermaid-diagrams` |
| 人工继续编辑 | `diagramming:drawio-delivery`（明确要求时） |
| C4 上下文、容器、组件 | `architecture:c4-modeling` |

关系稠密或需要布局控制时改用 `diagramming:graphviz-diagrams`。规模阈值与超限动作（拆图或换 DOT）见 [format-selection.md](../../references/format-selection.md)「规模阈值」节。

## 工作流

输入：图的目的（支持什么决策）、受众、投屏处（README 内嵌 / 独立文档 / 静态导出）。输出：格式选型结论（图类型 + 格式 + 理由）与落盘路径。

1. 明确问题与受众：图支持什么决策、谁看、范围多大。
2. 按路由表选 skill，一个问题一张图。
3. 格式未定时读 [format-selection.md](../../references/format-selection.md) 的图类型与规模阈值定格式。
4. 交给对应 skill 出图，本 skill 只路由，不写具体语法。
5. 交付：图源落盘 + 摘要 + 未知项，渲染按 [delivery-recipes.md](../../references/delivery-recipes.md) 降级。

## 选型反模式

- 说「画个图」就挑最熟的格式：没先定问题，图答错问题，返工重画。
- 小图用 DOT 过度工程、大图用 Mermaid 硬塞：规模与格式错配，图或难维护或不可读。
- C4 语义硬画成 DOT：失去可维护的架构模型，图与语义脱节。
- 数据图表当软件图，或反过来：用错工具，读者预期落空。
- 只交付 PNG：不可 diff、不可维护，源文件丢失后无法改。

## 输出

- 选型结论：图类型 + 格式 + 理由（一句话）。
- 对应 skill 的产物：图源 + 摘要。
- 用户只要建议时不强行生成文件，给选型与理由即可。
