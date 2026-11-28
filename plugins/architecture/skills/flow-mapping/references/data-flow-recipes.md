# 数据流与血缘配方

## 结构

数据对象 → 转换/处理 → 存储 → 消费方；标敏感度、保留期、所有者。

```dot
digraph lineage {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge [fontname="Helvetica", fontsize=10];

  source [label="订单事件", shape=note];
  ingest [label="摄取服务"];
  raw    [label="原始事件存储", shape=cylinder];
  clean  [label="清洗/聚合"];
  mart   [label="订单宽表", shape=cylinder];
  bi     [label="BI 报表", shape=box, style="dashed"];
  api    [label="订单查询 API"];

  source -> ingest [label="publishes"];
  ingest -> raw [label="writes"];
  raw -> clean [label="reads"];
  clean -> mart [label="writes"];
  mart -> bi [label="reads"];
  mart -> api [label="reads"];
}
```

## 标注

- 数据对象与字段级敏感度（PII、支付、凭据）。
- 所有者与保留期。
- 转换逻辑：清洗、聚合、脱敏、加密。
- 批处理窗口/延迟要求。
- 数据质量校验与失败处理。
- 跨租户/跨信任边界的数据移动。

## 规则

- 不把 ETL 图与业务流混画，需要时分开。
