# 架构证据模型

所有架构 skill 在把代码、文档、运行时数据、假设转成架构产物时，使用同一套证据模型。模型可以裁剪，但不能换一套私有字段语义。

## 节点

```json
{
  "id": "service.order-api",
  "label": "订单 API",
  "type": "service | module | database | queue | external-system | actor | capability | cloud-resource | decision | risk",
  "state": "current | target | deprecated | proposed | unknown",
  "owner": "已知时的团队或责任人",
  "description": "一句话可读说明",
  "sourceRefs": ["path/to/file.ts:10-80", "docs/adr-xxx.md"],
  "confidence": "high | medium | low | unknown"
}
```

## 边

```json
{
  "id": "edge.order-api-to-payment",
  "from": "service.order-api",
  "to": "service.payment-provider",
  "type": "calls | reads | writes | publishes | subscribes | depends-on | deploys-to | owns | replaces | validates",
  "sync": "sync | async | batch | unknown",
  "protocol": "HTTP | gRPC | SQL | Kafka | S3 | file | in-process | unknown",
  "description": "这条关系上流过什么",
  "sourceRefs": ["src/order/paymentClient.ts"],
  "confidence": "high | medium | low | unknown"
}
```

`sync` / `protocol` 不确定时写 `unknown`，不要猜。边也需要稳定 ID——没有 ID 的关系无法被评审、diff 和追踪。

## 证据类型

- **code**：imports、handler、client、repository、模块、注解、测试。
- **contract**：OpenAPI、AsyncAPI、Protobuf、GraphQL schema、事件 schema。
- **config**：环境变量、服务发现、路由、feature flag、包清单。
- **data**：数据库 schema、迁移、SQL、ORM 映射、缓存 key、血缘作业。
- **runtime**：日志、trace、指标、服务注册表、部署清单。
- **document**：README、ADR、设计文档、runbook、事故复盘。
- **human-assumption**：访谈、提示、架构意图中显式标注的假设。

## 模型来源优先级

1. **结构化图谱**：项目已建 CRG 图谱时，先用 `code-review-graph:code-review-graph` 的工具拿调用、导入、依赖、影响半径、执行流、社区划分等确定性数据；图谱不可用才回退 Grep/Read，并在产物中注明原因。
2. **契约与配置**：OpenAPI、AsyncAPI、IaC、服务注册、CI 配置。
3. **代码与测试**：入口点、handler、client、repository、集成测试、fixture。
4. **文档**：README、ADR、设计文档。
5. **人的假设**：必须标 `human-assumption` 并给验证动作。

## 模型校验规则

- 现状节点至少一条 high/medium 证据；没有就降到 low/unknown。
- 目标态节点可以没有代码证据，但 `state` 必须是 `target` / `proposed`。
- 仅运行时观察到、无法在静态结构确认的关系，标 `runtime` 证据并保持 `confidence` 不高于 medium。
- 推断关系必须带一条「下一步验证」。
- `sourceRefs` 必须是相对项目根的路径；示例模型允许 `metadata.sourceRefPolicy = "illustrative"` 并说明路径不保证可解析，但真实现状模型必须可解析。
- 不把字段存在当作业务动作存在；不把 UI 存在当作后端行为存在；不把 fixture 存在当作生产默认存在。

## 最小示例（通用，不含具体项目）

```json
{
  "nodes": [
    {
      "id": "actor.customer",
      "label": "客户",
      "type": "actor",
      "state": "current",
      "sourceRefs": ["docs/requirements/..."],
      "confidence": "medium"
    },
    {
      "id": "service.order-api",
      "label": "订单 API",
      "type": "service",
      "state": "current",
      "sourceRefs": ["src/order/..."],
      "confidence": "high"
    },
    {
      "id": "database.orders",
      "label": "订单库",
      "type": "database",
      "state": "current",
      "sourceRefs": ["migrations/..."],
      "confidence": "high"
    }
  ],
  "edges": [
    {
      "id": "edge.customer-to-order-api",
      "from": "actor.customer",
      "to": "service.order-api",
      "type": "calls",
      "sync": "sync",
      "protocol": "HTTP",
      "confidence": "medium"
    },
    {
      "id": "edge.order-api-to-orders",
      "from": "service.order-api",
      "to": "database.orders",
      "type": "writes",
      "sync": "sync",
      "protocol": "SQL",
      "confidence": "high"
    }
  ],
  "metadata": {
    "sourceRefPolicy": "illustrative",
    "sourceRefPolicyReason": "示例只演示证据形状，路径不保证在本仓库可解析。"
  }
}
```
