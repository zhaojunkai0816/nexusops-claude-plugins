# 部署拓扑配方

## 分层

```text
环境（dev/staging/prod）
└── 区域/网络
    └── 集群/主机
        ├── 工作负载（服务/任务/函数）
        ├── 数据与中间件（DB/缓存/队列/对象存储）
        └── 入口（网关/LB/DNS/证书）
```

## DOT 示例（单环境）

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

## IaC vs 运行时

| 来源 | 证明 |
| --- | --- |
| IaC（Terraform/Helm/K8s） | 声明的期望拓扑 |
| CI/CD | 发布流程与制品 |
| 运行时（服务注册/trace/监控） | 实际拓扑 |

两者不一致 → finding：列差异、证据、影响，不取其一掩盖。
