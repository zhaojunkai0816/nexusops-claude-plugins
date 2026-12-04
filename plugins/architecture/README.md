# architecture

架构理解、建模、评审与演进方法论 skill(纯方法论,无 agent / hook)。把代码、配置、文档、运行时证据转成可评审、可追溯、可再生的架构模型与图源;图源文件落盘,渲染按需本地执行,不依赖任何专有预览器。

## 组件

单一方法 skill [`architecture-method`](skills/architecture-method/SKILL.md):

- 正文:架构契约(核心原则、视角层级、证据模型、置信度分档、图表确定性、产物前自查)+ 视图选择表 + 通用工作流 + 产物形态与落点。
- `references/`:10 个视图方法文件(现状建模 / 流程映射 / 依赖影响 / 部署拓扑 / 演进规划 / 风险评审 / 遗留系统 / 干系人视图 / 架构健康 / C4)、全局架构篇配方、按步骤条件触发的配方文件。

视图按「用户要回答哪个架构问题」在 SKILL.md 视图选择表分发,做哪类读哪份。图格式选型、布局与渲染交付由 `diagramming` 插件提供(本插件声明依赖)。

## 产物落点

- 现状模型、视图、架构理解 → 项目 `docs/architecture/`（同库不同文件，不做字段级镜像）。
- 运行时链路 → 项目 `docs/flows/`。
- 技术债台账 → 项目 `docs/debt/`（一条一行；代码级债务在代码现场配 `debt-<域>-<3位序号>` 标记；无知识库时随评审报告落工作空间）。
- 过程产物（待确认点、调研基线、批次计划）→ 调用方指定的工作空间，不进 `docs/`。
- 落点优先读项目根 `AGENTS.md`「目录结构」段的文档落点；项目无 `docs/` 知识库时落工作空间，不擅自建目录。
- 引用项目内文件一律相对项目根路径，禁绝对路径。

## 图格式与交付（依赖 diagramming 插件）

- 图类型选型、DOT/Mermaid/PlantUML/Draw.io 语法与布局、源文件落盘与可选渲染，统一走 `diagramming` 插件的 `diagramming:diagram-method`（选型、可读性、落盘与渲染一体）。
- 本插件只定义架构产物（现状模型/视图/证据索引/评审/计划）的命名与落点；图源仍必须落盘，渲染工具缺失只降级、不阻塞。
- C4/Structurizr DSL 的语义建模仍在本插件（`architecture-method` 的 c4-modeling 视图）；`diagramming` 负责格式与交付，不定义架构语义。

## 分工边界

- 图格式选型、布局可读性、源文件落盘与渲染交付 → `diagramming` 插件；本插件只定义架构语义与产物。
- 结构化证据数据（调用、依赖、影响半径、执行流、社区划分）→ `code-review-graph:code-review-graph` 的图谱工具；本插件消费这些数据做架构表达。
- 代码级审查（diff 正确性/安全/性能）→ `code-review:code-review-method`；系统级架构风险展开用 `architecture-method` 的 risk-review 视图。
- 技术 spec、API 契约、数据模型设计 → `agile-dev:architect` 与 `db` / `java` / `python` 插件；本插件补现状理解与架构视图表达。
- 技术债条目、证据与整改建议由本插件产出；台账载体由项目自定，不在本插件规定。
- 本插件管「架构怎么被理解、表达、评审、演进」，不直接改业务代码、不执行部署。

## 思路来源

场景切分与证据/置信度模型思路参照 Qoder marketplace 的 architecture-visualization 插件；正文按本仓规范中文重写，并适配 Claude Code 的文件落盘与可选渲染交付方式。

## 安装

```text
/plugin install architecture@nexusops-plugins
```
