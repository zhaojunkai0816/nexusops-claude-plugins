# 现状系统建模(system-modeling)

回答:这个系统/仓库/平台现在是什么?主要部分、边界、所有者、上下游关系是什么?

这是视图,不是图类型。产物可含 C4、依赖、模块、上下文视图,唯一真相源是一份当前态证据模型。只输出现状架构模型(证据节点、边、视图)与摘要块,不附「质量门发现」「整改建议」「技术债清单」,那些归 [risk-review.md](risk-review.md) / [evolution-planner.md](evolution-planner.md)。

## 工作流

1. 定范围:产品/系统/仓库/平台,只做现状,除非用户明确要目标态。
2. 收集证据:项目已建 CRG 图谱时先查图谱,探索协议按 `code-review-graph:code-review-graph` 执行,图谱不可用才回退 Grep/Read,并在产物注明原因。再读 README、包/构建文件、服务边界、路由、API、数据库、IaC、ADR、代码入口。
   - 从代码反推的入口清单、反推顺序与置信度判定,做本步前读 [code-to-architecture-recipes.md](code-to-architecture-recipes.md)。
3. 业务应用加深:若目标是业务应用,按 [business-application-fitness.md](business-application-fitness.md) 检查领域实体、schema/迁移、路由/controller、权限、租户/组织边界、生命周期状态、测试/fixture/seed、指令文件。
4. 建证据模型:稳定节点/边 ID、`state`、`confidence`、`owner`、`sourceRefs`。
5. 选最小视图:通常业务能力/系统上下文先出,容器/组件只在证据支持时下钻。
   - 画全景/上下文前读 [system-landscape-recipes.md](system-landscape-recipes.md)(视图步骤与 DOT 模板)。
6. 对齐确定性:推断的参与者、租户边界、权限、集成,在正文和图里标 `assumed` / `inferred` / `unknown`。
7. 分离确认与推断:未知列成验证任务,不埋进已确认路径。
8. 路由下一步:更具体的问题进 [flow-mapping.md](flow-mapping.md) / [dependency-impact.md](dependency-impact.md) / [deployment-topology.md](deployment-topology.md) / [risk-review.md](risk-review.md)。

## 业务应用建模

业务应用先讲产品领域,再讲实现栈。建模顺序、证据面与证据边界按 [business-application-fitness.md](business-application-fitness.md):

- 用业务语言命名参与者、实体、能力、工作流。
- 展示有证据的权限、租户、组织、工作区、角色、成员边界。
- 识别数据存储、schema 所有权、生命周期状态、审计历史、软删除、导入导出、事务边界(有证据时)。
- 至少给一条端到端业务路径候选,需要图时进 [flow-mapping.md](flow-mapping.md)。

## 建模纪律

- 不把目录结构当运行时架构,除非调用/配置确认。
- 外部系统、内部容器、模块、数据存储保持不同语义层级。
- 低置信度区域如实记录,不抹平成图。
- 现状证据门槛按 [../SKILL.md](../SKILL.md)「证据与置信度」节,`sourceRefs` 协议按「证据模型」节。
- 业务应用输出纪律按 [business-application-fitness.md](business-application-fitness.md)「输出纪律」节。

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
