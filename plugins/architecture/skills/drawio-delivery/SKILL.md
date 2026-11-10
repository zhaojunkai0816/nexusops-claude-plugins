---
name: drawio-delivery
description: 可选 Draw.io / diagrams.net 可编辑交付。仅在用户明确要求「Draw.io、.drawio、diagrams.net、可编辑架构图、本地 Draw.io MCP」时使用。把已有证据模型转成可编辑交付物，但证据模型仍是唯一真相源。不要用于：默认架构图交付（先用 architecture:c4-modeling 或 architecture:graphviz-diagrams）、C4 语义建模（查 architecture:c4-modeling）、代码级审查（查 code-review:code-review-method）。
user-invocable: false
---

# drawio-delivery —— 可选 Draw.io 交付

Draw.io 是**交付格式**，不是建模方法。只有用户明确要可编辑 `.drawio` / diagrams.net 文件时才用；不要因为「用户要架构图」就默认上 Draw.io。

## 何时使用

- 用户明确提到 Draw.io、`.drawio`、diagrams.net、可编辑图、需要人工继续编辑。
- 接收方要求 Draw.io 文件作为交付格式。

不用于：默认架构图（用 C4/DOT）；C4 语义源；一次性说明图。

## 前置

1. 先读 [../../references/diagram-formats.md](../../references/diagram-formats.md) 与 [../../references/delivery-recipes.md](../../references/delivery-recipes.md)。
2. 确认已有证据模型（节点/边/置信度）——没有就先走 `system-modeling` / `flow-mapping` / `dependency-impact`，不要从空白画布开始编。

## 工作流

1. **确定范围**：哪些节点/边进入 Draw.io，受众是谁，是否需要泳道/分区。
2. **从证据模型映射**：节点 ID、标签、关系类型、置信度保持一致；推断关系用虚线并在图例说明。
3. **选择交付方式**：
   - 有本地 Draw.io MCP：按其工具创建/更新 `.drawio` 文件。
   - 没有 MCP：交付 `.drawio` 源文件（或改用 DOT/Mermaid 导出），说明可手动打开编辑。
4. **落盘**：`.drawio` 文件写入项目文档目录，回复引用路径，不内联 XML。
5. **同步说明**：旁边放一份 Markdown 摘要（范围、图例、证据强度、未知项、与证据模型的对应关系）。

## 约束

- Draw.io 文件是**派生交付物**，不是唯一真相源；证据模型/源码变化时要能重新生成或手动同步。
- 不把 Draw.io 引入为默认生成管线；不新增脚本依赖。
- 不为了「好看」补出没有证据的节点、边界、流程。
- 文件命名 = 内容语义，禁里程碑/版本标签；版本与状态进摘要文头。
- 引用项目内文件用相对项目根路径。

## 产物

- `<view>.drawio`（落盘）。
- `<view>.summary.md`：范围、图例、证据强度、未知项、维护说明。

## 自查

- [ ] 用户确实明确要求 Draw.io。
- [ ] 内容来自证据模型，不是空白画布编造。
- [ ] 推断/未知有视觉区分。
- [ ] 文件已落盘，回复只引用路径。
- [ ] 摘要说明这是派生交付物及同步方式。
