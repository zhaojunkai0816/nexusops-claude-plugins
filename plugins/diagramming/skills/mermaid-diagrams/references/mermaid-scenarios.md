# Mermaid 场景模板与陷阱

## 1. 流程图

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
- 复杂分支超过约 15 节点换 `diagramming:graphviz-diagrams`（DOT）。

## 2. 时序图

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

## 3. 状态图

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

## 4. ER 图

```mermaid
erDiagram
    A ||--o{ B : contains
    B }o--|| C : refers
```

- 域内 ≤8 实体。
- 字段细节归数据字典。
- 关系基数用 `||--o{` 等。
- 不确定的基数标说明。

## 5. 时间线

```mermaid
timeline
    title 阶段计划
    阶段一 : 盘点 : 冻结
    阶段二 : 双写 : 比对
    阶段三 : 切读 : 下线
```

## 6. 甘特图

```mermaid
gantt
    title 迁移排期
    dateFormat  YYYY-MM-DD
    section 准备
    盘点 :a1, 2026-01-01, 10d
    section 执行
    双写 :a2, after a1, 20d
```

## 7. 用户旅程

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

## 8. 思维导图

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
| 边引用未声明节点 | 多出节点/悬空 | 先声明再连边 |
| 标签含 `:` `#` `(` 未加引号 | 解析失败 | 双引号包裹 |
| 同一图混多种语法 | 解析失败 | 一图一类型 |
| 节点过多 | 不可读 | 拆图或换 `diagramming:graphviz-diagrams` |
| 子图 ID 重复 | 渲染异常 | 唯一 ID |
| 忽略失败分支 | 图比正文确定 | 补 alt/else 或标 unknown |
| 只留聊天源码 | 无法复用 | `.mmd` 或 Markdown 文件 |

## 交付检查

- [ ] 规模适合 Mermaid。
- [ ] 节点先声明、ID 稳定。
- [ ] 特殊字符已处理。
- [ ] 失败/未知分支已标。
- [ ] 源文件落盘或随文档。
