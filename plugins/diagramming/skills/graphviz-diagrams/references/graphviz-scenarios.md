# Graphviz 场景模板与陷阱

## 1. 依赖图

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

## 2. 业务流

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

## 3. 部署拓扑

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

## 4. 风险/债务地图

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

## 5. 数据血缘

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

## 排版规则

| 情况 | 做法 |
| --- | --- |
| 稠密图 | `rankdir=TB`；`nodesep`/`ranksep` 调间距 |
| 短线性链 | 可用 `rankdir=LR`，宽度可控 |
| 多域 | `subgraph cluster_<name>`，名称必须以 `cluster` 开头 |
| 长标签 | 节点短名 + 说明文档；必要时 `\n` 换行 |
| 高亮路径 | `color` / `penwidth`，图例说明 |
| 推断关系 | `style=dashed` + 标签 `(inferred)` |
| 未知区域 | 单独 cluster 或节点标 `unknown` |

## 语法陷阱

- 有向 `->`、无向 `--` 不混用。
- 含空格/特殊字符的 ID 加双引号。
- `cluster_*` 前缀才会画框。
- HTML-like label `<...>` 注意闭合与转义。
- 属性列表用 `[key=value, key2=value2]`。
- 交付前已装 graphviz 时跑 `dot -Tcanon file.dot > /dev/null`。

## 交付检查

- [ ] 一图一问，未混合语义。
- [ ] 稳定 ID + 可读标签。
- [ ] 图例解释形状/颜色/线型。
- [ ] 稠密图 `rankdir=TB`。
- [ ] 推断/未知有视觉区分。
- [ ] 源文件落盘，可选 SVG 同目录。
