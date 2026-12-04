# Mermaid 工作流(mermaid)

Mermaid 文本源画图,随文档 diff、由 Markdown 渲染器显示,适合嵌在 README/文档里的中小规模图。

## 按阶段读

- 格式拿不准或怀疑 Mermaid 不合适 → [../SKILL.md](../SKILL.md)「图类型选型」。
- 节点接近规模阈值、需要布局调优 → [../SKILL.md](../SKILL.md)「可读性与布局」。
- 需要导出静态图或工具缺失 → [delivery-recipes.md](delivery-recipes.md)。
- 首次画某类图(流程图/时序图/状态图/ER/时间线/甘特/旅程/思维导图) → 读本文「场景模板」节。

一屏内、无调优需求的简单小图:以上都不必读,直接按下方规则出图。

## 核心规则

1. 一图一问,守住规模阈值:流程图 ≤15 节点,时序图 ≤10 参与方,ER 图 ≤8 实体。超过拆图或进 [graphviz.md](graphviz.md)。
2. 稳定 ID:ID 用英文短名,标签写业务语言。ID 改动会让 diff 变噪声。
3. 特殊字符加引号:标签含括号、冒号、`#`、`<` 等时用双引号包裹,否则解析失败。
4. 确定性对齐:推断/未知用文字标注,不补成完整 happy path。

## 场景模板

流程图：

```mermaid
flowchart TB
    A[开始] --> B{条件?}
    B -- 是 --> C[步骤一]
    B -- 否 --> D[失败/补偿]
    C --> E[结束]
```

- 节点先声明。
- 判断用 `{}`。
- 边标签写条件。
- 多分支优先 `TB`。
- 横向链用 `LR`。
- 复杂分支超过约 15 节点进 [graphviz.md](graphviz.md)(DOT)。

时序图：

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as 服务 A
    participant B as 服务 B
    U->>A: 请求
    A->>B: 调用
    alt 成功
        B-->>A: 结果
        A-->>U: 成功
    else 失败
        B-->>A: 错误
        A-->>U: 失败
    end
```

- 参与方 ≤10。
- 异步用 `-->>` 或文字说明。
- 失败分支用 `alt/else`，不要只画 happy path。

状态图：

```mermaid
stateDiagram-v2
    [*] --> 初始
    初始 --> 处理中: 开始
    处理中 --> 完成: 成功
    处理中 --> 失败: 错误
    失败 --> 处理中: 重试
    完成 --> [*]
```

- 状态用业务语言。
- 转换标签写触发事件。
- 非法转换/补偿路径有证据才画。

ER 图：

```mermaid
erDiagram
    A ||--o{ B : contains
    B }o--|| C : refers
```

- 域内 ≤8 实体。
- 字段细节归数据字典。
- 关系基数用 `||--o{` 等。
- 不确定的基数标说明。

时间线：

```mermaid
timeline
    title 阶段计划
    阶段一 : 盘点 : 冻结
    阶段二 : 双写 : 比对
    阶段三 : 切读 : 下线
```

甘特图：

```mermaid
gantt
    title 迁移排期
    dateFormat  YYYY-MM-DD
    section 准备
    盘点 :a1, 2026-01-01, 10d
    section 执行
    双写 :a2, after a1, 20d
```

用户旅程：

```mermaid
journey
    title 用户旅程
    section 浏览
      搜索: 4: 用户
      详情: 4: 用户
    section 下单
      提交: 3: 用户
      支付: 2: 用户
```

思维导图：

```mermaid
mindmap
  root((主题))
    分支一
      子项
    分支二
      子项
```

## 陷阱

| 陷阱 | 后果 | 修正 |
| --- | --- | --- |
| 边用了未声明节点 | 渲染出多余节点/悬空 | 先声明再连边 |
| 标签含特殊字符未加引号 | 解析失败 | 双引号包裹 |
| 节点太多 | 图不可读 | 拆图或进 [graphviz.md](graphviz.md) |
| 子图命名冲突 | 渲染异常 | 唯一 ID |
| 混用不同图的语法 | 解析失败 | 一张图一种类型 |
| 内联 HTML 标签 | 渲染器支持不一 | 纯文本标签 |
| 忽略失败分支 | 图比正文确定 | 补 alt/else 或标 unknown |
| 只给 Mermaid 源码不落盘 | 无法复用 | `.mmd` 或 Markdown 文件 |

## 产物

- `.mmd` 文件,或 Markdown 代码块(随文档)。
- `<view>.summary.md`:范围、怎么读、未知项。
- 需要静态图时用 `mmdc` 导出(未装则说明,见 [delivery-recipes.md](delivery-recipes.md))。

## 交付检查

- [ ] 规模适合 Mermaid。
- [ ] 节点先声明、ID 稳定。
- [ ] 特殊字符已处理。
- [ ] 失败/未知分支已标。
- [ ] 源文件落盘或随文档。
