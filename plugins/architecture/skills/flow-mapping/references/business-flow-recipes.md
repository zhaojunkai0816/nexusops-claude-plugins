# 业务流配方

## 结构

一条业务流 = 触发 → 步骤（参与者/系统动作）→ 结果；分支 = 成功/失败/补偿。

```dot
digraph business_flow {
  rankdir=TB;
  graph [fontname="Helvetica"];
  node  [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge  [fontname="Helvetica", fontsize=10];

  start    [label="客户提交订单", shape=ellipse, fillcolor="#FFF4E5"];
  validate [label="校验库存与价格"];
  reserve  [label="预占库存"];
  pay      [label="发起支付"];
  confirm  [label="确认订单"];
  fail     [label="失败：释放库存", style="dashed"];
  done     [label="订单完成", shape=ellipse, fillcolor="#E8F5E9"];

  start -> validate -> reserve -> pay -> confirm -> done;
  validate -> fail [label="校验失败"];
  pay -> fail [label="支付失败/超时"];
}
```

## 规则

- 参与者与系统动作区分形状/颜色。
- 每个业务步骤标「谁执行、在哪执行、写什么数据」。
- 失败分支有证据才画；没证据标 unknown。
- UI 提交与后端持久化分开：`UI:` / `Route:` 标注，后端动作缺证据时画成 unknown。
- 测试步骤用 `Test step:` 标注，不代表生产链路。
- 补偿/回滚路径显式画，不藏在文字里。

## 业务流检查

- [ ] 一条流一个起点/终点。
- [ ] 关键失败分支已覆盖。
- [ ] 数据写入与依赖副作用已标。
- [ ] UI/测试证据没有冒充生产行为。
- [ ] 未知步骤已标。

## 与需求/AC 的关系

业务流应能对应到需求/AC；在摘要中给 story/AC 引用（若项目有），不把需求文档复制进架构产物。
