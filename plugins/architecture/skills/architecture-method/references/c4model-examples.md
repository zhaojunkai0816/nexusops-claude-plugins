# C4 / Structurizr DSL 各级视图示例

## 1. System context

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

## 2. Container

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

## 3. Component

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

## 4. Dynamic（配合 flow-mapping）

```text
dynamic orderSystem "create-order" "创建订单" {
    web -> api "提交订单"
    api -> payment "发起支付"
    api -> queue "发布订单创建事件"
    worker -> queue "消费事件"
    autoLayout lr
}
```

## 5. Deployment（交给 deployment-topology）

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
