# C4 / Structurizr DSL 建模(c4-modeling)

回答:怎么把架构证据转成可长期维护的 C4 语义源?系统全景、边界与容器划分怎么表达?

## 建模规则

1. 先定边界再定层级:系统边界、外部系统、参与者先确认,容器与组件只在父边界有证据时下钻。
2. 证据与状态:节点带 `current/target/proposed/unknown`,推断关系标 `inferred`。
3. C4 层级 ID 前缀:`actor.customer`、`system.order-platform`、`container.order-api`、`component.payment-client`。

## Structurizr DSL 骨架

```text
workspace "<系统名>" "<一句话说明>" {
    model {
        actor = person "<角色>" "<职责>"
        sys = softwareSystem "<系统>" "<职责>"
        api = container sys "<容器>" "<技术>" "<职责>"
        db = container sys "<数据库>" "<技术>" "<职责>"

        actor -> api "<交互>" "<协议>"
        api -> db "读写" "SQL"
    }

    views {
        systemContext sys "context" {
            include *
            autolayout lr
        }
        container sys "containers" {
            include *
            autolayout tb
        }
    }
}
```

规则:

- `workspace` → `model` → `views` 三层结构固定。
- 视图用 `include *` 或显式包含。
- 不导出空视图。
- 不写与证据不符的容器与组件。
- 未知区域用说明文字或单独 unknown 节点表达。
- DSL 是源文件,落盘。
- 不凭记忆写 DSL。

## 各级视图示例

只画上下文与容器视图时对照骨架即可,不必读本节的完整示例。

System context：

```text
workspace "订单平台" "接受订单并编排支付与履约" {
    model {
        customer = person "客户" "下单、查询订单"
        ops = person "运营" "处理异常订单"
        orderSystem = softwareSystem "订单平台" "订单生命周期管理"
        payment = softwareSystem "支付网关" "外部支付" "External"
        notify = softwareSystem "消息服务" "短信/邮件通知" "External"

        customer -> orderSystem "下单/查询" "HTTPS"
        ops -> orderSystem "运营操作" "HTTPS"
        orderSystem -> payment "支付" "HTTPS"
        orderSystem -> notify "通知" "异步"
    }

    views {
        systemContext orderSystem "context" {
            include *
            autolayout lr
        }
    }
}
```

Container：

```text
container orderSystem "containers" {
    include *
    autolayout tb
}

model {
    web = container orderSystem "Web 应用" "React" "运营与客户界面"
    api = container orderSystem "订单 API" "Java / Spring Boot" "订单编排"
    worker = container orderSystem "异步 Worker" "Java" "支付结果与履约"
    db = container orderSystem "订单库" "PostgreSQL" "订单与状态"
    queue = container orderSystem "事件队列" "Kafka" "支付结果/履约事件"

    web -> api "调用" "HTTPS"
    api -> db "读写" "SQL"
    api -> queue "发布" "Kafka"
    worker -> queue "消费" "Kafka"
    worker -> db "读写" "SQL"
}
```

Component：

```text
component api "components" {
    include *
    autolayout tb
}

model {
    controller = component api "订单控制器" "接收 HTTP 请求"
    service = component api "订单服务" "领域编排"
    repo = component api "订单仓储" "持久化"
    client = component api "支付客户端" "调用支付网关"

    controller -> service "调用"
    service -> repo "读写"
    service -> client "调用"
}
```

Dynamic（配合 [flow-mapping.md](flow-mapping.md)）：

```text
dynamic orderSystem "create-order" "创建订单" {
    web -> api "提交订单"
    api -> payment "发起支付"
    api -> queue "发布订单创建事件"
    worker -> queue "消费事件"
    autoLayout lr
}
```

Deployment（进 [deployment-topology.md](deployment-topology.md)）：

```text
deployment orderSystem "prod" "Production" {
    deploymentNode "Region" {
        deploymentNode "Cluster" {
            containerInstance api
            containerInstance worker
            containerInstance db
        }
    }
}
```

## 视图选择

| 视图 | 何时画 |
| --- | --- |
| System landscape | 多系统/平台级,先看全局 |
| System context | 默认第一张 |
| Container | 需要解释运行时结构时 |
| Component | 关键容器需要下钻时 |
| Dynamic | 需要看某场景交互时,配合 [flow-mapping.md](flow-mapping.md) |
| Deployment | 进 [deployment-topology.md](deployment-topology.md) |

## 常见陷阱

| 陷阱 | 后果 | 修正 |
| --- | --- | --- |
| 上下文图里出现数据库/队列 | 层级混乱 | 移到 container 视图 |
| 容器图里画类/函数 | 过度细化 | 交给 CRG/代码 |
| 节点没有声明就引用 | DSL 解析失败 | 先声明再连边 |
| 视图 `include *` 但模型为空 | 空图 | 先建模型 |
| 边没有标签 | 读者不知关系 | 标 calls/reads/publishes 等 |
| 目标态与现状混用 | 误导 | `state` 标注或分 workspace |
| 推断关系没有标记 | 图比正文确定 | 标签加 `(inferred)`/说明 |
| 一个 workspace 塞所有系统 | 图不可读 | 按系统/平台拆分或分视图 |

## 产物

- `workspace.dsl` 或 `<system>.structurizr.dsl`(落盘)。
- `architecture-understanding.md` 或 `<view>.summary.md`:范围、受众、假设、阅读顺序、未知项。
- 需要静态图时导出 SVG 与源文件同目录(可选,见 `diagramming:diagram-method`)。

## 自查补充

交付前跑 [../SKILL.md](../SKILL.md)「产物前自查」,另确认:

- [ ] 上下文图没有混入内部容器。
- [ ] 已装 Structurizr CLI 时 validate 通过,未装已说明。
- [ ] 视图数量与问题匹配,没有为凑 C4 四层而硬画。
