---
name: drawio-delivery
description: 可选 Draw.io / diagrams.net 可编辑交付。仅在用户明确要求「Draw.io、.drawio、diagrams.net、可编辑架构图/流程图、本地 Draw.io MCP」时使用。把已有图模型/证据转成可编辑交付物，源模型仍是唯一真相源。不要用于：默认图交付（先用 diagramming:mermaid-diagrams 或 diagramming:graphviz-diagrams）、C4 语义建模（查 architecture:c4-modeling）、UI 线框/视觉设计（product-design / ui-ux-pro-max）、数据图表（dataviz）。
user-invocable: false
---

# drawio-delivery —— 可选 Draw.io 交付

Draw.io 是**交付格式**，不是建模方法。只有用户明确要可编辑 `.drawio` / diagrams.net 文件时才用；不要因为「用户要画图」就默认上 Draw.io。

## 何时使用

- 用户明确提到 Draw.io、`.drawio`、diagrams.net、可编辑图、需要人工继续编辑。
- 接收方要求 Draw.io 文件作为交付格式。

不用于：默认图交付（Mermaid/DOT）；C4 语义源；UI 线框/视觉设计；数据图表。

## 前置

1. 先读 [../../references/format-selection.md](../../references/format-selection.md) 与 [../../references/delivery-recipes.md](../../references/delivery-recipes.md)。
2. 确认已有图模型（节点/边/关系/置信度）——没有就先走 `diagramming:diagram-format-selection` 或调用方场景 skill，不要从空白画布开始编。

## 工作流

输入→输出——**输入**：用户明确的可编辑交付要求 + 已有图模型（节点/边/关系/置信度）；**输出**：`<view>.drawio` 落盘文件 + `<view>.summary.md` 摘要（可选导出方式见 [../../references/delivery-recipes.md](../../references/delivery-recipes.md)）。

1. **确定范围**：哪些节点/边进入 Draw.io，受众是谁，是否需要泳道/分区。
2. **从模型映射**：节点 ID、标签、关系类型、置信度保持一致；推断关系用虚线并在图例说明。
3. **选择交付方式**：
   - 有本地 Draw.io MCP：按其工具创建/更新 `.drawio` 文件。
   - 没有 MCP：交付 `.drawio` 源文件（或改用 DOT/Mermaid 导出），说明可手动打开编辑。
   - Draw.io 路径走不通且用户接受替代：按规模回退 `diagramming:mermaid-diagrams`（小图）/ `diagramming:graphviz-diagrams`（稠密图），摘要写明未产 `.drawio` 及原因。
   - 用户其实没明确要可编辑格式：不硬造 `.drawio`，回 `diagramming:diagram-format-selection` 重选。
4. **落盘**：`.drawio` 文件写入项目文档目录或调用方指定位置，回复引用路径，不内联 XML。
5. **同步说明**：旁边放一份 Markdown 摘要（范围、图例、证据强度、未知项、与源模型的对应关系）。

## 约束

- Draw.io 文件是**派生交付物**，不是唯一真相源；源模型/源码变化时要能重新生成或手动同步。
- 不把 Draw.io 引入为默认生成管线；不新增脚本依赖。
- 不为了「好看」补出没有证据的节点、边界、流程。
- 文件命名 = 内容语义，禁里程碑/版本标签；版本与状态进摘要文头。
- 引用项目内文件用相对项目根路径。

## 产物

- `<view>.drawio`（落盘）。
- `<view>.summary.md`：范围、图例、证据强度、未知项、维护说明。

## 自查

- [ ] 用户确实明确要求 Draw.io。
- [ ] 内容来自已有模型，不是空白画布编造。
- [ ] 推断/未知有视觉区分。
- [ ] 文件已落盘，回复只引用路径。
- [ ] 摘要说明这是派生交付物及同步方式。
