---
name: system-modeling
description: "证据驱动的现状架构建模，未知项显式列出。当用户要「理解这个系统/仓库/平台现在是什么结构、画系统上下文/容器/模块图、梳理模块边界和所有权、从代码反推架构、业务应用按能力/实体/租户建模」时使用。"
user-invocable: false
---

# system-modeling —— 现状系统建模

回答：这个系统/仓库/平台现在是什么？主要部分、边界、所有者、上下游关系是什么？

这是场景 skill，不是图类型 skill。产物可含 C4、依赖、模块、上下文视图，唯一真相源是一份当前态证据模型。只输出现状架构模型（证据节点、边、视图）与摘要块，不附「质量门发现」「整改建议」「技术债清单」，那些归 `architecture:risk-review` / `architecture:evolution-planner`。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

场景 references 按工作流步骤条件触发加载，不必全读。

输出 C4 时用 `architecture:c4-modeling`；稠密模块/关系图用 `diagramming:graphviz-diagrams`。目标若是业务应用，读 [../../references/business-application-fitness.md](../../references/business-application-fitness.md)。

## 工作流

1. 定范围：产品/系统/仓库/平台，只做现状，除非用户明确要目标态。
2. 收集证据：项目已建 CRG 图谱时先查图谱，探索协议按 `code-review-graph:code-review-graph` 执行，图谱不可用才回退 Grep/Read，并在产物注明原因。再读 README、包/构建文件、服务边界、路由、API、数据库、IaC、ADR、代码入口。从代码反推的入口清单、反推顺序与置信度判定必读 [references/code-to-architecture-recipes.md](references/code-to-architecture-recipes.md)。
3. 业务应用加深：若目标是业务应用，按 `business-application-fitness.md` 检查领域实体、schema/迁移、路由/controller、权限、租户/组织边界、生命周期状态、测试/fixture/seed、指令文件。
4. 建证据模型：稳定节点/边 ID、`state`、`confidence`、`owner`、`sourceRefs`。
5. 选最小视图：通常业务能力/系统上下文先出，容器/组件只在证据支持时下钻。画全景/上下文前必读 [references/system-landscape-recipes.md](references/system-landscape-recipes.md)（视图步骤与 DOT 模板）。
6. 对齐确定性：推断的参与者、租户边界、权限、集成，在正文和图里标 `assumed` / `inferred` / `unknown`。
7. 分离确认与推断：未知列成验证任务，不埋进已确认路径。
8. 路由下一步：更具体的问题交给 `architecture:flow-mapping` / `architecture:dependency-impact` / `architecture:deployment-topology` / `architecture:risk-review`。

## 业务应用建模

业务应用先讲产品领域，再讲实现栈，建模顺序、证据面与证据边界按 [../../references/business-application-fitness.md](../../references/business-application-fitness.md)：

- 用业务语言命名参与者、实体、能力、工作流。
- 展示有证据的权限、租户、组织、工作区、角色、成员边界。
- 识别数据存储、schema 所有权、生命周期状态、审计历史、软删除、导入导出、事务边界（有证据时）。
- 至少给一条端到端业务路径候选，需要图时交给 `architecture:flow-mapping`。

## 模型完整性规则（P0）

> 建模的内部准确性约束，不是要输出的章节，不要产出「质量门发现」段。

### 判定协议指针

- 现状证据门槛按 [architecture-contract.md](../../references/architecture-contract.md)「证据与置信度」节。
- `sourceRefs` 协议按 [evidence-model.md](../../references/evidence-model.md)「模型校验规则」节。
- 业务应用输出纪律按 [业务应用适配度](../../references/business-application-fitness.md)「输出纪律」节。
- 证据类型边界与图表确定性细则见共享门 architecture-contract.md「图表确定性」节。

### 建模纪律

- 不把目录结构当运行时架构，除非调用/配置确认。
- 外部系统、内部容器、模块、数据存储保持不同语义层级。
- 低置信度区域如实记录，不抹平成图。

## 产物

- `system-model.dsl|dot|mmd`：所选层级下的现状结构源。
- `system-context.dsl|dot|mmd`：边界视图（参与者、外部系统、主要关系）。
- `system-model.evidence.md`：节点/边/假设/置信度/未知项索引。
- `system-model.summary.md`：范围、重要关系、证据强度、验证缺口。
- 业务应用可加 `architecture-understanding.md` 或 `business-architecture.md`。
- 领域术语多义/易混时加 `domain-glossary.md`（术语、定义、同义词、代码与文档出处）。

所有图源落盘，不在聊天内联全文；引用项目内文件用相对项目根路径。

## 自查

交付前跑共享门 [../../references/architecture-contract.md](../../references/architecture-contract.md)「产物前自查」，另确认现状范围没有被目标态或建议段污染。
