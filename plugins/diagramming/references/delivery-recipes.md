# 图源交付配方

本文件规定图源如何落盘、如何可选渲染、工具缺失时如何降级。所有 diagramming skill 共用；调用方插件（如 architecture）在此之上定义自己的产物命名与落点。

## 铁律

1. **图源必须落盘**：`.dot` / `.mmd` / `.puml` / `.dsl` / `.drawio` 写成真实文件，不在聊天回复里内联全文。
2. **回复只引用路径**：需要展示时内联不超过 20 行摘录，并说明完整内容在文件里。
3. **相对路径**：产物中引用项目内文件一律相对项目根，禁绝对路径。
4. **源文件优先**：PNG/SVG 是导出物，不是唯一真相源；源文件必须保留并可 diff。
5. **工具缺失不阻塞**：渲染工具没装就保留源文件 + 说明如何安装，不假装已生成图。

## 落点

- 跟随调用方插件或项目文档地图的约定（如 architecture 落 `docs/architecture/`，flows 落 `docs/flows/`）。
- 无约定时：与对应说明文档同目录、同语义名。
- 过程态（待确认、调研基线、批次计划）落工作空间，不进知识库。
- 文件名 = 内容语义，禁里程碑/版本/日期标签；版本与状态进文头。

## 渲染（可选）

### Graphviz DOT

```bash
command -v dot
dot -Tsvg <file>.dot -o <file>.svg
dot -Tcanon <file>.dot > /dev/null   # 语法检查
```

未装：保留 `.dot`，说明「未安装 graphviz，未生成 SVG；macOS 可 `brew install graphviz`，Windows 可 `choco install graphviz`，Linux 用发行版包管理器」。

### Mermaid

- 直接嵌入 Markdown 代码块，由 GitHub / IDE / 文档渲染器显示。
- 批量导出可选 `mmdc`（未装则不导出）。
- 小图优先；节点先声明 ID 与标签再连边。

### PlantUML

- `.puml` 源文件落盘；有 PlantUML jar/CLI 时导出，未装则保留源文件。
- 不手写伪导出。

### Structurizr DSL

```bash
command -v structurizr-cli
structurizr-cli validate -w <workspace>.dsl
structurizr-cli export -w <workspace>.dsl -f svg -o <output-dir>
```

未装：保留 `.dsl`，说明 CLI 为可选依赖。

### Draw.io

- 仅在用户明确要求 `.drawio` / diagrams.net / 可编辑图时使用。
- 有本地 Draw.io MCP 则按其工具写文件；没有则交付 `.drawio` 源文件并说明可手动打开编辑。
- 不把 Draw.io 作为默认生成管线。

## 交付前检查

- [ ] 文件已落盘，路径存在。
- [ ] 已装渲染工具时跑过语法检查/导出；未装已如实说明。
- [ ] 节点 ID 稳定、边端点存在、没有悬空引用。
- [ ] 图与说明文档的确定性一致（未知没有被补成完整路径）。
- [ ] 产物内引用路径为相对项目根路径。
- [ ] 图源与文档同语义命名，版本/状态在文头而非文件名。

## 降级矩阵

| 情况 | 行为 |
| --- | --- |
| graphviz 未装 | 交付 `.dot` + 安装提示，不阻塞 |
| structurizr-cli 未装 | 交付 `.dsl`，说明可选校验 |
| mmdc 未装 | 交付 `.mmd` 或 Markdown 代码块 |
| PlantUML 未装 | 交付 `.puml` 源文件 |
| Draw.io MCP 未装 | 交付 `.drawio` 源文件或改用 DOT/Mermaid |
| 项目无文档库 | 落调用方指定的工作空间，不擅自建目录 |
