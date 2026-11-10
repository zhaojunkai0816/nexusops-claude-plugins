# C4 / Structurizr DSL 示例与陷阱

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

要点：系统是一个盒子；只画人、外部系统、边界；不画内部容器。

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

要点：容器 = 可独立部署/独立拥有的单元；标技术选型与职责；不要画类。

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

要点：只给需要解释的关键容器画组件；不追求全覆盖。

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

要点：部署视图由 `deployment-topology` 统一定义，C4 只提供语法。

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

## 交付检查

- [ ] DSL 已落盘。
- [ ] 已装 CLI 时 `validate` 通过；未装已说明。
- [ ] 每张视图回答一个问题。
- [ ] 节点/边有标签与证据。
- [ ] 未知/推断已标注。
- [ ] 导出 SVG（可选）与源文件同目录。
