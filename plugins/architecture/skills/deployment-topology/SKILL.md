---
name: deployment-topology
description: "部署与运行时拓扑分析。当用户要「系统部署在哪、环境/集群/网络怎么组织、CI/CD 与发布路径、云资源/容器/实例/扩缩容、运行时边界、生产拓扑图」时使用。"
user-invocable: false
---

# deployment-topology —— 部署与运行时拓扑

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

图用 `diagramming:graphviz-diagrams`；C4 Deployment 视图用 `architecture:c4-modeling`。

## 证据来源

- IaC：Terraform、Pulumi、CloudFormation、Helm、K8s manifests。
- CI/CD：pipeline 配置、发布脚本、制品仓库。
- 运行时：服务注册、部署清单、监控与日志配置、trace 中的服务名。
- 文档：runbook、ADR、架构文档、事故复盘。
- 云控制台与资源清单（用户提供时）。

## 工作流

1. 定范围：圈定单个服务、一组服务或整个平台，以及要覆盖的环境。
2. 收集证据：先 IaC 与 CI/CD，再运行时配置与文档，标出证据缺口。
3. 画拓扑：按环境 → 网络与集群 → 工作负载 → 数据与中间件 → 外部依赖分层，标入口、协议、方向。画图前必读 [references/deployment-topology-recipes.md](references/deployment-topology-recipes.md)（分层模板、DOT 示例、IaC↔运行时对照）。
4. 标发布路径：代码 → 构建 → 制品 → 环境 → 发布策略 → 回滚。
5. 标运维边界：监控、日志、告警、备份、权限与密钥管理归属。
6. 区分设计与实际：分别标注 IaC 声明的拓扑与运行时观测到的拓扑。
7. 交付：拓扑图落盘，附带环境差异、证据强度与未知项。

## 拓扑图约定

- 环境用 cluster 或分层表达。
- 不把所有环境混在一张图。
- 节点类型：区域、网络、集群、工作负载、数据存储、队列、外部服务。
- 边标协议与方向：HTTPS、gRPC、SQL、Kafka、DNS、replication。
- 标信任边界与网络边界。
- 跨边界连接要显眼。
- 标单点、共享资源与跨环境复用（如共用数据库）。
- 风险信号只记录不评审，评审交 `architecture:risk-review`。
- 稠密拓扑分层排布（入口 → 应用 → 数据）优先。

## 规则

- 一个服务多实例或多环境时，先画逻辑拓扑再画环境实例，不混。
- IaC 声明的拓扑与运行时实际不一致是 finding，不取其一掩盖。
- 不凭记忆补云资源。
- 没有证据的资源标 unknown 或省略。
- 只分析不操作：不执行部署与配置变更，操作归 `devops:deploy` 或运维角色。
- 敏感信息：图中不写真实 IP、凭据与密钥，用占位符或环境名。

## 产物

- `deployment-topology.dot|mmd`：部署/运行时拓扑源（落盘）。
- `release-path.dot|mmd`：发布路径图（按需）。
- `deployment-summary.md`：环境、工作负载、网络、数据、发布、运维边界、IaC↔运行时差异、证据强度、未知项。

## 自查

- [ ] 环境与范围明确。
- [ ] 逻辑拓扑与环境实例没有混画。
- [ ] 发布路径与回滚有证据或标 unknown。
- [ ] IaC 与运行时差异已记录。
- [ ] 敏感信息已脱敏。
- [ ] 没有执行任何部署或配置变更。
