# 流程映射(flow-mapping)

回答:某个东西如何在系统里流动?工作流共享,视图类型随流动种类变化。

## 图格式选择

- 多分支 / 失败路径用 `diagramming:diagramming` 的 graphviz 视图。
- 小型时序草图用 `diagramming:diagramming` 的 mermaid 视图。
- C4 Dynamic 视图按 [c4-modeling.md](c4-modeling.md)。

## 工作流

1. 定义流动对象与范围:什么在流动(请求/事件/数据/状态)?起点、终点、成功判据?一条链路一个范围。
2. 收集证据:入口 handler、路由、client、消息生产/消费、job、DB 读写、外部集成、trace、测试。
   - 项目已建 CRG 图谱时先用图谱,探索协议按 `code-review-graph:code-review-graph` 执行。
3. 画已确认路径:节点/边带稳定 ID,边标 `sync/async`、协议、关系类型。
4. 补失败与边界:超时、重试、补偿、幂等、死信、回滚、权限拒绝,有证据才画,没证据标 unknown。
5. 标所有权与敏感度:谁拥有每一步的数据?跨信任/租户/网络边界在哪?敏感数据在哪出现、是否落盘/外发?
6. 区分设计态与运行态:设计文档描述的链路 vs 实际 trace/日志确认的链路,分别标注。
7. 交付:先跑 `nexusops-knowledge docs new flow --slug <kebab>` 建骨架(触发 / 步骤 / 状态 / 异常与补偿)。命中跨层 ≥3 跳 / 异步 / 状态机 / 跨域交互时,正文内嵌 Mermaid 时序图或状态图(含失败分支);CRUD 直通的小链路只写文字,不强行画图。说明与未知/验证动作填进对应节。

## 流动类型与视图

| 流动 | 视图重点 |
| --- | --- |
| 业务动作 | 参与者 → 入口 → 领域服务 → 存储/外部,含失败分支 |
| 服务调用 | 调用方/被调方、协议、同步异步、超时/重试 |
| 事件/消息 | 生产/消费、主题/队列、投递语义、顺序、死信 |
| 数据流/血缘 | 数据对象、转换、存储、消费者、保留期、敏感度 |
| 文件流 | 上传、校验、存储、转换、分发、清理 |
| 状态迁移 | 状态、事件、守卫条件、副作用、非法转换 |
| 用户旅程 | 用户步骤 → 前端路由 → API → 后端行为;UI 证据与后端证据分开 |

按流动种类读对应节,做哪类读哪节,不必全读:

- 业务动作 / 用户旅程 → 本文「业务动作与用户旅程」节
- 服务调用 / 事件消息 → 本文「服务调用与事件消息」节
- 数据流 / 血缘 → 本文「数据流与血缘」节

## 业务动作与用户旅程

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

规则:

- 每个业务步骤标「谁执行、在哪执行、写什么数据」。
- 补偿/回滚路径显式画，不藏在文字里。

与需求/AC 的关系:flow 文档自包含写链路事实,不挂需求/AC/债编号与文头门牌链接;追溯由需求契约与测试层承载。

## 服务调用与事件消息

时序图（Mermaid，适合中小链路）：

```mermaid
sequenceDiagram
    participant C as 客户端
    participant A as 订单 API
    participant P as 支付服务
    participant Q as 支付网关
    C->>A: 创建订单
    A->>P: 发起支付 (sync)
    P->>Q: 扣款 (HTTPS, timeout 3s)
    alt 成功
        Q-->>P: 成功
        P-->>A: 已支付
        A-->>C: 订单已创建
    else 超时/失败
        Q-->>P: 失败/超时
        P-->>A: 失败
        A-->>C: 支付失败，订单待处理
    end
```

DOT 调用图（适合稠密/多分支）：

```dot
digraph calls {
  rankdir=TB;
  node [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge [fontname="Helvetica", fontsize=10];

  api      [label="订单 API"];
  payment  [label="支付服务"];
  gateway  [label="支付网关", style="dashed"];
  queue    [label="支付结果队列", shape=cylinder];

  api -> payment [label="calls (sync, HTTP)"];
  payment -> gateway [label="calls (HTTPS, 3s)"];
  gateway -> queue [label="publishes", style=dashed];
  queue -> api [label="subscribes (async)"];
}
```

常见错误:

- 把异步投递画成同步调用。
- 忽略重试导致的重复消费。
- 不标超时，读者误以为无限等待。
- 把客户端缓存命中当服务端能力。

## 数据流与血缘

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

标注:

- 数据对象与字段级敏感度（PII、支付、凭据）。
- 所有者与保留期。
- 转换逻辑：清洗、聚合、脱敏、加密。
- 批处理窗口/延迟要求。
- 数据质量校验与失败处理。
- 跨租户/跨信任边界的数据移动。

规则:不把 ETL 图与业务流混画，需要时分开。

## 规则

- 同步/异步不明写 unknown,不猜。
- 边只写载荷与关系,不写长句。
- UI / fixture / 测试证据不冒充生产行为,缺后端证据的步骤画 unknown,不接业务完成态标签。
  - 结构证据不是行为证据，UI 证据不是后端行为，fixture 证据不是生产行为。
- 失败路径有证据才画,正文说未知的失败分支图里标 unknown,不补 happy path。
- 标出 PII/凭据/支付数据经过的节点与边,不确定时列为验证任务。
- 一张图一条链路,跨链路对照另出索引或汇总图。

## 产物

- `docs/flows/<链路名>.md`:正文内嵌 Mermaid 图源(时序图 / 状态图) + 触发 / 步骤 / 状态 / 异常与补偿;文头 `status: draft` 为设计稿,按码校准后改 `status: active` 并写 `confirmed: <YYYY-MM-DD>`(不再写正文校准状态引用块);调用方落盘。
- 需要独立渲染或稠密多分支时另落 `<flow-name>.dot|mmd|dsl` 源文件,文档内引相对路径;Markdown 内嵌图不另拆文件。
- `<flow-name>.summary.md`(独立视图交付时):范围、起点终点、同步异步、失败路径、所有权、敏感数据、证据强度、未知项。

## 自查补充

交付前另确认:

- [ ] 一条链路一个范围,起点终点明确。
- [ ] 命中画图判据的链路已内嵌 Mermaid 图(参与者、同步 / 异步、失败分支、状态流转),不是纯步骤清单。
- [ ] 敏感数据路径已标或列为验证任务。
