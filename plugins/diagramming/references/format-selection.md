# 图格式选型

先确定「图要回答什么问题」，再选图类型，最后选格式。格式是表达手段，不是目标。

## 图类型 → 推荐格式

| 图类型 | 首选 | 备选 | 说明 |
| --- | --- | --- | --- |
| 业务流程 / 决策路径 | Mermaid flowchart | Graphviz DOT | 小图用 Mermaid，多分支/稠密用 DOT |
| 时序 / 服务调用 | Mermaid sequence | 拆场景多图 | 参与方 ≤10 用 Mermaid；>10 拆场景多张图 |
| 状态机 / 生命周期 | Mermaid state | Graphviz DOT | 状态多、分支复杂用 DOT |
| ER / 数据模型 | Mermaid erDiagram | Graphviz DOT | 域内 ≤8 表；跨域总览用 DOT |
| 类图 / 组件图 | Mermaid class | Graphviz DOT | 简单类图用 Mermaid；组件/结构总览用 DOT |
| 部署 / 运行时拓扑 | Graphviz DOT | Mermaid flowchart | 分层：入口 → 应用 → 数据；简单部署用 Mermaid |
| 依赖 / 影响 / 血缘 | Graphviz DOT | — | 稠密关系、需要布局控制 |
| 时间线 / 路线图 | Mermaid timeline / gantt | Markdown 表格 | 阶段与顺序 |
| 用户旅程 | Mermaid journey | Markdown + 小图 | 体验阶段、触点、情绪 |
| 思维导图 / 组织图 | Mermaid mindmap / DOT | — | 小图 Mermaid，大图 DOT |
| C4 系统上下文/容器/组件 | Structurizr DSL | DOT | 语义归 architecture 插件 |
| 可编辑交付 | Draw.io | — | 仅用户明确要求时 |

## 格式决策规则

- **默认先问「要不要长期维护」**：需要维护 → 文本源（Mermaid / DOT / Structurizr DSL）；一次性截图由文本源导出。
- **Markdown 原生优先**：图要嵌在 README/文档里且规模小 → Mermaid。
- **稠密、多分支、需要过滤/布局控制** → Graphviz DOT。
- **需要严格 UML 语义**（类、组件、时序的严格表示）→ 本仓无 PlantUML 收录工具：简单类图用 Mermaid、结构总览用 DOT，严格语义缺口如实告知用户。
- **C4 语义明确** → Structurizr DSL，语义建模交给 `architecture:c4-modeling`。
- **需要人工继续编辑** → Draw.io，仅明确要求时。
- **不产二进制图片作为唯一产物**：PNG/SVG 是导出物，源文件必须保留。
- **一张图一个问题**：超过约 25 个节点或语义混杂时拆图 + 索引。

## 规模阈值

| 图 | 建议上限 | 超出后 |
| --- | --- | --- |
| Mermaid flowchart | ~15 节点 | 换 DOT 或拆图 |
| Mermaid sequence | ~10 参与方 | 拆场景为多张图 |
| Mermaid ER | ~8 实体 | 按域拆 + 总览图 |
| DOT | ~25 节点/图 | 分簇 + 拆图 |
| 任何图 | 一屏不可读 | 拆图 + 索引 |

## 边界

| 需求 | 归谁 |
| --- | --- |
| 数据图表、仪表盘、统计可视化 | dataviz |
| UI 线框、视觉设计、设计系统 | product-design / ui-ux-pro-max / frontend-design |
| C4、架构语义、证据模型、架构评审 | architecture |
| 代码结构、调用关系、影响半径查询 | code-review-graph |
| 通用图格式、布局、交付 | 本插件 |

## 选型反模式

- 用户说「画个图」就直接选最熟悉的格式，没有先问图要回答什么。
- 小图用 DOT 过度工程，大图用 Mermaid 挤成一团。
- 把 C4 语义硬画成 DOT，失去可维护模型。
- 把数据图表当软件图，或反过来。
- 只交付 PNG，没有源文件。
