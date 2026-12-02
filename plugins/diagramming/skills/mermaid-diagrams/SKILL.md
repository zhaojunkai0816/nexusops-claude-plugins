---
name: mermaid-diagrams
description: "Mermaid 文本源画图，随文档 diff、由 Markdown 渲染器显示。当用户要「Mermaid、Markdown 里画流程图/时序图/状态图/ER 图/甘特图/时间线/用户旅程/思维导图」，或图要嵌在 README/文档里且规模不大时使用。"
user-invocable: false
---

# mermaid-diagrams

## 共享门

按当前阶段命中才读，不无脑全量加载：

- [format-selection.md](../../references/format-selection.md)：
  格式未定或拿不准 Mermaid 是否合适时读，已确定则跳过。
- [readability-and-layout.md](../../references/readability-and-layout.md)：
  节点接近规模阈值、需要布局调优时读，一屏可读的小图跳过。
- [delivery-recipes.md](../../references/delivery-recipes.md)：
  需要导出静态图或落盘方式拿不准时读，只交 `.mmd` 源文件则跳过。
- [mermaid-scenarios.md](references/mermaid-scenarios.md)：
  首次画某类图（流程图/时序图/状态图/ER/时间线/甘特/旅程/思维导图）或踩到语法坑时读，简单图跳过。

一屏内、无调优需求的简单小图：四个都不必读，直接按下方规则出图。

## 核心规则

1. 一图一问，守住规模阈值：流程图 ≤15 节点，时序图 ≤10 参与方，ER 图 ≤8 实体。超过拆图或换 `diagramming:graphviz-diagrams`。
2. 稳定 ID：ID 用英文短名，标签写业务语言。ID 改动会让 diff 变噪声。
3. 特殊字符加引号：标签含括号、冒号、`#`、`<` 等时用双引号包裹，否则解析失败。
4. 确定性对齐：推断/未知用文字标注，不补成完整 happy path。

## 陷阱

| 陷阱 | 后果 | 修正 |
| --- | --- | --- |
| 边用了未声明节点 | 渲染出多余节点/悬空 | 先声明再连边 |
| 标签含特殊字符未加引号 | 解析失败 | 双引号包裹 |
| 节点太多 | 图不可读 | 拆图或换 `diagramming:graphviz-diagrams` |
| 子图命名冲突 | 渲染异常 | 唯一 ID |
| 混用不同图的语法 | 解析失败 | 一张图一种类型 |
| 内联 HTML 标签 | 渲染器支持不一 | 纯文本标签 |
| 只给 Mermaid 源码不落盘 | 无法复用 | `.mmd` 或 Markdown 文件 |

## 产物

- `.mmd` 文件，或 Markdown 代码块（随文档）。
- `<view>.summary.md`：范围、怎么读、未知项。
- 需要静态图时用 `mmdc` 导出（未装则说明）。
