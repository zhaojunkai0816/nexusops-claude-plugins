# 架构图格式选型

先按「架构问题」选场景 skill，再按本文件选图格式。格式是表达手段，不是场景。

## 选型表

| 场景 | 推荐格式 | 理由 |
| --- | --- | --- |
| 系统全景 / 上下文 / 容器 / 组件（C4） | **Structurizr DSL** | 可持续维护的 C4 语义源，多视图复用同一模型 |
| 稠密依赖、影响、调用、部署、风险、血缘图 | **Graphviz DOT** | 布局可控、适合大图与过滤、文本可 diff |
| 业务流、生命周期、集成链路、状态迁移 | **Graphviz DOT** | 分支与失败路径表达力强，默认 `rankdir=TB` |
| 小规模、Markdown 原生、快速沟通 | **Mermaid** | 嵌入 Markdown 即渲染，适合小型序列/状态草图 |
| 需要 UML 语义与既有工具链 | **PlantUML** | 时序图/类图/部署图生态成熟 |
| 需要人工编辑的交付物 | **Draw.io** | 仅在用户明确要求可编辑 `.drawio` 时使用 |
| 单张静态交付图 | **SVG** | 由 DOT/DSL 导出，不手写 SVG 作为唯一源 |
| 汇报/文档正文 | **Markdown / slides** | 图源引用 + 摘要说明，不把巨型图塞进正文 |

## 决策规则

- **默认先问「要维护吗」**：需要长期维护 → 文本源（Structurizr DSL / DOT / Mermaid）。只要一次性截图 → 可由文本源导出。
- **C4 语义明确时用 Structurizr DSL**：system landscape / context / container / component。不要用 DOT 硬画 C4 然后失去语义。
- **关系稠密、过滤需求强时用 DOT**：依赖、影响、部署、风险、血缘。
- **Mermaid 只用于小图**：节点多、分支多、需要布局控制时换 DOT。
- **Draw.io 不是默认交付**：用户没明确要 `.drawio` / diagrams.net / 可编辑图时，不用。
- **不产二进制图片作为唯一产物**：PNG/SVG 可由源文件导出，但源文件必须保留。
- **一张图一个问题**：图超过约 25 个节点或开始出现多套语义时，拆成多张聚焦图 + 一张索引。

## 格式与图类型速查

| 图类型 | 首选 | 备选 |
| --- | --- | --- |
| 系统上下文 | Structurizr DSL | DOT |
| 容器/组件 | Structurizr DSL | DOT |
| 模块依赖/分层 | DOT | Mermaid（小图） |
| 变更影响 | DOT | — |
| 业务流/状态机 | DOT | Mermaid（小图） |
| 服务调用/时序 | Mermaid sequence | PlantUML sequence |
| 数据血缘 | DOT | — |
| 部署拓扑 | DOT | PlantUML deployment |
| 风险/技术债地图 | DOT | Markdown 表格 |
| 干系人摘要 | Markdown + 1–2 张小图 | slides |

## 布局与可读性

- 稠密 DOT 默认 `rankdir=TB`；短线性血缘/流量路径可用 `rankdir=LR`，但宽度要可控。
- 超过一屏的图先分簇（cluster）+ 图例，再考虑拆图。
- 边标签只写关系类型与关键载荷，不写句子。
- 节点标签用业务语言；技术标识放 ID 或 `tooltip`/注释。
- 同一组图共用节点命名与配色，保证可对照。

## 交付

- 图源落盘为真实文件，回复只引用路径。
- 渲染命令与降级方式见 [delivery-recipes.md](delivery-recipes.md)。
- 不依赖任何专有预览器；Mermaid 由 Markdown 渲染器显示，DOT/DSL 由本地 CLI 或 CI 渲染。
