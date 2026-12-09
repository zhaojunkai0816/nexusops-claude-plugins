# Graphviz DOT 工作流(graphviz)

把稠密关系(依赖、调用、影响、部署、血缘、风险、多分支流程)转成布局可控、可过滤、可复用的 DOT 源文件。

适用:关系稠密、节点多、需要分簇/过滤/布局控制;依赖图、影响图、调用图、部署/运行时图、数据血缘、风险地图、多分支流程图。

不适用:小规模 Markdown 内嵌图(走 [mermaid.md](mermaid.md));C4 语义模型;数据图表;UI 设计。

## 按阶段读

- 格式拿不准或怀疑 DOT 不合适 → [../SKILL.md](../SKILL.md)「图类型选型」。
- 节点超过约 25、需要布局/分簇调优 → [../SKILL.md](../SKILL.md)「可读性与布局」。
- 需要导出 SVG/PNG 或工具缺失 → [delivery-recipes.md](delivery-recipes.md)。
- 首次出某类场景图(依赖/影响/部署/血缘/风险) → 读本文「场景模板」节。

一屏内、无分簇、格式已定的简单小图:以上都不必读,直接按下方核心规则出图。

## 核心规则

1. 一图一问:依赖、影响、部署、风险不混画。超过约 25 个节点先拆图 + 索引。
2. 稳定 ID + 可读标签:`node_id [label="业务语言"]`。ID 用于引用与 diff,label 给人读。
3. 形状编码类型:人/系统/服务/模块/数据库/队列/外部系统/基础设施用不同 shape/color,并在图例说明。
4. 边标签写关系:calls / reads / writes / publishes / subscribes / deploys-to / owns / depends-on / routes-to。不要把句子塞进边标签。
5. 边界用 cluster:系统、团队、信任域、网络、环境用 `subgraph cluster_*` 标注。
6. 稠密图默认 `rankdir=TB`。`rankdir=LR` 只用于短线性血缘/流量/服务路径且宽度可控。
7. 确定性对齐:推断节点/边用虚线 + 标签 `inferred`。未知区域单独成簇或标 `unknown`。
8. 图源落盘:`.dot` 文件必须写入磁盘,回复只引用路径。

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

## 场景模板

依赖图：

```dot
digraph deps {
  rankdir=TB;
  graph [fontname="Helvetica", nodesep=0.4, ranksep=0.6];
  node  [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge  [fontname="Helvetica", fontsize=10];
  subgraph cluster_a { label="域 A"; a1 [label="服务 A1"]; a2 [label="服务 A2"]; }
  subgraph cluster_b { label="域 B"; b1 [label="服务 B1"]; }
  a1 -> a2 [label="calls"];
  a1 -> b1 [label="calls (HTTP)"];
  b1 -> a2 [label="depends-on", style=dashed];
}
```

业务流：

```dot
digraph flow {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge [fontname="Helvetica", fontsize=10];
  start [label="提交", shape=ellipse, fillcolor="#FFF4E5"];
  ok    [label="完成", shape=ellipse, fillcolor="#E8F5E9"];
  fail  [label="失败/补偿", style="dashed"];
  start -> step1 [label="请求"];
  step1 -> step2 [label="成功"];
  step2 -> ok;
  step1 -> fail [label="校验失败"];
  step2 -> fail [label="超时/失败"];
}
```

部署拓扑：

```dot
digraph deploy {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  subgraph cluster_env { label="prod"; lb [label="LB"]; api [label="API"]; db [label="DB", shape=cylinder]; }
  ext [label="外部网关", style="dashed"];
  lb -> api [label="HTTPS"];
  api -> db [label="SQL"];
  api -> ext [label="HTTPS"];
}
```

风险/债务地图：

```dot
digraph risk {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  api [label="订单 API", color="#C62828", penwidth=2];
  db  [label="订单库", shape=cylinder, color="#EF6C00", penwidth=2];
  legacy [label="遗留批处理", style="dashed", color="#C62828"];
  api -> db [label="高风险：共享库"];
  legacy -> db [label="隐藏写入"];
}
```

用颜色/线宽表达风险等级，图例说明。不要用颜色表达未定义的语义。

数据血缘：

```dot
digraph lineage {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  src [label="订单事件", shape=note];
  raw [label="原始存储", shape=cylinder];
  mart [label="宽表", shape=cylinder];
  bi [label="BI"];
  src -> raw [label="writes"];
  raw -> mart [label="transform"];
  mart -> bi [label="reads"];
}
```

## 可读性决策

| 情况 | 做法 |
| --- | --- |
| 节点 > 25 | 按域拆图 + 索引图 |
| 关系 > 60 | 分簇 + 过滤(只画跨域边 / 只画某类边) |
| 图很长很宽 | 先 `rankdir=TB`,再调 `nodesep` / `ranksep` |
| 短线性链 | 可用 `rankdir=LR`,宽度可控 |
| 标签太长 | 节点用短名,详情放说明文档；必要时 `\n` 换行 |
| 需要强调路径 | 用 `color` / `penwidth` 高亮,不新增语义 |
| 推断关系 | `style=dashed`,标签标 `inferred` |
| 未知区域 | 单独 cluster 或节点标 `unknown` |

## 语法陷阱

- 有向图边用 `->`,无向图用 `--`,不能混。
- 节点/子图 ID 含空格或特殊字符时加双引号。
- `subgraph cluster_*` 名称以 `cluster` 开头才会渲染成框。
- HTML-like label 用 `<...>`,注意闭合与转义。
- 属性列表用 `[key=value, key2=value2]`。
- 交付前若已装 graphviz,跑 `dot -Tcanon file.dot > /dev/null` 做语法检查。

## 产物

- `<view>.dot`(落盘)。
- `<view>.summary.md`:范围、图例、证据强度、未知项、如何读。
- 可选导出 SVG/PNG(见 [delivery-recipes.md](delivery-recipes.md))。

## 自查补充

交付前跑 [../SKILL.md](../SKILL.md)「产物前自查」,另确认:

- [ ] 一图一问,没有混合语义。
- [ ] 图例解释形状/颜色/线型。
- [ ] 稠密图默认 `rankdir=TB`,`LR` 有明确理由。
- [ ] 推断与未知有视觉区分。
- [ ] 能校验时已做语法检查。
