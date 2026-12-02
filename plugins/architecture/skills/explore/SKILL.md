---
name: explore
description: "当用户提出宽泛架构请求（看下这个系统/仓库的架构、画个架构图、梳理模块和边界、做架构评审、看部署拓扑、分析依赖影响、规划架构演进、补架构文档、写全局架构篇/项目架构蓝图、检查架构是否过期）或提到 C4、架构可视化、架构理解、系统建模时使用。"
user-invocable: true
---

# explore —— 架构请求路由

当用户提出宽泛架构请求时，先判断要回答哪个架构问题，再选场景 skill。图是表达手段，问题是入口。

## 强制共享门

首次路由时读：

- [architecture-contract.md](../../references/architecture-contract.md)
- [evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

后续场景 skill 若已加载这些参考，不重复读。

## 场景路由

| 用户的问题 | 场景 skill | 典型产物 |
| --- | --- | --- |
| 要产/更新 `docs/architecture/` 全局架构篇（有代码现状）？ | `architecture:system-modeling` | L0/L1/L2 视图 + 证据索引 |
| 要产/更新全局架构篇或子系统蓝图（无代码目标态）？ | `architecture:c4-modeling` | L0/L1/L2 视图 + 证据索引 |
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

1. 判定问题与范围：产品、系统、仓库、平台或某条链路？现状还是目标态？受众是谁？要支持什么决策？
   - 范围不清先问一句，不猜。
2. 按场景路由表选一个主场景 + 必要的基础 skill。
3. 执行细节按所选场景 skill 的工作流走：取证、证据模型、选图、交付都以该 skill 为准。
   - 取证先查 CRG 图谱，探索协议按 `code-review-graph:code-review-graph`。
   - 图谱不可用才回退 Grep/Read，并注明原因。
   - 图格式按 `diagramming:diagram-format-selection`。
   - 落点按 [architecture-contract.md](../../references/architecture-contract.md)。
4. 交付主场景产物与一份简短摘要：问题、范围、关键结论、证据强度、未知项与下一步。
5. 注明调用了哪些场景与基础 skill（技能透明）。

## 反模式

- 用户说要什么图就直接开画：先定要回答的架构问题，否则交付的图答非所问。
- 为显得全面把所有场景都跑一遍：产出没人读的文档，成本全落在维护。
- 用 DOT 硬画 C4 语义：失去可维护的 C4 模型，C4 语义走 `architecture:c4-modeling`。

## 全局架构篇（`docs/architecture/` 首篇）

要落/更新全局架构篇或子系统蓝图时，按上表路由到场景 skill，执行细节读 [全局架构篇配方](../../references/global-architecture.md)（场景组合、最小视图、证据要求、图源落点与交付自查）。
