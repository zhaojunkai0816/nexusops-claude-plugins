# 图源渲染与降级

铁律、落点与交付前检查在 [../SKILL.md](../SKILL.md);本文件只给各工具的渲染命令与工具缺失降级。调用方插件(如 architecture)在此之上定义自己的产物命名与落点。

## 渲染(可选)

### Graphviz DOT

```bash
command -v dot
dot -Tsvg <file>.dot -o <file>.svg
dot -Tcanon <file>.dot > /dev/null   # 语法检查
```

未装:保留 `.dot`,说明「未安装 graphviz,未生成 SVG;macOS 可 `brew install graphviz`,Windows 可 `choco install graphviz`,Linux 用发行版包管理器」。

### Mermaid

- 直接嵌入 Markdown 代码块,由 GitHub / IDE / 文档渲染器显示。
- 批量导出可选 `mmdc`(未装则不导出)。
- 小图优先。
- 节点先声明 ID 与标签再连边。

### PlantUML

- `.puml` 源文件落盘。
- 有 PlantUML jar/CLI 时导出,未装则保留源文件。
- 不手写伪导出。

### Structurizr DSL

```bash
command -v structurizr-cli
structurizr-cli validate -w <workspace>.dsl
structurizr-cli export -w <workspace>.dsl -f svg -o <output-dir>
```

未装:保留 `.dsl`,说明 CLI 为可选依赖。

### Draw.io

- 仅在用户明确要求 `.drawio` / diagrams.net / 可编辑图时使用。
- 有本地 Draw.io MCP 则按其工具写文件。
- 没有则交付 `.drawio` 源文件,说明可手动打开编辑。
- 不把 Draw.io 作为默认生成管线。

## 降级矩阵

| 情况 | 行为 |
| --- | --- |
| graphviz 未装 | 交付 `.dot` + 安装提示,不阻塞 |
| structurizr-cli 未装 | 交付 `.dsl`,说明可选校验 |
| mmdc 未装 | 交付 `.mmd` 或 Markdown 代码块 |
| PlantUML 未装 | 交付 `.puml` 源文件 |
| Draw.io MCP 未装 | 交付 `.drawio` 源文件或改用 DOT/Mermaid |
| 项目无文档库 | 落调用方指定的工作空间,不擅自建目录 |
