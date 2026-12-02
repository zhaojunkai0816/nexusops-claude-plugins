---
name: c4-modeling
description: "C4 / Structurizr DSL 建模。当用户要「C4 模型、系统上下文图、容器图、组件图、Structurizr DSL、workspace.dsl、系统全景图」，或要长期维护系统全景、边界与容器划分、把架构证据转成可维护的 C4 语义源时使用。"
user-invocable: false
---

# c4-modeling —— C4 / Structurizr DSL 基础

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

## 建模规则

1. 先定边界再定层级：系统边界、外部系统、参与者先确认，容器与组件只在父边界有证据时下钻。
2. 证据与状态：节点带 `current/target/proposed/unknown`，推断关系标 `inferred`。
3. C4 层级 ID 前缀：`actor.customer`、`system.order-platform`、`container.order-api`、`component.payment-client`。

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

规则：

- `workspace` → `model` → `views` 三层结构固定。
- 视图用 `include *` 或显式包含。
- 不导出空视图。
- 不写与证据不符的容器与组件。
- 未知区域用说明文字或单独 unknown 节点表达。
- DSL 是源文件，落盘。

需要各级视图完整示例时展开 [references/c4model-examples.md](references/c4model-examples.md)。只画上下文与容器视图时对照骨架即可，不必读。不凭记忆写 DSL。

## 视图选择

| 视图 | 何时画 |
| --- | --- |
| System landscape | 多系统/平台级，先看全局 |
| System context | 默认第一张 |
| Container | 需要解释运行时结构时 |
| Component | 关键容器需要下钻时 |
| Dynamic | 需要看某场景交互时，配合 `architecture:flow-mapping` |
| Deployment | 交给 `architecture:deployment-topology` |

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

- `workspace.dsl` 或 `<system>.structurizr.dsl`（落盘）。
- `architecture-understanding.md` 或 `<view>.summary.md`：范围、受众、假设、阅读顺序、未知项。
- 需要静态图时导出 SVG 与源文件同目录（可选，见 `diagramming:diagram-format-selection`）。

## 自查

先跑共享门 [../../references/architecture-contract.md](../../references/architecture-contract.md)「产物前自查」，另确认：

- [ ] 上下文图没有混入内部容器。
- [ ] 已装 Structurizr CLI 时 validate 通过，未装已说明。
- [ ] 视图数量与问题匹配，没有为凑 C4 四层而硬画。
