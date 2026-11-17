---
name: c4-modeling
description: C4 / Structurizr DSL 建模基础。当用户要「C4 模型、系统上下文图、容器图、组件图、Structurizr DSL、workspace.dsl、系统全景图」，或要把架构证据转成可维护的 C4 语义源时使用。输出 Structurizr DSL 源文件落盘，视图按需导出。不要用于：现状理解/证据模型（查 architecture:system-modeling）、稠密依赖/风险/血缘大图（查 diagramming:graphviz-diagrams）、部署/运行时拓扑（查 architecture:deployment-topology）、代码级审查（查 code-review:code-review-method）。
user-invocable: false
---

# c4-modeling —— C4 / Structurizr DSL 基础

把架构证据转成可维护的 C4 语义源。C4 的价值在**一套模型、多视图复用**，不是画四张互不相干的图。

## 何时使用

- 用户明确要 C4、Structurizr、system landscape / context / container / component。
- 需要长期维护的系统全景、边界、容器划分。
- `system-modeling` / `stakeholder-views` 需要 C4 视图时。

不用于：现状理解与证据建模（用 `architecture:system-modeling`，本 skill 只管 C4 语义源塑形）；稠密依赖、影响、风险、血缘（用 DOT）；部署/运行时拓扑（用 `deployment-topology`）；代码级审查。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

## 建模规则

1. **先定边界再定层级**：系统边界、外部系统、参与者先确认；容器/组件只在父边界有证据时下钻。
2. **L1 上下文**：系统 = 一个盒子；画人、外部系统、系统边界。不要在这里塞内部模块。
3. **L2 容器**：可独立部署/独立拥有的单元（服务、前端、数据库、队列、文件存储）。标技术选型与职责。
4. **L3 组件**：容器内部构建块。只在需要解释关键容器时画，不追求全覆盖。
5. **L4 代码**：通常不画；需要时交给代码/CRG 表达，不手绘类图。
6. **稳定 ID**：`actor.customer`、`system.order-platform`、`container.order-api`、`component.payment-client`。
7. **证据与状态**：节点带 `current/target/proposed/unknown`；推断关系标 `inferred`。
8. **一图一问**：每张视图回答一个问题（谁在用、系统边界在哪、容器怎么分、某容器内部怎么组织）。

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
- 节点先声明再引用；边两端必须存在。
- 视图用 `include *` 或显式包含；不要导出空视图。
- 不写与证据不符的容器/组件；未知区域用说明文字或单独 unknown 节点表达。
- DSL 是源文件，落盘；渲染/校验见 `diagramming:diagram-format-selection`。

## 视图选择

| 视图 | 回答什么 | 何时画 |
| --- | --- | --- |
| System landscape | 一组系统如何构成更大图景 | 多系统/平台级 |
| System context | 谁在用、外部依赖、边界 | 默认第一张 |
| Container | 系统由哪些可部署单元组成 | 解释运行时结构 |
| Component | 某容器内部怎么分 | 关键容器需要下钻时 |
| Dynamic | 某场景下容器/组件如何交互 | 配合 `flow-mapping` |
| Deployment | 容器部署到哪些环境/节点 | 交给 `deployment-topology` |

## 产物

- `workspace.dsl` 或 `<system>.structurizr.dsl`（落盘）。
- `architecture-understanding.md` 或 `<view>.summary.md`：范围、受众、假设、阅读顺序、未知项。
- 需要静态图时导出 SVG（可选，见 `diagramming:diagram-format-selection`）。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 上下文图没有混入内部容器。
- [ ] 每个节点有类型、职责、证据/置信度。
- [ ] 边两端存在，关系类型明确。
- [ ] 未知区域没有被画成已确认结构。
- [ ] DSL 已落盘；能校验时已校验。
- [ ] 视图数量与问题匹配，没有为凑 C4 四层而硬画。
