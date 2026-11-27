# architecture

架构理解、建模、评审与演进方法论 skill 集（纯方法论，无 agent / hook）。把代码、配置、文档、运行时证据转成可评审、可追溯、可再生的架构模型与图源；图源文件落盘，渲染按需本地执行，不依赖任何专有预览器。

## 组件

| Skill | 用途 |
| --- | --- |
| [`explore`](skills/explore/SKILL.md) | 路由：按「架构问题」选择最小场景组合，再选图格式（可手动 `/architecture:explore`） |
| [`system-modeling`](skills/system-modeling/SKILL.md) | 现状系统建模：证据驱动的系统边界、模块、所有权、上下游；业务应用按能力/实体/租户/生命周期建模 |
| [`flow-mapping`](skills/flow-mapping/SKILL.md) | 业务动作、服务调用、事件、数据、状态如何流动：同步异步、失败路径、数据敏感度 |
| [`dependency-impact`](skills/dependency-impact/SKILL.md) | 依赖图与变更影响：耦合、环、分层越界、所有权边、改动波及面 |
| [`deployment-topology`](skills/deployment-topology/SKILL.md) | 运行与部署拓扑：环境、集群、网络、CI/CD、云资源、发布路径 |
| [`evolution-planner`](skills/evolution-planner/SKILL.md) | 现状↔目标差距、迁移切片、排序、架构决策与路线图 |
| [`risk-review`](skills/risk-review/SKILL.md) | 证据驱动的架构评审：质量属性、技术债、风险登记、整改优先级 |
| [`legacy-discovery`](skills/legacy-discovery/SKILL.md) | 低证据遗留系统：未知所有权、隐藏依赖、批处理、数据耦合、绞杀者改造 |
| [`stakeholder-views`](skills/stakeholder-views/SKILL.md) | 按受众（高管/产品/业务/研发/运维/安全）裁剪视图、语言与交付物 |
| [`architecture-health`](skills/architecture-health/SKILL.md) | 产物与代码/配置/运行时/ADR 的一致性、过期检测、diff、CI 式检查 |
| [`c4-modeling`](skills/c4-modeling/SKILL.md) | C4 / Structurizr DSL 基础：landscape / context / container / component |

共享参考在 [`references/`](references/)：架构契约、证据模型、业务应用适配度。图格式选型、布局与渲染交付由 `diagramming` 插件提供（本插件声明依赖）。

## 产物落点

- 现状模型、视图、架构理解 → 项目 `docs/architecture/`（同库不同文件，不做字段级镜像）。
- 运行时链路 → 项目 `docs/flows/`。
- 技术债台账 → 项目 `docs/debt/`（一条一行；代码级债务在代码现场配 `debt-<域>-<3位序号>` 标记；无知识库时随评审报告落工作空间）。
- 过程产物（待确认点、调研基线、批次计划）→ `.claude/specs/architecture-<scope>/`，不进 `docs/`。
- 落点优先读项目根 `AGENTS.md`「目录结构」段的文档落点；项目无 `docs/` 知识库时落工作空间，不擅自建目录。
- 引用项目内文件一律相对项目根路径，禁绝对路径。

## 图格式与交付（依赖 diagramming 插件）

- 图类型选型、DOT/Mermaid/PlantUML/Draw.io 语法与布局、源文件落盘与可选渲染，统一走 `diagramming` 插件的 skill：`diagramming:diagram-format-selection` / `diagramming:graphviz-diagrams` / `diagramming:mermaid-diagrams` / `diagramming:drawio-delivery`。
- 本插件只定义架构产物（现状模型/视图/证据索引/评审/计划）的命名与落点；图源仍必须落盘，渲染工具缺失只降级、不阻塞。
- C4/Structurizr DSL 的语义建模仍在本插件（`c4-modeling`）；`diagramming` 负责格式与交付，不定义架构语义。

## 分工边界

- 图格式选型、布局可读性、源文件落盘与渲染交付 → `diagramming` 插件；本插件只定义架构语义与产物。
- 结构化证据数据（调用、依赖、影响半径、执行流、社区划分）→ [`code-review-graph:code-review-graph`](../code-review-graph/skills/code-review-graph/SKILL.md) 的图谱工具；本插件消费这些数据做架构表达。
- 代码级审查（diff 正确性/安全/性能）→ [`code-review:code-review-method`](../code-review/skills/code-review-method/SKILL.md)；系统级架构风险展开用 `risk-review`。
- 技术 spec、API 契约、数据模型设计 → `agile-dev:architect` 与 `db` / `java` / `python` 插件；本插件补现状理解与架构视图表达。
- 技术债台账的准入判据、编号、偿还闭环与保鲜 → `knowledge:knowledge-debt`；本插件只产债务条目、证据与整改建议。
- 本插件管「架构怎么被理解、表达、评审、演进」，不直接改业务代码、不执行部署。

## 思路来源

场景切分与证据/置信度模型思路参照 Qoder marketplace 的 architecture-visualization 插件；正文按本仓规范中文重写，并适配 Claude Code 的文件落盘与可选渲染交付方式。

## 安装

```text
/plugin install architecture@nexusops-plugins
```
