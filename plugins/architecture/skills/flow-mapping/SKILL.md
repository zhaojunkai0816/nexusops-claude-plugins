---
name: flow-mapping
description: 架构流程映射。当用户要「业务动作怎么走、服务调用链、事件/消息流、数据流/血缘、文件流、状态迁移、用户旅程、端到端链路图」时使用，重点标同步异步边界、所有权、延迟、失败路径与数据敏感度。不要用于：依赖关系与变更影响（查 architecture:dependency-impact）、部署拓扑（查 architecture:deployment-topology）、系统静态结构（查 architecture:system-modeling）、代码级审查（查 code-review:code-review-method）。
user-invocable: false
---

# flow-mapping —— 架构流程映射

回答：**某个东西如何在系统里流动？** 流动的可以是业务请求、API 调用、事件、批处理、数据对象、文件、状态转换或用户旅程。工作流共享，视图类型随流动种类变化。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

图格式：多分支/失败路径用 `diagramming:graphviz-diagrams`；小型时序草图用 `diagramming:mermaid-diagrams`；C4 Dynamic 视图用 `architecture:c4-modeling`。

## 场景边界

用于：

- 一条业务动作的端到端路径（下单、开票、审批、发布）。
- 服务/模块之间的同步调用链。
- 事件发布/订阅、消息队列、批处理链路。
- 数据从产生到存储、消费、归档的流动与血缘。
- 文件上传/下载/转换链路。
- 状态机转换与关键失败分支。
- 用户旅程与系统交互。

不用于：静态依赖图与影响分析（`dependency-impact`）、部署拓扑（`deployment-topology`）、系统结构（`system-modeling`）。

## 工作流

1. **定义流动对象与范围**：什么在流动（请求/事件/数据/状态）？起点、终点、成功判据？一条链路一个范围。
2. **收集证据**：入口 handler、路由、client、消息生产/消费、job、DB 读写、外部集成、trace、测试。项目已建 CRG 图谱时先用图谱，探索协议按 `code-review-graph:code-review-graph` 执行。
3. **画已确认路径**：节点/边带稳定 ID；边标 `sync/async`、协议、关系类型。
4. **补失败与边界**：超时、重试、补偿、幂等、死信、回滚、权限拒绝——有证据才画，没证据标 unknown。
5. **标所有权与敏感度**：谁拥有每一步的数据？跨信任/租户/网络边界在哪？敏感数据在哪出现、是否落盘/外发？
6. **区分设计态与运行态**：设计文档描述的链路 vs 实际 trace/日志确认的链路，分别标注。
7. **交付**：图源落盘 + 说明 + 未知/验证动作。

## 流动类型与视图

| 流动 | 视图重点 |
| --- | --- |
| 业务动作 | 参与者 → 入口 → 领域服务 → 存储/外部，含失败分支 |
| 服务调用 | 调用方/被调方、协议、同步异步、超时/重试 |
| 事件/消息 | 生产/消费、主题/队列、投递语义、顺序、死信 |
| 数据流/血缘 | 数据对象、转换、存储、消费者、保留期、敏感度 |
| 文件流 | 上传、校验、存储、转换、分发、清理 |
| 状态迁移 | 状态、事件、守卫条件、副作用、非法转换 |
| 用户旅程 | 用户步骤 → 前端路由 → API → 后端行为；UI 证据与后端证据分开 |

按流动种类加载对应配方，做哪类读哪份，不必全读：

- 业务动作 / 用户旅程 → [references/business-flow-recipes.md](references/business-flow-recipes.md)
- 服务调用 / 事件消息 → [references/service-call-recipes.md](references/service-call-recipes.md)
- 数据流 / 血缘 → [references/data-flow-recipes.md](references/data-flow-recipes.md)

## 规则

- **同步/异步不明写 unknown**，不猜。
- **边只写载荷与关系**，不写长句。
- **UI / fixture / 测试证据不冒充生产行为**：判定与标注细则见共享门 architecture-contract.md「图表确定性」节（已随加载门装载）；缺后端证据的步骤画 unknown，不接业务完成态标签。
- **失败路径有证据才画**；正文说未知的失败分支，图里标 unknown，不补 happy path。
- **敏感数据**：标出 PII/凭据/支付数据经过的节点与边；不确定时列为验证任务。
- **一张图一条链路**；跨链路对照另出索引或汇总图。

## 产物

- `<flow-name>.dot|mmd|dsl`：流程源文件（落盘）。
- `<flow-name>.summary.md`：范围、起点终点、同步异步、失败路径、所有权、敏感数据、证据强度、未知项。
- 需要时给 `docs/flows/<链路名>.md`（项目有该落点时），文头标 `设计稿` / `已校准（日期）`。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 一条链路一个范围，起点终点明确。
- [ ] 同步/异步、协议、关系类型已标。
- [ ] UI/测试/fixture 证据没有冒充后端行为。
- [ ] 失败路径与未知项没有被补成完整 happy path。
- [ ] 敏感数据路径已标或列为验证任务。
- [ ] 图源已落盘，引用路径正确。
