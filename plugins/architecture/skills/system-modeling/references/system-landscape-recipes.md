# 系统全景与上下文视图配方

## 全景 vs 上下文

| 视图 | 回答 | 范围 |
| --- | --- | --- |
| System landscape | 一组系统如何构成更大图景 | 多系统/平台级，不展开内部 |
| System context | 目标系统是谁在用、依赖哪些外部系统、边界在哪 | 单个系统，系统是一个盒子 |
| Container | 系统由哪些可部署/可独立拥有的单元组成 | 单个系统内部 |
| Component | 某容器内部构建块 | 单个容器内部 |

先 landscape 或 context，再按需下钻；不要从容器/组件开始画全景。

## 全景视图步骤

1. 列出系统/平台/产品线，标边界与所有权。
2. 标系统之间的主要关系（调用、数据交换、共享存储、事件）。
3. 标外部参与者与外部系统。
4. 标团队/组织边界（有证据时）。
5. 标未知区域。
6. 一张图一个视角：业务全景、集成全景、所有权全景分开。

## 上下文视图步骤

1. 目标系统画成一个盒子。
2. 列出人/角色（actor）。
3. 列出外部系统（支付、短信、对象存储、第三方 API）。
4. 标关系方向与协议。
5. 标系统边界与信任边界。
6. 内部容器/模块不出现在上下文图。

## DOT 示例（通用）

```dot
digraph context {
  rankdir=LR;
  graph [fontname="Helvetica"];
  node  [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge  [fontname="Helvetica", fontsize=10];

  customer [label="客户", shape=ellipse, fillcolor="#FFF4E5"];
  admin    [label="运营", shape=ellipse, fillcolor="#FFF4E5"];
  system   [label="订单平台", fillcolor="#E8F1FF", penwidth=2];
  payment  [label="支付网关", shape=box, style="dashed"];
  notify   [label="消息服务", shape=box, style="dashed"];

  customer -> system [label="下单/查询"];
  admin    -> system [label="运营操作"];
  system   -> payment [label="支付 (HTTPS)"];
  system   -> notify  [label="通知 (async)"];
}
```

虚线/浅色表示外部系统或推断关系；图例说明。

## 常见错误

- 上下文图里画内部数据库/模块。
- 全景图里展开每个系统的组件。
- 把目录/团队名直接当系统边界，没有证据。
- 外部系统与内部服务用同一种形状。
- 未知集成被画成已确认调用。

## 产物检查

- [ ] 视图类型与问题匹配。
- [ ] 边界与外部系统清晰。
- [ ] 关系有方向、协议、证据。
- [ ] 未知项有标注。
- [ ] 图例解释形状/线型。
