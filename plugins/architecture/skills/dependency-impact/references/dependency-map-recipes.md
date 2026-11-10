# 依赖图配方

## 结构

节点 = 模块 / 服务 / 包 / 数据存储；边 = depends-on / calls / imports / reads / writes / deploys-to。

```dot
digraph deps {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge [fontname="Helvetica", fontsize=10];

  subgraph cluster_web { label="前端"; web [label="Web 应用"]; }
  subgraph cluster_order { label="订单域"; order [label="订单服务"]; orderdb [label="订单库", shape=cylinder]; }
  subgraph cluster_pay { label="支付域"; pay [label="支付服务"]; paydb [label="支付库", shape=cylinder]; }
  subgraph cluster_shared { label="共享"; common [label="公共包"]; }

  web -> order [label="calls (HTTP)"];
  order -> pay [label="calls (gRPC)"];
  order -> orderdb [label="reads/writes"];
  pay -> paydb [label="reads/writes"];
  order -> common [label="imports"];
  pay -> common [label="imports"];
}
```

## 结构问题识别

| 问题 | 信号 | 风险 |
| --- | --- | --- |
| 环 | A→B→A | 发布耦合、初始化顺序、测试困难 |
| 分层越界 | 低层依赖高层/跨层直连 | 架构约束失效 |
| 双向依赖 | 双方互调 | 边界模糊、难以独立演进 |
| 跨域直连数据库 | 服务直接读别人库 | 所有权破坏、schema 变更爆炸 |
| 扇出异常 | 一个节点大量出边 | 单点复杂、改动影响面大 |
| 共享库滥用 | 所有服务依赖同一个大包 | 隐式耦合、升级同步成本 |
| 所有权错位 | 代码归属与团队边界不一致 | 沟通与发布瓶颈 |

## 规则

- 边标方向与关系类型；不画无向「相关」边。
- 模块粒度与问题匹配：看发布耦合用服务级，看代码耦合用模块/包级。
- 依赖图不混业务流/部署；需要时分开。
- 环与越界有证据才报；命名推断标 low。
- 大图分簇：按域/团队/部署单元。
- 图例解释形状与线型。

## 检查

- [ ] 粒度与问题匹配。
- [ ] 边有方向与类型。
- [ ] 环/越界/所有权问题有证据。
- [ ] 没有混入流程/部署语义。
- [ ] 大图分簇并有图例。
