---
name: explore
description: 架构理解与可视化路由。当用户提出宽泛架构请求——「看下这个系统/仓库的架构、画个架构图、梳理模块和边界、做架构评审、看部署拓扑、分析依赖影响、规划架构演进、补架构文档、写全局架构篇/项目架构蓝图、检查架构是否过期」——或提到 C4、架构可视化、架构理解、系统建模时使用。按「架构问题」选最小场景组合，再选图格式。不要用于：代码级 diff 审查（查 code-review:code-review-method）、调试排障（查 debug:debug-method）、代码图谱工具本身怎么用（查 code-review-graph:code-review-graph）、技术 spec/API 契约/数据模型设计（归交付链架构与数据层方法论插件）。
user-invocable: true
---

# explore —— 架构请求路由

当用户提出宽泛架构请求时，先判断**用户要回答哪个架构问题**，再选场景 skill，最后选图格式。不要按「用户说要什么图」直接开工——图是表达手段，问题是入口。

## 强制共享门

首次路由时读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

后续场景 skill 若已加载这些参考，不重复读。

## 场景路由

| 用户的问题 | 场景 skill | 典型产物 |
| --- | --- | --- |
| 要产/更新 `docs/architecture/` 全局架构篇或子系统蓝图？ | 有代码现状 → `architecture:system-modeling`；无代码目标态 → `architecture:c4-modeling` | L0/L1/L2 视图 + 证据索引 |
| 这个系统/仓库/平台现在是什么结构？模块、边界、所有者、上下游？ | `architecture:system-modeling` | 现状证据模型 + 上下文/容器图 |
| 业务动作、服务调用、事件、数据、状态怎么流动？ | `architecture:flow-mapping` | 端到端链路图 + 失败路径 |
| 谁依赖谁？这个改动会影响什么？有没有环/越界？ | `architecture:dependency-impact` | 依赖图 + 影响面 |
| 部署在哪？环境、集群、网络、发布路径怎么组织？ | `architecture:deployment-topology` | 运行时/部署拓扑图 |
| 架构该怎么改？目标态是什么？迁移怎么切片排序？ | `architecture:evolution-planner` | 目标态差距 + 迁移路线 + ADR 候选 |
| 架构健康吗？哪里有风险/技术债？质量属性够不够？ | `architecture:risk-review` | 架构评审 + 风险登记 + 整改优先级 |
| 遗留系统看不懂、文档缺失、隐藏依赖多，怎么安全改？ | `architecture:legacy-discovery` | 低证据地图 + 验证动作 + 绞杀者路线 |
| 怎么向高管/产品/业务/运维/安全解释这套架构？ | `architecture:stakeholder-views` | 受众裁剪视图 + 摘要 |
| 架构文档/图是否过期？和代码/配置/ADR 是否一致？ | `architecture:architecture-health` | 一致性检查 + 过期清单 + diff |

基础 skill（按图格式调用，不单独路由）：

- C4 / Structurizr DSL → `architecture:c4-modeling`
- 稠密关系 / 大图 DOT → `diagramming:graphviz-diagrams`
- 可编辑 Draw.io（仅明确要求）→ `diagramming:drawio-delivery`

## 工作流

1. **明确问题与范围**：产品/系统/仓库/平台/某条链路？现状还是目标态？受众是谁？要支持什么决策？范围不清先问一句，不猜。
2. **收集证据**：项目已建 CRG 图谱时先查图谱，探索协议按 `code-review-graph:code-review-graph` 执行；再读 README、构建文件、路由、API、schema、IaC、ADR、测试。图谱不可用才回退 Grep/Read 并注明原因。
3. **选最小场景组合**：一个主场景 + 必要的基础 skill。不要为了显得全面把所有场景都跑一遍。
4. **出证据模型**：节点/边带稳定 ID、状态、置信度、`sourceRefs`；未知显式列出。
5. **选图**：按 `diagramming:diagram-format-selection` 选择；C4 语义用 `architecture:c4-modeling`，稠密关系用 `diagramming:graphviz-diagrams`。
6. **交付**：图源落盘 + 说明 + 证据索引 + 未知/验证动作；落点按 [architecture-contract.md](../../references/architecture-contract.md)。

## 全局架构篇（`docs/architecture/` 首篇）

要落/更新全局架构篇或子系统蓝图时，除上面的强制共享门外：

1. **选场景**：有代码现状按 `architecture:system-modeling` 出证据模型；项目初始化/无代码的目标态按 `architecture:c4-modeling` 建模，节点 `state` 标 `proposed` / `target`。
2. **最小视图**：L1 系统上下文 + L2 容器/模块；业务应用补 L0 业务能力/领域划分。一图一问，不把依赖/流程/部署/风险塞进同一张图。
3. **证据**：节点/边带稳定 ID、`state`、`confidence`、`sourceRefs`（相对项目根）；未知项显式列出并给验证动作；图与正文确定性一致，未知不补成 happy path。
4. **图源落盘**：按 `diagramming:diagram-format-selection` 选型——稠密/多分支用 `diagramming:graphviz-diagrams`，文档内嵌小型图用 `diagramming:mermaid-diagrams`；图源文件落 `docs/architecture/`，正文引用路径不内联全文。
5. **交付前**：跑 [architecture-contract.md](../../references/architecture-contract.md) 的「产物前自查」；落点/准入/内容最低集合同样遵循项目文档地图（无项目约定时默认 `docs/architecture/`）。

全局架构篇与 story 级技术 spec 是两层：全局篇跨需求长期演进，spec 只引用不复制；story 级决策/字段级 schema/批次计划/待确认点不进全局篇。

## 路由反模式

- 用户说「画个架构图」就直接画一张大图，没有先确定问题和范围。
- 把依赖、流程、部署、风险四类问题塞进同一张图。
- 用 DOT 硬画 C4 语义，失去可维护的 C4 模型。
- 只画 happy path，正文里的未知项没有进图。
- 把所有场景都跑一遍，产出十几份没人读的文档。

## 输出

- 主场景产物（模型/图/评审/计划，按所选场景）。
- 一份简短摘要：问题、范围、关键结论、证据强度、未知项与下一步。
- 明确注明调用了哪些场景/基础 skill（技能透明）。
