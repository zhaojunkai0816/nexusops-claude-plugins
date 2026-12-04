# Mermaid 工作流(mermaid)

Mermaid 文本源画图,随文档 diff、由 Markdown 渲染器显示,适合嵌在 README/文档里的中小规模图。

## 按阶段读

- 格式拿不准或怀疑 Mermaid 不合适 → [../SKILL.md](../SKILL.md)「图类型选型」。
- 节点接近规模阈值、需要布局调优 → [../SKILL.md](../SKILL.md)「可读性与布局」。
- 需要导出静态图或工具缺失 → [delivery-recipes.md](delivery-recipes.md)。
- 首次画某类图(流程图/时序图/状态图/ER/时间线/甘特/旅程/思维导图)或踩到语法坑 → [mermaid-scenarios.md](mermaid-scenarios.md)。

一屏内、无调优需求的简单小图:以上都不必读,直接按下方规则出图。

## 核心规则

1. 一图一问,守住规模阈值:流程图 ≤15 节点,时序图 ≤10 参与方,ER 图 ≤8 实体。超过拆图或进 [graphviz.md](graphviz.md)。
2. 稳定 ID:ID 用英文短名,标签写业务语言。ID 改动会让 diff 变噪声。
3. 特殊字符加引号:标签含括号、冒号、`#`、`<` 等时用双引号包裹,否则解析失败。
4. 确定性对齐:推断/未知用文字标注,不补成完整 happy path。

## 陷阱

| 陷阱 | 后果 | 修正 |
| --- | --- | --- |
| 边用了未声明节点 | 渲染出多余节点/悬空 | 先声明再连边 |
| 标签含特殊字符未加引号 | 解析失败 | 双引号包裹 |
| 节点太多 | 图不可读 | 拆图或进 [graphviz.md](graphviz.md) |
| 子图命名冲突 | 渲染异常 | 唯一 ID |
| 混用不同图的语法 | 解析失败 | 一张图一种类型 |
| 内联 HTML 标签 | 渲染器支持不一 | 纯文本标签 |
| 只给 Mermaid 源码不落盘 | 无法复用 | `.mmd` 或 Markdown 文件 |

## 产物

- `.mmd` 文件,或 Markdown 代码块(随文档)。
- `<view>.summary.md`:范围、怎么读、未知项。
- 需要静态图时用 `mmdc` 导出(未装则说明,见 [delivery-recipes.md](delivery-recipes.md))。
