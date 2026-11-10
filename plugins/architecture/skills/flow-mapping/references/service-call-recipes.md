# 服务调用链配方

## 时序图（Mermaid，适合中小链路）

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

## DOT 调用图（适合稠密/多分支）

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

## 必须标注

- `sync` / `async` / `batch` / `unknown`。
- 协议：HTTP、gRPC、SQL、Kafka、SQS、file、in-process。
- 超时、重试、熔断、幂等（有证据才写）。
- 所有权：跨服务/跨团队边界。
- 失败语义：谁重试、谁补偿、死信去哪。

## 常见错误

- 把异步投递画成同步调用。
- 忽略重试导致的重复消费。
- 不标超时，读者误以为无限等待。
- 把客户端缓存命中当服务端能力。
- 一次画十几条无关链路。

## 检查

- [ ] 每条边有同步/异步与协议。
- [ ] 失败/重试/补偿有证据或标 unknown。
- [ ] 跨边界调用显眼。
- [ ] 一张图一条链路或一组紧密相关调用。
