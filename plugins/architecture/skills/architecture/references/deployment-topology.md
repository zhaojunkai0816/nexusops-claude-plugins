# 部署与运行时拓扑(deployment-topology)

回答:系统部署在哪?环境、集群、网络、发布路径怎么组织?

## 证据来源

- IaC:Terraform、Pulumi、CloudFormation、Helm、K8s manifests。
- CI/CD:pipeline 配置、发布脚本、制品仓库。
- 运行时:服务注册、部署清单、监控与日志配置、trace 中的服务名。
- 文档:runbook、ADR、架构文档、事故复盘。
- 云控制台与资源清单(用户提供时)。

## 工作流

1. 定范围:圈定单个服务、一组服务或整个平台,以及要覆盖的环境。
2. 收集证据:先 IaC 与 CI/CD,再运行时配置与文档,标出证据缺口。
3. 画拓扑:按环境 → 网络与集群 → 工作负载 → 数据与中间件 → 外部依赖分层,标入口、协议、方向。
   - 画图前读本文「拓扑分层与模板」节(分层模板、DOT 示例、IaC↔运行时对照)。
4. 标发布路径:代码 → 构建 → 制品 → 环境 → 发布策略 → 回滚。
5. 标运维边界:监控、日志、告警、备份、权限与密钥管理归属。
6. 区分设计与实际:分别标注 IaC 声明的拓扑与运行时观测到的拓扑。
7. 交付:拓扑图落盘,附带环境差异、证据强度与未知项。

## 拓扑分层与模板

```text
环境（dev/staging/prod）
└── 区域/网络
    └── 集群/主机
        ├── 工作负载（服务/任务/函数）
        ├── 数据与中间件（DB/缓存/队列/对象存储）
        └── 入口（网关/LB/DNS/证书）
```

DOT 示例（单环境）：

```dot
digraph topology {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge [fontname="Helvetica", fontsize=10];

  subgraph cluster_edge { label="入口"; dns [label="DNS"]; lb [label="负载均衡"]; }
  subgraph cluster_app { label="应用集群"; api [label="订单 API"]; worker [label="异步 Worker"]; }
  subgraph cluster_data { label="数据"; db [label="订单库", shape=cylinder]; cache [label="缓存", shape=cylinder]; mq [label="消息队列", shape=cylinder]; }
  ext [label="支付网关", style="dashed"];

  dns -> lb -> api;
  api -> db [label="SQL"];
  api -> cache [label="get/set"];
  api -> mq [label="publish"];
  worker -> mq [label="consume"];
  worker -> db [label="SQL"];
  api -> ext [label="HTTPS"];
}
```

IaC vs 运行时：

| 来源 | 证明 |
| --- | --- |
| IaC（Terraform/Helm/K8s） | 声明的期望拓扑 |
| CI/CD | 发布流程与制品 |
| 运行时（服务注册/trace/监控） | 实际拓扑 |

两者不一致 → finding：列差异、证据与影响。

## 拓扑图约定

- 环境用 cluster 或分层表达。
- 不把所有环境混在一张图。
- 节点类型:区域、网络、集群、工作负载、数据存储、队列、外部服务。
- 边标协议与方向:HTTPS、gRPC、SQL、Kafka、DNS、replication。
- 标信任边界与网络边界。
- 跨边界连接要显眼。
- 标单点、共享资源与跨环境复用(如共用数据库)。
- 风险信号只记录不评审,评审进 [risk-review.md](risk-review.md)。
- 稠密拓扑分层排布(入口 → 应用 → 数据)优先。
- C4 Deployment 视图按 [c4-modeling.md](c4-modeling.md)。

## 规则

- 一个服务多实例或多环境时,先画逻辑拓扑再画环境实例,不混。
- IaC 声明的拓扑与运行时实际不一致是 finding,不取其一掩盖。
- 不凭记忆补云资源。
- 没有证据的资源标 unknown 或省略。
- 只分析不操作:不执行部署与配置变更,操作归 `devops:deploy` 或运维角色。
- 敏感信息:图中不写真实 IP、凭据与密钥,用占位符或环境名。

## 产物

- `deployment-topology.dot|mmd`:部署/运行时拓扑源(落盘)。
- `release-path.dot|mmd`:发布路径图(按需)。
- `deployment-summary.md`:环境、工作负载、网络、数据、发布、运维边界、IaC↔运行时差异、证据强度、未知项。

## 自查补充

交付前跑 [../SKILL.md](../SKILL.md)「产物前自查」,另确认:

- [ ] 环境与范围明确。
- [ ] 逻辑拓扑与环境实例没有混画。
- [ ] 发布路径与回滚有证据或标 unknown。
- [ ] IaC 与运行时差异已记录。
- [ ] 敏感信息已脱敏。
- [ ] 没有执行任何部署或配置变更。
