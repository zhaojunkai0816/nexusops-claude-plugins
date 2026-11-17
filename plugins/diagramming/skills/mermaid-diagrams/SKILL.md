---
name: mermaid-diagrams
description: Mermaid 图基础。当用户要「Mermaid、Markdown 里画流程图/时序图/状态图/ER 图/甘特图/时间线/用户旅程/思维导图」，或图要直接嵌在 README/文档里且规模不大时使用。文本源可 diff，由 Markdown 渲染器显示。不要用于：稠密大图/需要布局控制（用 diagramming:graphviz-diagrams）、严格 UML 语义（PlantUML）、C4/架构语义建模（查 architecture:c4-modeling）、数据图表/仪表盘（dataviz）。
user-invocable: false
---

# mermaid-diagrams —— Mermaid 图基础

Mermaid 适合**小到中等规模、Markdown 原生、需要随文档走**的图。节点一多、分支一复杂，就换 `diagramming:graphviz-diagrams`。

## 何时使用

- 图嵌在 README/设计文档/PR 描述里，希望跟着 Markdown 渲染。
- 流程图、时序图、状态图、ER 图、甘特图、时间线、用户旅程、思维导图。
- 规模不超过约 15 个节点 / 10 个参与方 / 8 个实体。

不用于：稠密依赖/影响/血缘大图；需要精细布局控制；严格 UML；C4 语义；数据图表。

## 共享门

若尚未加载，先读：

- [../../references/format-selection.md](../../references/format-selection.md)
- [../../references/readability-and-layout.md](../../references/readability-and-layout.md)
- [../../references/delivery-recipes.md](../../references/delivery-recipes.md)
- [references/mermaid-scenarios.md](references/mermaid-scenarios.md)（模板与陷阱——需要某类完整语法例时必读，简单图跳过）

## 通用规则

1. **先声明节点 ID 与标签，再连边**：避免悬空端点、ID 不一致。
2. **稳定 ID**：ID 用英文短名，标签写业务语言；ID 改动会让 diff 变噪声。
3. **一张图一个问题**：超过规模阈值就拆图或换 `diagramming:graphviz-diagrams`。
4. **特殊字符加引号**：标签含括号、冒号、`#`、`<` 等时用双引号包裹。
5. **少用 HTML**：渲染器支持不一，尽量纯文本标签。
6. **图源落盘**：`.mmd` 或 Markdown 代码块；回复不内联超长全文。
7. **确定性对齐**：推断/未知用文字标注，不补成完整 happy path。

## 图类型速查

需要某类图的完整语法例与场景模板 → 必读 [references/mermaid-scenarios.md](references/mermaid-scenarios.md)；下方每类只留最小示例与选型判定，简单图到此够用，不要再加载该文件。

### 流程图

业务怎么走、有哪些分支与失败路径时用。

```mermaid
flowchart TB
    A[提交订单] --> B{库存足够?}
    B -- 是 --> C[预占库存]
    B -- 否 --> D[返回缺货]
```

### 时序图

谁在什么时候调用谁时用；参与方 ≤10，超出拆场景或拆图。

```mermaid
sequenceDiagram
    participant C as 客户端
    participant A as 订单 API
    C->>A: 创建订单
    alt 成功
        A-->>C: 订单已创建
    else 失败/超时
        A-->>C: 支付失败
    end
```

### 状态图

单个实体的生命周期与状态迁移时用。

```mermaid
stateDiagram-v2
    [*] --> 待支付
    待支付 --> 已支付: 支付成功
    已支付 --> [*]
```

### ER 图

数据模型/表关系时用；域内 ≤8 实体，字段细节归数据字典。

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
```

### 时间线 / 甘特 / 旅程 / 思维导图

阶段叙述用 timeline；带排期与依赖用 gantt；体验触点与情绪用 journey；概念发散/组织用 mindmap。

```mermaid
timeline
    title 迁移阶段
    第一阶段 : 盘点 : 冻结旧写入
    第二阶段 : 双写 : 比对
```

## 陷阱

| 陷阱 | 后果 | 修正 |
| --- | --- | --- |
| 边用了未声明节点 | 渲染出多余节点/悬空 | 先声明再连边 |
| 标签含特殊字符未加引号 | 解析失败 | 双引号包裹 |
| 节点太多 | 图不可读 | 拆图或换 `diagramming:graphviz-diagrams` |
| 子图命名冲突 | 渲染异常 | 唯一 ID |
| 混用不同图的语法 | 解析失败 | 一张图一种类型 |
| 只给 Mermaid 源码不落盘 | 无法复用 | `.mmd` 或 Markdown 文件 |

## 产物

- `.mmd` 文件，或 Markdown 代码块（随文档）。
- `<view>.summary.md`：范围、怎么读、未知项。
- 需要静态图时用 `mmdc` 导出（未装则说明）。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 规模适合 Mermaid（未硬塞大图）。
- [ ] 节点先声明，ID 稳定。
- [ ] 特殊字符已加引号。
- [ ] 失败/未知分支已标。
- [ ] 图源落盘或随文档，未只留聊天记录。
