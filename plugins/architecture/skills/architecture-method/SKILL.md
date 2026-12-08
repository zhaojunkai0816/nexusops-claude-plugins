---
name: architecture-method
description: "架构理解、建模、评审与演进方法:现状系统建模、C4/Structurizr 建模、流程与链路图、依赖与变更影响、部署拓扑、架构风险与技术债评审、质量属性评估、演进迁移规划、遗留系统盘点、干系人视图、架构文档健康检查。当用户要「看系统架构、画架构图、梳理模块边界、梳理链路/数据流、谁依赖谁、改动影响面、看部署拓扑、架构评审、技术债地图、质量属性评估、规划架构演进或迁移、看不懂老系统、绞杀者改造、向高管/产品/运维解释架构、写全局架构篇、检查架构文档是否过期」,或提到 C4、架构可视化、系统建模、Structurizr 时使用。"
user-invocable: true
---

# architecture-method —— 架构理解与表达方法

把代码、配置、契约、运行时数据、文档与显式假设转成可评审、可追溯、可再生的架构产物。

先定要回答的架构问题,再选视图。图是表达手段,问题是入口。

## 核心原则

1. 证据优先:重要节点、边、风险、决策都要能追溯到代码、配置、契约、运行时数据、文档,或显式标注的假设。没有证据的结构可以画,但必须降置信度并给出验证动作。
2. 视角分离:现状、目标态、运行时观测、概念设计不得混在同一张图里而不标注。混画是架构图最常见的说谎方式。
3. 一图一问:一张图回答一个决策问题,回答多个不相关问题的图拆开。
4. 稳定标识:节点/边用稳定 ID(如 `service.order-api`),图才能再生、diff、回溯源码。
5. 渐进披露:先给高层全景,再按需下钻模块、数据、部署、风险、变更。
6. 人读摘要:每份产物带短说明,覆盖目的、受众、范围、假设、下一步。
7. 技能透明:产物注明所用视图与塑形用到的外部 skill(如 `diagramming:diagram-method`)。

## 视图选择

先判断要回答哪个架构问题,再进对应视图文件。做哪类读哪份,不必全读。

- 系统/仓库现在是什么结构?模块、边界、所有权、上下游? → [system-modeling.md](references/system-modeling.md)
- 业务动作、服务调用、事件、数据、状态怎么流动? → [flow-mapping.md](references/flow-mapping.md)
- 谁依赖谁?改动影响什么?有没有环/越界? → [dependency-impact.md](references/dependency-impact.md)
- 部署在哪?环境、集群、网络、发布路径怎么组织? → [deployment-topology.md](references/deployment-topology.md)
- 架构该怎么改?目标态、迁移切片、决策取舍? → [evolution-planner.md](references/evolution-planner.md)
- 架构健康吗?风险、技术债、质量属性够不够? → [risk-review.md](references/risk-review.md)
- 遗留系统看不懂、文档缺失,怎么安全改? → [legacy-discovery.md](references/legacy-discovery.md)
- 怎么向高管/产品/业务/运维/安全解释架构? → [stakeholder-views.md](references/stakeholder-views.md)
- 架构文档/图是否过期?和代码/ADR 是否一致? → [architecture-health.md](references/architecture-health.md)
- C4 模型、Structurizr DSL、workspace.dsl? → [c4-modeling.md](references/c4-modeling.md)
- 落/更新全局架构篇或子系统蓝图? → [system-modeling.md](references/system-modeling.md) 的「全局架构篇」节

图格式与渲染交付统一走 `diagramming` 插件,不在这里展开:

- 选型、布局、落盘与渲染交付统一走 `diagramming:diagram-method`,格式由其按图类型与规模定。

## 通用工作流

1. 定范围与问题:产品、系统、仓库、平台或某条链路?现状还是目标态?受众与要支持的决策?范围不清先问,不猜。
2. 按视图选择表进视图文件,按该视图的证据面收证据。
   - 项目已建 CRG 图谱时先用图谱,探索协议按 `code-review-graph:code-review-graph` 执行。
   - 图谱不可用才回退 Grep/Read,并在产物注明原因。
3. 建证据模型:稳定节点/边 ID、`state`、`confidence`、`owner`、`sourceRefs`(模型见下)。
4. 画已确认路径,再按视图规则补失败路径、边界与未知。
5. 分离确认与推断:未知列成验证任务,不埋进已确认路径。
6. 交付:产物落盘 + 简短摘要(问题、范围、关键结论、证据强度、未知项、下一步)+ 跑「产物前自查」。

## 证据模型

节点与边用同一套字段语义,模型可裁剪,不换私有字段语义。

节点:

```json
{
  "id": "service.order-api",
  "label": "订单 API",
  "type": "service | module | database | queue | external-system | actor | capability | cloud-resource | decision | risk",
  "state": "current | target | deprecated | proposed | unknown",
  "owner": "已知时的团队或责任人",
  "description": "一句话可读说明",
  "sourceRefs": ["path/to/file.ts:10-80", "docs/adr-xxx.md"],
  "confidence": "high | medium | low | unknown"
}
```

边。`sync`/`protocol` 不确定写 `unknown`,不猜。边也要稳定 ID,没有 ID 的关系无法评审、diff、追踪:

```json
{
  "id": "edge.order-api-to-payment",
  "from": "service.order-api",
  "to": "service.payment-provider",
  "type": "calls | reads | writes | publishes | subscribes | depends-on | deploys-to | owns | replaces | validates",
  "sync": "sync | async | batch | unknown",
  "protocol": "HTTP | gRPC | SQL | Kafka | S3 | file | in-process | unknown",
  "description": "这条关系上流过什么",
  "sourceRefs": ["src/order/paymentClient.ts"],
  "confidence": "high | medium | low | unknown"
}
```

证据类型七种:code(imports、handler、client、repository、测试)、contract(OpenAPI、AsyncAPI、Protobuf、GraphQL、事件 schema)、config(环境变量、服务发现、路由、feature flag、包清单)、data(schema、迁移、SQL、ORM 映射、血缘作业)、runtime(日志、trace、指标、服务注册表、部署清单)、document(README、ADR、设计文档、runbook、复盘)、human-assumption(显式标注的假设)。

模型来源优先级:

1. 结构化图谱:已建 CRG 图谱先取调用、依赖、影响半径等确定性数据。
2. 契约与配置:OpenAPI、AsyncAPI、IaC、服务注册、CI 配置。
3. 代码与测试:入口点、handler、client、repository、集成测试、fixture。
4. 文档:README、ADR、设计文档。
5. 人的假设:必须标 `human-assumption` 并给验证动作。

模型校验规则:

- 仅运行时观察到、无法在静态结构确认的关系,`confidence` 不高于 medium。
- `sourceRefs` 用相对项目根路径,真实现状模型必须可解析。
- 示例模型允许 `metadata.sourceRefPolicy = "illustrative"`,并说明路径不保证可解析。
- 不把字段存在当作业务动作存在。
- 不把 UI 存在当作后端行为存在。
- 不把 fixture 存在当作生产默认存在。

## 证据与置信度

| 置信度 | 含义 | 典型来源 |
| --- | --- | --- |
| high | 直接证据 | 代码、配置、schema、API 契约、IaC、运行时遥测、权威文档 |
| medium | 多个部分信号一致,但无直接来源确认 | 命名 + 路由 + 测试三方吻合 |
| low | 从命名、目录、惯例或人的假设推断 | 目录结构、README 措辞 |
| unknown | 有意标出的未知区域 | 待调查项 |

- 现状节点至少要有 high 或 medium 证据。
- 目标态节点可以没有代码证据,但必须标 `target` / `proposed`。
- 仅运行时的关系不得当作静态设计呈现,除非已确认。
- 推断关系必须带较低置信度 + 一条验证任务。

## 图表确定性(P0)

图不能比正文更确定。正文说未知,图就必须标 `unknown` 或从已确认路径中移出。

- 推断的节点、参与者、边界、状态、流步骤,在图中标 `inferred` / `assumed`。
- 不因「图画完整更好看」把关键未知补成 happy path。优先「已确认的部分路径 + 待验证分支」。
- 结构证据不是行为证据:字段、表、枚举、计数器只证明数据形状。缺 handler、job、callback、事件处理器、测试、trace 时,把已确认结构与推断机制分开。
- UI 证据不是后端行为:表单、页面、路由、page object 只证明交互与载荷。
  - 图中用 `UI:` / `Form:` / `Route:` 标注,不用「创建客户」这类业务完成态标签。
- fixture 证据不是生产行为:factory、fixture、seed 只证明样本形状与默认值形态。
  - 正文写「Factory 样本默认…」,生产 handler 与副作用保持 unknown。
- Mermaid 流程图先声明所有节点的稳定 ID 与可读标签,再连边,避免悬空端点与 ID 不一致。

## 视觉与边界约定

- 人、系统、服务、模块、数据库、队列、外部系统、基础设施用不同形状或标签区分。
- 边标签写关系类型。
  - 数据与调用:calls、reads、writes、publishes、subscribes。
  - 部署与所有权:deploys-to、owns、depends-on、secures、routes-to。
- 边界显式标注:系统边界、团队边界、信任边界、网络边界、数据所有权边界、部署环境。
- 优先多张聚焦图,不画一张没人读得懂的巨图。
- 需要长期维护的图优先文本源(DOT、DSL、Mermaid),不产二进制图片作为唯一产物。

## 产物形态与落点

标准产物(视任务裁剪,不机械凑齐):

```text
<view-name>.md               # 说明、假设、阅读顺序
<view-name>.dsl|dot|mmd|puml # 图源
<view-name>.evidence.md      # 支撑文件、文档、trace、配置
<view-name>.summary.md       # 摘要、下一步、维护说明
```

- 图源必须写成真实文件,不在聊天回复内联全文。用户明确要求看内容时,摘录不超过 20 行。
- 文件名 = 内容语义(系统/域/链路/视图名),禁里程碑/版本/日期标签。版本与状态进文头元信息行。
- 说明文档里的结构性断言标注 `file:line`(相对项目根)。
- 链路/时序类说明文档配 mermaid 图源。
- 推断与未知显式标注(`assumed`/`inferred`/`unknown`),不混进已确认叙述。
- 落点读项目根 `AGENTS.md`「目录结构」段。默认 `docs/architecture/`(现状模型/视图/全局架构篇)与 `docs/flows/`(运行时链路)。
- 新建文档先跑 `nexusops-knowledge docs new architecture|flow --slug <kebab>` 建骨架(文头与固定小节),再按视图方法填内容。
- 项目无 `docs/` 知识库时落调用方指定的工作空间。过程态(待确认点、调研基线、批次计划)不进 `docs/`。
- 带保鲜协议字段(`source_files`/`anchor_commit`)的知识文档挂 frontmatter。
  - 字段语义按 `ainmm:ainmm-knowledge` 文头元数据节。
- 全局架构篇最小形态:L1 系统上下文 + L2 容器/模块两级视图,业务应用补 L0 能力/领域映射,每个视图配图源与证据索引。

## 反模式

- 用户说要什么图就直接开画:先定要回答的架构问题,否则交付的图答非所问。
- 为显得全面把所有视图都跑一遍:产出没人读的文档,成本全落在维护。
- 用 DOT 硬画 C4 语义:失去可维护的 C4 模型,C4 语义进 [c4-modeling.md](references/c4-modeling.md)。

## 产物前自查

- [ ] 每个节点/边/风险都有证据或显式假设。
- [ ] 现状/目标/运行时没有混画未标注。
- [ ] 图与正文的确定性一致,未知没有被补成完整路径。
- [ ] 结构、UI、fixture 证据没有被当作行为证据。
- [ ] 图源已落盘,引用路径为相对项目根路径。
- [ ] 产物落点符合项目文档地图,过程态没有混进知识库。
