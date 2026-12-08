# 现状系统建模(system-modeling)

回答:这个系统/仓库/平台现在是什么?主要部分、边界、所有者、上下游关系是什么?

这是视图,不是图类型。产物可含 C4、依赖、模块、上下文视图,唯一真相源是一份当前态证据模型。只输出现状架构模型(证据节点、边、视图)与摘要块,不附「质量门发现」「整改建议」「技术债清单」,那些归 [risk-review.md](risk-review.md) / [evolution-planner.md](evolution-planner.md)。

## 工作流

1. 定范围:产品/系统/仓库/平台,只做现状,除非用户明确要目标态。
2. 收集证据:项目已建 CRG 图谱时先查图谱,探索协议按 `code-review-graph:code-review-graph` 执行,图谱不可用才回退 Grep/Read,并在产物注明原因。再读 README、包/构建文件、服务边界、路由、API、数据库、IaC、ADR、代码入口。
   - 从代码反推的入口清单、反推顺序与置信度判定,做本步前读本文「从代码反推架构」节。
3. 业务应用加深:若目标是业务应用,按本文「业务应用适配度与建模」节检查领域实体、schema/迁移、路由/controller、权限、租户/组织边界、生命周期状态、测试/fixture/seed、指令文件。
4. 建证据模型:稳定节点/边 ID、`state`、`confidence`、`owner`、`sourceRefs`。
5. 选最小视图:通常业务能力/系统上下文先出,容器/组件只在证据支持时下钻。
   - 画全景/上下文前读本文「系统全景与上下文视图」节(视图步骤与 DOT 模板)。
6. 对齐确定性:推断的参与者、租户边界、权限、集成,在正文和图里标 `assumed` / `inferred` / `unknown`。
7. 分离确认与推断:未知列成验证任务,不埋进已确认路径。
8. 路由下一步:更具体的问题进 [flow-mapping.md](flow-mapping.md) / [dependency-impact.md](dependency-impact.md) / [deployment-topology.md](deployment-topology.md) / [risk-review.md](risk-review.md)。

## 建模纪律

- 不把目录结构当运行时架构,除非调用/配置确认。
- 外部系统、内部容器、模块、数据存储保持不同语义层级。
- 低置信度区域如实记录,不抹平成图。
- 现状证据门槛按 [../SKILL.md](../SKILL.md)「证据与置信度」节,`sourceRefs` 协议按「证据模型」节。
- 业务应用输出纪律按本文「业务应用适配度与建模」节的输出纪律。

## 系统全景与上下文视图

| 视图 | 回答 | 范围 |
| --- | --- | --- |
| System landscape | 一组系统如何构成更大图景 | 多系统/平台级，不展开内部 |
| System context | 目标系统是谁在用、依赖哪些外部系统、边界在哪 | 单个系统，系统是一个盒子 |
| Container | 系统由哪些可部署/可独立拥有的单元组成 | 单个系统内部 |
| Component | 某容器内部构建块 | 单个容器内部 |

先 landscape 或 context，再按需下钻。不要从容器/组件开始画全景。

全景视图步骤：

1. 列出系统/平台/产品线，标边界与所有权。
2. 标系统之间的主要关系（调用、数据交换、共享存储、事件）。
3. 标外部参与者与外部系统。
4. 标团队/组织边界（有证据时）。
5. 标未知区域。
6. 一张图一个视角：业务全景、集成全景、所有权全景分开。

上下文视图步骤：

1. 目标系统画成一个盒子。
2. 列出人/角色（actor）。
3. 列出外部系统（支付、短信、对象存储、第三方 API）。
4. 标关系方向与协议。
5. 标系统边界与信任边界。
6. 内部容器/模块不出现在上下文图。

DOT 示例（通用）：

```dot
digraph context {
  rankdir=LR;
  graph [fontname="Helvetica"];
  node  [shape=box, style="rounded,filled", fillcolor="#F5F7FA"];
  edge  [fontname="Helvetica", fontsize=10];

  customer [label="客户", shape=ellipse, fillcolor="#FFF4E5"];
  admin    [label="运营", shape=ellipse, fillcolor="#FFF4E5"];
  system   [label="订单平台", fillcolor="#E8F1FF", penwidth=2];
  payment  [label="支付网关", shape=box, style="dashed"];
  notify   [label="消息服务", shape=box, style="dashed"];

  customer -> system [label="下单/查询"];
  admin    -> system [label="运营操作"];
  system   -> payment [label="支付 (HTTPS)"];
  system   -> notify  [label="通知 (async)"];
}
```

虚线/浅色表示外部系统或推断关系，配图例说明。

## 从代码反推架构

入口清单。按语言/栈找这些证据，逐项记录路径与置信度：

| 证据 | 典型位置 | 证明什么 |
| --- | --- | --- |
| 构建/包清单 | `pom.xml`、`build.gradle`、`package.json`、`pyproject.toml`、`go.mod` | 模块、依赖、技术栈 |
| 服务入口 | `main`、`Application`、`app.py`、`server.ts` | 可运行单元 |
| 路由/控制器 | controller、router、handler、views | 对外接口 |
| API 契约 | OpenAPI、AsyncAPI、Protobuf、GraphQL schema | 接口与事件契约 |
| 数据访问 | repository、DAO、ORM model、migration | 数据存储与 schema |
| 消息 | 生产者/消费者、topic、queue 配置 | 异步集成 |
| 外部客户端 | HTTP client、SDK、feign、fetch wrapper | 外部系统依赖 |
| 配置 | env、yaml、config server、feature flag | 环境与开关 |
| 部署 | Dockerfile、compose、Helm、K8s、Terraform | 运行时拓扑 |
| 测试 | 集成测试、契约测试、fixture | 已验证行为与样本 |

反推顺序：

1. 可运行单元：几个服务/应用？各自入口在哪？
2. 对外接口：路由/契约/事件。
3. 数据所有权：每个服务写哪些库/表，跨库访问是风险信号。
4. 集成关系：同步调用、异步消息、共享存储、文件交换。
5. 横切能力：鉴权、日志、配置、任务调度。
6. 部署形态：容器/进程/无服务器与环境。

置信度判定：

| 证据组合 | 置信度 |
| --- | --- |
| 入口 + 路由 + 契约/测试 | high |
| 入口 + 命名/目录 + 部分路由 | medium |
| 仅目录/命名/README | low |
| 无证据但业务上应有 | unknown |

不要推断的事：

- 工具类包 ≠ 独立服务。
- 共享库 ≠ 共享数据库。
- 命名像微服务 ≠ 独立部署。
- README 架构图 ≠ 现状（可能过期）。

## 业务应用适配度与建模

当目标是业务应用（CRM、ERP、电商、项目管理、开票、账务、LMS、CMS 等工作流密集型产品）时，架构模型必须先把产品领域讲清楚，再讲实现栈。仅输出框架、包、构建命令摘要不算架构理解。

建模顺序：

1. 业务参与者与能力：用业务语言命名客户、运营、管理员、合作伙伴等角色，以及产品提供的能力（下单、开票、对账、审批、发布）。
2. 核心实体与工作流：业务实体、聚合边界、关键状态机与端到端业务流程。
3. 权限与租户边界：角色、权限、组织/工作区/租户/成员关系、数据可见性。
4. 数据所有权与生命周期：谁拥有哪类数据、审计历史、软删除、导入导出、保留策略、事务边界。
5. 实现栈：容器、服务、模块、数据库、队列、外部集成，在业务语义之后下钻。

业务应用输出纪律：

- 用业务语言命名参与者、实体、能力、工作流。
- 展示有证据的权限、租户、组织、工作区、角色、成员边界。
- 识别数据存储、schema 所有权、生命周期状态、审计历史、软删除、导入导出、事务边界(有证据时)。
- 至少给一条端到端业务路径候选,需要图时进 [flow-mapping.md](flow-mapping.md)。
- 业务应用输出不得只有技术栈摘要。
- 业务实体、工作流、权限、生命周期断言都要证据引用或显式低置信度验证任务。
- 场景关键实体/包/handler/集成/生命周期机制缺失时，靠近架构摘要显式说明「本业务模型结构上不完整」，不要只埋在末尾的验证缺口里。
- 图不能比正文更确定：正文说未知的参与者、边界、集成，图里必须标 unknown/inferred 或从已确认路径移出。

必须检查的证据面：

| 面 | 看什么 | 证明什么 |
| --- | --- | --- |
| 领域模型 | schema、迁移、ORM 映射、领域对象 | 数据形状、关系、约束 |
| 入口与路由 | controller、route、handler、API 契约 | 可用操作与载荷 |
| 权限 | policy、role、guard、中间件、租户过滤 | 权限模型声明与执行点 |
| 生命周期 | 状态字段、状态机、事件、job | 状态转换与副作用（需 handler/job 证据） |
| 审计与历史 | audit 表、事件日志、版本字段 | 可追溯性 |
| 测试与 fixture | 集成测试、factory、seed | 已验证行为与样本形状 |
| 指令文件 | AGENTS.md / CLAUDE.md / 项目 rules | agent 是否有业务上下文与回归约束 |

证据边界（P0）：

- 目录名不等于边界：workspace/tenant/permission 边界不能仅凭目录或指令文件路径确认为架构事实。
  - 必须有 schema、policy、controller、测试或产品文档证据。
  - 证据缺失时标 low/unknown 并给验证动作。
- 结构、UI、fixture 三类证据边界按 [../SKILL.md](../SKILL.md)「图表确定性」节执行。
- 业务动作证据：创建、递增、分配、执行、发送、移动、完成、删除、扣款、持久化等动作要有 handler/service/job/trace 证据。
- 缺失的领域规则是发现，不是省略：指令文件或文档缺业务上下文、回归约束时，列为 finding，不静默略过。

业务应用产物：

- `business-architecture.md` 或 `architecture-understanding.md`：领域导向的架构理解（参与者、能力、实体、边界、关键工作流、未知项）。
- `system-context.dsl|dot|mmd`：业务参与者、外部系统、系统边界。
- `system-model.evidence.md`：每个业务断言的证据、置信度、未知项。
- 关键工作流候选 → 交给 [flow-mapping.md](flow-mapping.md) 画端到端链路。

agent-readiness 检查。评估「agent 能否在这个仓库安全工作」时，检查：

- 指令文件是否包含业务上下文、术语表、回归约束、验证命令。
- 领域规则是否有唯一真相源（domain 文档/契约/测试），还是散落在代码注释里。
- 测试是否覆盖关键业务路径与失败分支。
- fixture 是否可复用。
- 是否有明确的分层边界与命名约定，减少 agent 误改面。
- 缺失项写成 finding：影响、证据、建议，不夸大、不补脑。

## 全局架构篇

要落/更新 `docs/architecture/` 全局架构篇或子系统蓝图时读本节。路由与场景选择归 SKILL.md 视图选择表，本节给全局篇的执行细节：场景组合、最小视图、证据要求、图源落点与交付自查。落盘时先跑 `nexusops-knowledge docs new architecture --slug <kebab>` 建骨架（边界 / 视图 / 关键决策 / 失败模式 / 部署），本节方法填内容。

1. 选场景：有代码现状按本文出证据模型。
   - 项目初始化或无代码的目标态按 [c4-modeling.md](c4-modeling.md) 建模，节点 `state` 标 `proposed` / `target`。
2. 最小视图：L1 系统上下文 + L2 容器/模块，业务应用补 L0 业务能力与领域划分。
   - 一图一问，不把依赖、流程、部署、风险塞进同一张图。
3. 证据：节点与边带稳定 ID、`state`、`confidence`、`sourceRefs`（相对项目根）。
   - 未知项显式列出并给验证动作。
   - 图与正文确定性一致，未知不补成 happy path。
4. 图源落盘：按 `diagramming:diagram-method` 选型，图源文件落 `docs/architecture/`，正文引用路径不内联全文。
   - 稠密、多分支用其 graphviz 视图，文档内嵌小型图用其 mermaid 视图。
5. 交付前：跑 [../SKILL.md](../SKILL.md) 的「产物前自查」。
   - 落点、准入、内容最低集合遵循项目文档地图，无项目约定时默认 `docs/architecture/`。

全局架构篇与 story 级技术 spec 是两层：全局篇跨需求长期演进，spec 只引用不复制。story 级决策、字段级 schema、批次计划、待确认点不进全局篇。

## 产物

- `system-model.dsl|dot|mmd`:所选层级下的现状结构源。
- `system-context.dsl|dot|mmd`:边界视图(参与者、外部系统、主要关系)。
- `system-model.evidence.md`:节点/边/假设/置信度/未知项索引。
- `system-model.summary.md`:范围、重要关系、证据强度、验证缺口。
- 业务应用可加 `architecture-understanding.md` 或 `business-architecture.md`。
- 领域术语多义/易混时加 `domain-glossary.md`(术语、定义、同义词、代码与文档出处)。

所有图源落盘,不在聊天内联全文。

## 自查补充

交付前跑 [../SKILL.md](../SKILL.md)「产物前自查」,另确认现状范围没有被目标态或建议段污染。
