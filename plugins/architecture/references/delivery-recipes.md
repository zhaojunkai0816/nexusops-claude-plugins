# 架构产物交付配方（Claude Code 环境）

本文件规定图源如何落盘、如何可选渲染、工具缺失时如何降级。所有 architecture skill 共用。

## 铁律

1. **图源必须落盘**：`.dot` / `.dsl` / `.mmd` / `.puml` / `.drawio` 写成真实文件，不在聊天回复里内联全文。
2. **回复只引用路径**：需要展示时内联不超过 20 行摘录，并说明完整内容在文件里。
3. **相对路径**：产物中引用项目内文件一律相对项目根，禁绝对路径。
4. **源文件优先**：PNG/SVG 是导出物，不是唯一真相源；源文件必须保留并可 diff。
5. **工具缺失不阻塞**：渲染工具没装就保留源文件 + 说明如何安装，不假装已生成图。

## 落点

| 产物 | 默认落点 |
| --- | --- |
| 现状模型 / 架构理解 / 视图说明 | `docs/architecture/` |
| 全局架构篇 / 子系统蓝图 | `docs/architecture/<子系统>/<主题>.md` |
| 运行时链路 | `docs/flows/` |
| 图源 | 与对应说明文档同目录、同语义名 |
| 过程态（待确认、调研基线、批次计划） | `.claude/specs/architecture-<scope>/` |

落点优先读项目根 `AGENTS.md`「目录结构」段的文档落点；项目无 `docs/` 知识库时落工作空间，不擅自建目录。

## 渲染（可选）

### Graphviz DOT

```bash
# 探测
command -v dot

# 渲染（在项目根执行，路径按实际）
dot -Tsvg docs/architecture/system-model.dot -o docs/architecture/system-model.svg
```

- 未装 graphviz：保留 `.dot`，在回复中说明「未安装 graphviz，未生成 SVG；macOS 可 `brew install graphviz`」。
- 语法检查（已装时）：`dot -Tcanon <file>.dot > /dev/null`，报错则先修语法再交付。

### Structurizr DSL

```bash
# 探测
command -v structurizr-cli

# 校验/导出（参数按 CLI 版本调整）
structurizr-cli validate -w docs/architecture/workspace.dsl
structurizr-cli export -w docs/architecture/workspace.dsl -f svg -o docs/architecture/export
```

- 未装：保留 `.dsl`，说明 CLI 为可选依赖；不手写伪 DSL 导出。
- DSL 结构必须符合 C4 语义：workspace → model → views；节点 ID 稳定。

### Mermaid

- 直接嵌入 Markdown 代码块，由 GitHub / IDE / 文档渲染器显示。
- 小图优先；节点先声明 ID 与标签再连边，避免悬空端点与定界符错配。
- 需要批量导出时可选用 `mmdc`（未装则不导出）。

### Draw.io

- 仅在用户明确要求 `.drawio` / diagrams.net / 可编辑图时使用。
- 有本地 Draw.io MCP 则按其工具写文件；没有则交付 `.drawio` 源文件并说明可手动打开编辑。
- 不把 Draw.io 作为默认生成管线。

## 语法与一致性检查

交付前至少做：

- [ ] 文件已落盘，路径存在。
- [ ] 已装渲染工具时跑过一次语法检查/导出；未装已如实说明。
- [ ] 节点 ID 稳定、边端点存在、没有悬空引用。
- [ ] 图与说明文档的确定性一致（未知没有被补成完整路径）。
- [ ] 产物内引用路径为相对项目根路径。
- [ ] 图源与文档同语义命名，版本/状态在文头而非文件名。

## 降级矩阵

| 情况 | 行为 |
| --- | --- |
| graphviz 未装 | 交付 `.dot` + 安装提示，不阻塞 |
| structurizr-cli 未装 | 交付 `.dsl`，说明可选校验 |
| Mermaid 渲染器不可用 | 交付 `.mmd` 或 Markdown 代码块，说明由渲染器显示 |
| Draw.io MCP 未装 | 交付 `.drawio` 源文件或改用 DOT/Mermaid |
| 项目无 `docs/` 知识库 | 落 `.claude/specs/architecture-<scope>/`，不擅自建 docs |
