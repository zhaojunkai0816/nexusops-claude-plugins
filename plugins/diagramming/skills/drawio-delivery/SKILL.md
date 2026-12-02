---
name: drawio-delivery
description: "可编辑 Draw.io / diagrams.net 图交付。当用户明确要求 Draw.io、.drawio、diagrams.net、可编辑架构图/流程图、继续人工编辑或本地 Draw.io MCP 时使用。"
user-invocable: false
---

# drawio-delivery —— 可选 Draw.io 交付

Draw.io 是交付格式，不是建模方法。用户没明确要可编辑 `.drawio` / diagrams.net 文件时，不上 Draw.io。格式拿不准时读 [format-selection.md](../../references/format-selection.md)。

## 不用于

- 默认图交付（Mermaid/DOT）。
- C4 语义源。
- UI 线框或视觉设计。
- 数据图表。

## 工作流

输入：用户明确的可编辑交付要求与已有图模型（节点/边/关系/置信度）。输出：`<view>.drawio` 落盘文件与 `<view>.summary.md` 摘要。

1. 确认已有图模型。没有就先走 `diagramming:diagram-format-selection` 或调用方场景 skill，不从空白画布编。
2. 确定范围：哪些节点或边进入 Draw.io，受众是谁，是否需要泳道或分区。
3. 从模型映射：节点 ID、标签、关系类型、置信度与源模型保持一致。推断关系用虚线并在图例说明。
4. 选择交付方式。
   - 有本地 Draw.io MCP：按其工具创建或更新 `.drawio` 文件。
   - 没有 MCP：交付 `.drawio` 源文件，说明可手动打开编辑。
   - 路径走不通且用户接受替代，按规模回退。
     - 小图回 `diagramming:mermaid-diagrams`。
     - 稠密图回 `diagramming:graphviz-diagrams`。
     - 摘要写明未产 `.drawio`。
   - 用户其实没明确要可编辑格式：不硬造 `.drawio`，回 `diagramming:diagram-format-selection` 重选。
5. 落盘：写入项目文档目录或调用方指定位置。回复只引用路径，不内联 XML。
6. 放 Markdown 摘要：范围、图例、证据强度、未知项、与源模型的对应关系、维护方式。

落盘、导出与降级约定见 [delivery-recipes.md](../../references/delivery-recipes.md)。

## Draw.io 专属陷阱

- 压缩 XML：`.drawio` 默认把 `<diagram>` 压成 deflate + base64。文本不可读、diff 无意义，需可评审时另存未压缩 XML。
- 坐标与网格：每个 cell 存自己的 `x/y/width/height`，默认 10px 网格，不像 Graphviz 自动排版。生成后检查重叠与网格对齐。
- 泳道容器：泳道是 group cell，子节点坐标相对父容器。漏写 `parent` 会挂到画布根节点，子节点不随泳道移动、连线悬空。

## 约束

- Draw.io 是派生交付物，不是唯一真相源。人工可在编辑器里改它，只有源模型能重新生成和校验。
- 源模型或源码变化时，`.drawio` 要能重新生成或手动同步。否则派生图静默漂移，读者当成最新架构。
- 不把 Draw.io 引入为默认生成管线。依赖 MCP 或编辑器，无该工具的环境无法复现。
- 不新增脚本依赖。交付不要求跨环境复现，加脚本反而扩大依赖面。
- 不为「好看」补没有证据的节点、边界、流程。图会被当架构事实引用，编造节点制造假共识。
- 文件命名 = 内容语义，禁里程碑或版本标签。里程碑名随计划改名失效，语义名可长期被引用。
- 版本与状态进摘要文头。写进文件名会逼出改名，稳定路径失效。
- 引用项目内文件用相对项目根路径。绝对路径换机器即断。

## 自查

- [ ] 用户确实明确要求 Draw.io。
- [ ] 内容来自已有模型，不是空白画布编造。
- [ ] 推断或未知有视觉区分。
- [ ] 坐标无重叠、泳道子节点随容器移动。
- [ ] 文件已落盘，回复只引用路径。
- [ ] 摘要说明这是派生交付物及同步方式。
