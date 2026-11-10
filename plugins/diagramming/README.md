# diagramming

通用图格式、布局与交付方法论（纯方法论，无 agent / hook）。管「用什么格式画、怎么画得可读、怎么落盘与渲染」，不绑定具体业务领域；架构、数据库、产品、事故等场景插件按需引用。

## 组件

| Skill | 用途 |
| --- | --- |
| [`diagram-format-selection`](skills/diagram-format-selection/SKILL.md) | 图类型 → 格式选型路由（可手动 `/diagramming:diagram-format-selection`） |
| [`graphviz-diagrams`](skills/graphviz-diagrams/SKILL.md) | Graphviz DOT：稠密依赖、影响、部署、血缘、多分支流程图 |
| [`mermaid-diagrams`](skills/mermaid-diagrams/SKILL.md) | Mermaid：Markdown 原生的流程/时序/状态/ER/时间线/旅程小图 |
| [`drawio-delivery`](skills/drawio-delivery/SKILL.md) | 可选 Draw.io / diagrams.net 可编辑交付（仅明确要求时） |

共享参考在 [`references/`](references/)：格式选型矩阵、交付配方、可读性与布局。

## 边界

- **数据图表 / 仪表盘 / 统计可视化** → dataviz（不在本插件）；本插件管软件/系统/流程类图。
- **UI 线框 / 视觉设计 / 设计系统** → product-design、ui-ux-pro-max、frontend-design；本插件不做界面设计。
- **C4 / 架构语义建模 / 证据模型** → architecture 插件（`architecture:c4-modeling` 等）；本插件只提供格式与交付。
- **代码结构图谱 / 调用关系查询** → code-review-graph；本插件消费其结果出图，不重复解析代码。

## 交付方式

- 图源（`.dot` / `.mmd` / `.puml` / `.dsl` / `.drawio`）必须写成真实文件，不在聊天里内联全文；回复只引用路径。
- 渲染是可选增强：已装 graphviz 用 `dot -Tsvg`；已装 structurizr-cli 用 `export`；Mermaid 由 Markdown 渲染器显示；Draw.io 仅在明确要求时走可选 MCP。
- 图源文件落点跟随调用方插件或项目文档地图；无约定时与说明文档同目录。渲染工具缺失只降级、不阻塞。

## 可选依赖

| 工具 | 用途 | 缺失时 |
| --- | --- | --- |
| graphviz（`dot`） | DOT → SVG/PNG | 保留 `.dot` 源文件 |
| structurizr-cli | Structurizr DSL 校验/导出 | 保留 `.dsl` 源文件 |
| `mmdc`（Mermaid CLI） | 批量导出 Mermaid | Mermaid 由 Markdown 渲染器显示 |
| Draw.io MCP | 可编辑 `.drawio` 交付 | 交付 `.drawio` 源文件或改用 DOT/Mermaid |

## 安装

```text
/plugin install diagramming@nexusops-plugins
```
