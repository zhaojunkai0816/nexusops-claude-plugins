---
name: deployment-topology
description: 部署与运行时拓扑分析。当用户要「系统部署在哪、环境/集群/网络怎么组织、CI/CD 与发布路径、云资源/容器/实例/扩缩容、运行时边界、生产拓扑图」时使用。不要用于：逻辑系统结构（查 architecture:system-modeling）、服务调用/数据流（查 architecture:flow-mapping）、依赖影响（查 architecture:dependency-impact）、部署执行与运维操作（归 devops 插件 / devops-engineer）。
user-invocable: false
---

# deployment-topology —— 部署与运行时拓扑

回答：**系统在哪里运行、怎么连接、怎么发布和运维？** 部署/运行时拓扑与逻辑结构分开：一个服务可能有多环境、多区域、多集群、多副本、多网络、多发布路径。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

图用 `diagramming:graphviz-diagrams`；C4 Deployment 视图用 `architecture:c4-modeling`。

## 场景边界

用于：

- 环境划分（dev/staging/prod）与差异。
- 集群、节点、Pod、容器、实例、副本、扩缩容。
- 网络边界、入口、网关、负载均衡、服务发现、DNS、证书。
- CI/CD 流水线、制品、发布策略（蓝绿/金丝雀/滚动）、回滚路径。
- 云资源（计算/存储/队列/缓存/数据库/对象存储）与地域。
- 运行时依赖与运维边界（监控、日志、告警、备份）。

不用于：逻辑模块划分（`system-modeling`）、业务/调用流（`flow-mapping`）、依赖影响（`dependency-impact`）、实际部署操作（`devops` 插件）。

## 证据来源

- IaC：Terraform / Pulumi / CloudFormation / Helm / K8s manifests。
- CI/CD：pipeline 配置、发布脚本、制品仓库。
- 运行时：服务注册、部署清单、监控/日志配置、trace 中的服务名。
- 文档：runbook、ADR、架构文档、事故复盘。
- 云控制台/清单（用户提供时）；不凭记忆猜资源。

## 工作流

1. **定范围**：一个服务/一组服务/整个平台；哪些环境。
2. **收集证据**：先 IaC/CI，再运行时配置与文档；标出证据缺口。
3. **画拓扑**：环境 → 网络/集群 → 工作负载 → 数据/中间件 → 外部依赖；标入口、协议、方向。画图前必读 [references/deployment-topology-recipes.md](references/deployment-topology-recipes.md)（分层模板、DOT 示例、IaC↔运行时对照）。
4. **标发布路径**：代码 → 构建 → 制品 → 环境 → 发布策略 → 回滚。
5. **标运维边界**：监控、日志、告警、备份、权限/密钥管理归属。
6. **区分设计与实际**：IaC 声明的拓扑 vs 运行时观测到的拓扑，分别标注；不一致是 finding。
7. **交付**：拓扑图落盘 + 环境差异 + 证据强度 + 未知项。

## 拓扑图约定

- 环境用 cluster 或分层；不要把所有环境混在一张图。
- 节点类型：区域/网络/集群/工作负载/数据存储/队列/外部服务。
- 边标协议与方向：HTTPS、gRPC、SQL、Kafka、DNS、replication。
- 标信任边界与网络边界；跨边界连接要显眼。
- 标单点、共享资源、跨环境复用（如共用数据库）——这些是风险信号，但本 skill 只记录，评审交 `risk-review`。
- 稠密拓扑默认 `rankdir=TB`；分层（入口 → 应用 → 数据）优先。

## 规则

- **一个服务多实例/多环境**时，先画逻辑拓扑再画环境实例，不混。
- **IaC 与实际不一致**是 finding，不取其一掩盖。
- **不凭记忆补云资源**；没有证据的资源标 unknown 或省略。
- **不执行部署/改配置**；本 skill 只分析，操作归 `devops` 插件或运维角色。
- **敏感信息**：图中不写真实 IP/凭据/密钥；用占位符或环境名。

## 产物

- `deployment-topology.dot|mmd`：部署/运行时拓扑源（落盘）。
- `release-path.dot|mmd`：发布路径图（按需）。
- `deployment-summary.md`：环境、工作负载、网络、数据、发布、运维边界、IaC↔运行时差异、证据强度、未知项。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 环境与范围明确。
- [ ] 逻辑拓扑与环境实例没有混画。
- [ ] 发布路径与回滚有证据或标 unknown。
- [ ] IaC 与运行时差异已记录。
- [ ] 敏感信息已脱敏。
- [ ] 没有执行任何部署/配置变更。
