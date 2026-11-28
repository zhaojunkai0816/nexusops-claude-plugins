# 全局架构篇配方

> 要落/更新 `docs/architecture/` 全局架构篇或子系统蓝图时读本配方。路由与场景选择归 explore，本文给全局篇的执行细节：场景组合、最小视图、证据要求、图源落点与交付自查。

1. 选场景：有代码现状按 `architecture:system-modeling` 出证据模型。
   - 项目初始化或无代码的目标态按 `architecture:c4-modeling` 建模，节点 `state` 标 `proposed` / `target`。
2. 最小视图：L1 系统上下文 + L2 容器/模块，业务应用补 L0 业务能力与领域划分。
   - 一图一问，不把依赖、流程、部署、风险塞进同一张图。
3. 证据：节点与边带稳定 ID、`state`、`confidence`、`sourceRefs`（相对项目根）。
   - 未知项显式列出并给验证动作。
   - 图与正文确定性一致，未知不补成 happy path。
4. 图源落盘：按 `diagramming:diagram-format-selection` 选型，图源文件落 `docs/architecture/`，正文引用路径不内联全文。
   - 稠密、多分支用 `diagramming:graphviz-diagrams`，文档内嵌小型图用 `diagramming:mermaid-diagrams`。
5. 交付前：跑 [architecture-contract.md](architecture-contract.md) 的「产物前自查」。
   - 落点、准入、内容最低集合遵循项目文档地图，无项目约定时默认 `docs/architecture/`。

全局架构篇与 story 级技术 spec 是两层：全局篇跨需求长期演进，spec 只引用不复制。story 级决策、字段级 schema、批次计划、待确认点不进全局篇。
