---
name: diagramming
description: "通用图格式选型与交付:Graphviz DOT、Mermaid、Structurizr DSL、Draw.io 的选型、可读性纪律与落盘渲染。当用户要「画流程图/时序图/状态图/ER 图/类图/组件图/部署图/依赖图/时间线/甘特图/用户旅程/思维导图」,或问「用什么格式画图、Mermaid 还是 Graphviz、DOT 怎么选、图怎么落盘/渲染、图太大怎么办」,或提到 Graphviz、DOT、Mermaid、Draw.io、diagrams.net 时使用。"
user-invocable: true
---

# diagramming —— 图格式选型与交付

先确定图要回答什么问题,再选图类型与格式。格式是表达手段,不是目标,不要从最熟悉的格式倒推问题。

## 选型工作流

1. 明确问题与受众:图支持什么决策、谁看、范围多大。
2. 按「图类型选型」表定图类型与格式,一个问题一张图。
3. 出图进对应格式工作流,按「格式工作流分派」进视图文件。
4. 交付:图源落盘 + 摘要 + 未知项,渲染按 [delivery-recipes.md](references/delivery-recipes.md) 降级。

用户只要选型建议、不落盘不出图:给选型结论(图类型 + 格式 + 一句话理由)即可,不强行生成文件。

## 图类型选型

| 图类型 | 首选 | 备选 | 说明 |
| --- | --- | --- | --- |
| 业务流程 / 决策路径 | Mermaid flowchart | Graphviz DOT | 小图用 Mermaid,多分支/稠密用 DOT |
| 时序 / 服务调用 | Mermaid sequence | 拆场景多图 | 参与方 ≤10 用 Mermaid;>10 拆场景多张图 |
| 状态机 / 生命周期 | Mermaid state | Graphviz DOT | 状态多、分支复杂用 DOT |
| ER / 数据模型 | Mermaid erDiagram | Graphviz DOT | 域内 ≤8 表;跨域总览用 DOT |
| 类图 / 组件图 | Mermaid class | Graphviz DOT | 简单类图用 Mermaid;组件/结构总览用 DOT |
| 部署 / 运行时拓扑 | Graphviz DOT | Mermaid flowchart | 分层:入口 → 应用 → 数据;简单部署用 Mermaid |
| 依赖 / 影响 / 血缘 | Graphviz DOT | — | 稠密关系、需要布局控制 |
| 时间线 / 路线图 | Mermaid timeline / gantt | Markdown 表格 | 阶段与顺序 |
| 用户旅程 | Mermaid journey | Markdown + 小图 | 体验阶段、触点、情绪 |
| 思维导图 / 组织图 | Mermaid mindmap / DOT | — | 小图 Mermaid,大图 DOT |
| C4 系统上下文/容器/组件 | Structurizr DSL | DOT | 语义归 `architecture:architecture` |
| 可编辑交付 | Draw.io | — | 仅用户明确要求时 |

格式决策规则:

- 默认先问「要不要长期维护」:需要维护 → 文本源(Mermaid / DOT / Structurizr DSL),一次性截图也由文本源导出。
- Markdown 原生优先:图要嵌在 README/文档里且规模小 → Mermaid。
- 稠密、多分支、需要过滤/布局控制 → Graphviz DOT。
- 需要严格 UML 语义 → 本仓无 PlantUML 收录工具:简单类图用 Mermaid、结构总览用 DOT,严格语义缺口如实告知用户。
- C4 语义明确 → Structurizr DSL,语义建模交给 `architecture:architecture`。
- 需要人工继续编辑 → Draw.io,仅明确要求时。
- 不产二进制图片作为唯一产物:PNG/SVG 是导出物,源文件必须保留。
- 一张图一个问题:超过约 25 个节点或语义混杂时拆图 + 索引。

规模阈值:

| 图 | 建议上限 | 超出后 |
| --- | --- | --- |
| Mermaid flowchart | ~15 节点 | 换 DOT 或拆图 |
| Mermaid sequence | ~10 参与方 | 拆场景为多张图 |
| Mermaid ER | ~8 实体 | 按域拆 + 总览图 |
| DOT | ~25 节点/图 | 分簇 + 拆图 |
| 任何图 | 一屏不可读 | 拆图 + 索引 |

## 格式工作流分派

按选定格式进对应视图文件,做哪类读哪份:

- 流程、时序、状态、ER、类图、时间线、甘特、旅程、思维导图 → [mermaid.md](references/mermaid.md)
- 依赖、影响、血缘、部署拓扑、稠密关系、多分支大图 → [graphviz.md](references/graphviz.md)
- 可编辑 Draw.io / diagrams.net 交付(明确要求时) → [drawio.md](references/drawio.md)
- C4 语义建模 → `architecture:architecture`,本插件只负责交付
- 渲染命令、语法检查与工具缺失降级 → [delivery-recipes.md](references/delivery-recipes.md)

## 可读性与布局

图的唯一目的是让人快速理解;布局、标签、颜色都服务于这个目标。

视觉编码:

| 元素 | 编码建议 |
| --- | --- |
| 类型 | 人/角色椭圆或人形;系统/服务圆角框;数据库圆柱;队列圆柱;外部系统虚线框 |
| 状态 | 现状实线;目标态/提案用虚线或不同底色;推断关系用虚线 |
| 关系 | 边标签写关系类型,词表见表下 |
| 边界 | 系统/团队/信任/网络/环境用 cluster 或分区 |
| 风险 | 颜色/线宽高亮,图例说明等级;不要用颜色表达未定义语义 |
| 未知 | 单独 cluster、问号标记或 `unknown` 标签 |

关系词表:calls、reads、writes、publishes、subscribes、depends-on、deploys-to、owns、routes-to。

布局原则:

- 一张图一个信息,超过约 25 个节点拆图。
- 稠密 DOT 默认 `rankdir=TB`;短线性链可用 `rankdir=LR`,宽度可控。
- 分层:入口 → 应用 → 数据;或 业务 → 系统 → 容器。
- 分簇按域/团队/环境,不要按文件名。
- 节点标签短、业务语言;技术标识放 ID/注释/说明文档。
- 边尽量少交叉;交叉多说明该拆图或分组。
- 图例只放图里实际用到的编码。

文字与可访问性:

- 不只靠颜色区分(红绿盲友好):同时用线型、形状、标签。
- 对比度足够;浅色底 + 深色字。
- 字体大小一致;图内不写长句。
- 图旁配一段摘要:目的、受众、范围、怎么读、未知项。
- 需要打印/汇报时,导出 SVG/PNG 并检查缩放后是否可读。

常见问题:

| 问题 | 修正 |
| --- | --- |
| 节点太多 | 拆图 + 索引图 |
| 边像蜘蛛网 | 分簇、过滤边、拆图 |
| 标签太长 | 短标签 + 说明文档 |
| 颜色太多 | 限制语义色板,图例说明 |
| 只有图没有说明 | 补摘要与阅读顺序 |
| 只有 PNG | 保留源文件 |

## 交付铁律

1. 图源必须落盘:`.dot` / `.mmd` / `.puml` / `.dsl` / `.drawio` 写成真实文件,不在聊天回复里内联全文;目标文档自身承载图源时(Markdown 内嵌 Mermaid 代码块)随文档落盘,不另拆文件。
2. 回复只引用路径:需要展示时内联不超过 20 行摘录,并说明完整内容在文件里。
3. 相对路径:产物中引用项目内文件一律相对项目根,禁绝对路径。
4. 源文件优先:PNG/SVG 是导出物,不是唯一真相源,源文件必须保留并可 diff。
5. 工具缺失不阻塞:渲染工具没装就保留源文件 + 说明如何安装,不假装已生成图。

落点:

- 跟随调用方插件或项目文档地图的约定(如 architecture 落 `docs/architecture/`,flows 落 `docs/flows/`)。
- 无约定时:与对应说明文档同目录、同语义名。
- 过程态(待确认、调研基线、批次计划)落工作空间,不进知识库。
- 文件名 = 内容语义,禁里程碑/版本/日期标签;版本与状态进文头。

## 选型反模式

- 说「画个图」就挑最熟的格式:没先定问题,图答错问题,返工重画。
- 小图用 DOT 过度工程、大图用 Mermaid 硬塞:规模与格式错配,图或难维护或不可读。
- C4 语义硬画成 DOT:失去可维护的架构模型,图与语义脱节。
- 数据图表当软件图,或反过来:用错工具,读者预期落空。
- 只交付 PNG:不可 diff、不可维护,源文件丢失后无法改。

## 产物前自查

- [ ] 文件已落盘,路径存在。
- [ ] 已装渲染工具时跑过语法检查/导出;未装已如实说明。
- [ ] 节点 ID 稳定、边端点存在、没有悬空引用。
- [ ] 图与说明文档的确定性一致(未知没有被补成完整路径)。
- [ ] 产物内引用路径为相对项目根路径。
- [ ] 图源与文档同语义命名,版本/状态在文头而非文件名。
