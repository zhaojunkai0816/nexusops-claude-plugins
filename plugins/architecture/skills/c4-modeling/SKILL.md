---
name: c4-modeling
description: "C4 / Structurizr DSL 建模基础。当用户要「C4 模型、系统上下文图、容器图、组件图、Structurizr DSL、workspace.dsl、系统全景图」，或要把架构证据转成可维护的 C4 语义源时使用。输出 Structurizr DSL 源文件落盘，视图按需导出。"
user-invocable: false
---

# c4-modeling —— C4 / Structurizr DSL 基础

## 何时使用

- 需要长期维护的系统全景、边界与容器划分。
- `architecture:system-modeling`、`architecture:stakeholder-views` 需要 C4 视图时。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

## 建模规则

1. 先定边界再定层级：系统边界、外部系统、参与者先确认，容器与组件只在父边界有证据时下钻。
2. 证据与状态：节点带 `current/target/proposed/unknown`，推断关系标 `inferred`。
3. C4 层级 ID 前缀：`actor.customer`、`system.order-platform`、`container.order-api`、`component.payment-client`。

稳定 ID 与一图一问的共享判定见共享门 [../../references/architecture-contract.md](../../references/architecture-contract.md)「核心原则」节。

## Structurizr DSL 骨架

写 DSL 前必读 [references/c4model-examples.md](references/c4model-examples.md)（L1–L4 各级视图完整示例与常见陷阱），按需对照，不凭记忆写。

```text
workspace "系统名" "一句话说明" {
    model {
        customer = person "客户" "下单与查询订单"
        orderSystem = softwareSystem "订单平台" "接收订单、编排支付与履约"

        orderApi = container orderSystem "订单 API" "Java / Spring Boot" "处理订单请求"
        orderDb = container orderSystem "订单库" "PostgreSQL" "订单与状态"

        customer -> orderApi "下单/查询" "HTTPS"
        orderApi -> orderDb "读写订单" "SQL"
    }

    views {
        systemContext orderSystem "context" {
            include *
            autolayout lr
        }
        container orderSystem "containers" {
            include *
            autolayout tb
        }
    }
}
```

规则：

- `workspace` → `model` → `views` 三层结构固定。
- 节点先声明再引用。
- 边两端必须存在。
- 视图用 `include *` 或显式包含。
- 不导出空视图。
- 不写与证据不符的容器与组件。
- 未知区域用说明文字或单独 unknown 节点表达。
- DSL 是源文件，落盘。

## 视图选择

| 视图 | 回答什么 | 何时画 |
| --- | --- | --- |
| System landscape | 一组系统如何构成更大图景 | 多系统/平台级 |
| System context | 谁在用、外部依赖、边界 | 默认第一张 |
| Container | 系统由哪些可部署单元组成 | 解释运行时结构 |
| Component | 某容器内部怎么分 | 关键容器需要下钻时 |
| Dynamic | 某场景下容器/组件如何交互 | 配合 `architecture:flow-mapping` |
| Deployment | 容器部署到哪些环境/节点 | 交给 `architecture:deployment-topology` |

## 产物

- `workspace.dsl` 或 `<system>.structurizr.dsl`（落盘）。
- `architecture-understanding.md` 或 `<view>.summary.md`：范围、受众、假设、阅读顺序、未知项。
- 需要静态图时导出 SVG 与源文件同目录（可选，见 `diagramming:diagram-format-selection`）。

## 自查

先跑共享门 [../../references/architecture-contract.md](../../references/architecture-contract.md)「产物前自查」，另确认：

- [ ] 上下文图没有混入内部容器。
- [ ] 已装 Structurizr CLI 时 validate 通过，未装已说明。
- [ ] 视图数量与问题匹配，没有为凑 C4 四层而硬画。
