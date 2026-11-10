---
name: graphviz-diagrams
description: Graphviz DOT 图基础。当用户要「Graphviz、DOT 图、依赖关系图、调用图、影响图、部署拓扑图、数据血缘图、风险地图、流程图（稠密/多分支）」，或需要把稠密架构关系转成可维护、可过滤、可 diff 的 DOT 源文件时使用。不要用于：C4 语义模型（查 architecture:c4-modeling）、Markdown 内嵌的小型时序图（Mermaid 即可）、代码级审查（查 code-review:code-review-method）。
user-invocable: false
---

# graphviz-diagrams —— Graphviz DOT 基础

把非 C4 的架构关系（依赖、流、部署、风险、血缘、影响）转成布局可控、可过滤、可复用的 DOT 源文件。

## 何时使用

- 关系稠密、节点多、需要分簇/过滤/布局控制。
- 依赖图、影响图、调用图、部署/运行时图、数据血缘、风险地图、多分支流程图。
- `system-modeling` / `dependency-impact` / `flow-mapping` / `deployment-topology` / `risk-review` 需要出图时。

不用于：C4 语义模型（用 `c4-modeling`）；**小规模**、Markdown 内嵌的序列/状态草图（Mermaid 更省事）。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- [../../references/diagram-formats.md](../../references/diagram-formats.md)
- [references/graphviz-scenarios.md](references/graphviz-scenarios.md)（场景模板与陷阱）

## 核心规则

1. **一图一问**：依赖、影响、部署、风险不混画。图超过约 25 个节点先拆图 + 出索引。
2. **稳定 ID + 可读标签**：`node_id [label="业务语言"]`；ID 用于引用与 diff，label 给人读。
3. **形状编码类型**：人/系统/服务/模块/数据库/队列/外部系统/基础设施用不同 shape/color，并在图例说明。
4. **边标签写关系**：calls / reads / writes / publishes / subscribes / deploys-to / owns / depends-on / routes-to；不要把句子塞进边标签。
5. **边界用 cluster**：系统、团队、信任域、网络、环境用 `subgraph cluster_*` 标注。
6. **稠密图默认 `rankdir=TB`**；`rankdir=LR` 只用于短线性血缘/流量/服务路径且宽度可控。
7. **确定性对齐**：推断节点/边用虚线或 `style=dashed` + 标签 `inferred`；未知区域单独成簇或标 `unknown`，不补成完整路径。
8. **图源落盘**：`.dot` 文件必须写入磁盘，回复只引用路径。

## DOT 骨架

```dot
digraph dependencies {
  rankdir=TB;
  graph [fontname="Helvetica", nodesep=0.4, ranksep=0.6];
  node  [shape=box, style="rounded,filled", fillcolor="#F5F7FA", fontname="Helvetica"];
  edge  [fontname="Helvetica", fontsize=10];

  subgraph cluster_orders {
    label="订单域";
    order_api [label="订单 API", shape=box];
    order_db  [label="订单库", shape=cylinder];
  }

  subgraph cluster_payments {
    label="支付域";
    payment_api [label="支付 API", shape=box];
    payment_db  [label="支付库", shape=cylinder];
  }

  order_api -> payment_api [label="calls"];
  order_api -> order_db [label="writes"];
  payment_api -> payment_db [label="writes"];
}
```

## 可读性决策

| 情况 | 做法 |
| --- | --- |
| 节点 > 25 | 按域拆图 + 索引图 |
| 关系 > 60 | 分簇 + 过滤（只画跨域边 / 只画某类边） |
| 图很长很宽 | 先 `rankdir=TB`，再调 `nodesep` / `ranksep` / 子图 |
| 标签太长 | 节点用短名，详情放说明文档 |
| 需要强调路径 | 用 `color` / `penwidth` 高亮，不新增语义 |
| 推断关系 | `style=dashed` + `label="... (inferred)"` |

## 语法陷阱

- 有向图边用 `->`，无向图用 `--`，不能混。
- 节点/子图 ID 含空格或特殊字符时加双引号。
- `subgraph cluster_*` 名称以 `cluster` 开头才会渲染成框。
- HTML-like label 用 `<...>`，注意闭合与转义。
- 交付前若已装 graphviz，跑 `dot -Tcanon file.dot > /dev/null` 做语法检查。

## 产物

- `<view>.dot`（落盘）。
- `<view>.summary.md`：范围、图例、证据强度、未知项、如何读。
- 可选导出 SVG/PNG（见 [delivery-recipes.md](../../references/delivery-recipes.md)）。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 一图一问，没有混合语义。
- [ ] ID 稳定、边端点存在、无悬空引用。
- [ ] 图例解释形状/颜色/线型。
- [ ] 稠密图默认 `rankdir=TB`，`LR` 有明确理由。
- [ ] 推断与未知有视觉区分。
- [ ] 源文件已落盘；能校验时已校验。
