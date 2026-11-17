---
name: system-modeling
description: 现状架构建模。当用户要「理解这个系统/仓库/平台现在是什么结构、画系统上下文/容器/模块图、梳理模块边界和所有权、从代码反推架构、业务应用按能力/实体/租户建模」时使用。输出证据驱动的现状模型与视图，未知项显式列出。不要用于：架构评审与风险（查 architecture:risk-review）、部署/运行时拓扑（查 architecture:deployment-topology）、演进规划（查 architecture:evolution-planner）、代码级审查（查 code-review:code-review-method）。
user-invocable: false
---

# system-modeling —— 现状系统建模

回答：**这个系统/仓库/平台现在是什么？主要部分、边界、所有者、上下游关系是什么？**

这是场景 skill，不是图类型 skill。产物可以包含 C4、依赖、模块、上下文视图，但唯一真相源是**一份当前态证据模型**。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

场景 references 按工作流步骤条件触发加载，不必全读。

输出 C4 时用 `architecture:c4-modeling`；稠密模块/关系图用 `diagramming:graphviz-diagrams`。目标若是业务应用，读 [../../references/business-application-fitness.md](../../references/business-application-fitness.md)。

## 场景边界

用于：

- 理解仓库、系统、产品域、平台。
- 从代码、清单、配置、服务目录、文档反推架构。
- 产出系统全景、上下文、容器、组件、模块、所有权视图。
- 在选择流程/依赖/风险/部署/演进深挖前，先定抽象层级。

不用于：运行时部署（`deployment-topology`）、迁移规划（`evolution-planner`）、架构评审（`risk-review`）、数据/调用/业务流（`flow-mapping`）、产物过期检查（`architecture-health`）。

**本 skill 输出：现状架构模型（证据节点、边、视图）+ 摘要块。** 不是评审报告，不要附「质量门发现」「整改建议」「技术债清单」——那些路由到对应场景 skill。

## 工作流

1. **定范围**：产品/系统/仓库/平台；只做现状，除非用户明确要目标态。
2. **收集证据**：项目已建 CRG 图谱时先查图谱，探索协议按 `code-review-graph:code-review-graph` 执行，图谱不可用才回退 Grep/Read，并在产物注明原因；再读 README、包/构建文件、服务边界、路由、API、数据库、IaC、ADR、代码入口。从代码反推的入口清单、反推顺序与置信度判定必读 [references/code-to-architecture-recipes.md](references/code-to-architecture-recipes.md)。
3. **业务应用加深**：若目标是业务应用，按 `business-application-fitness.md` 检查领域实体、schema/迁移、路由/controller、权限、租户/组织边界、生命周期状态、测试/fixture/seed、指令文件。
4. **建证据模型**：稳定节点/边 ID、`state`、`confidence`、`owner`、`sourceRefs`。
5. **选最小视图**：通常业务能力/系统上下文先出；容器/组件只在证据支持时下钻；画全景/上下文前必读 [references/system-landscape-recipes.md](references/system-landscape-recipes.md)（视图步骤与 DOT 模板）。
6. **对齐确定性**：推断的参与者、租户边界、权限、集成，在正文和图里标 `assumed` / `inferred` / `unknown`。
7. **分离确认与推断**：未知列成验证任务，不埋进已确认路径。
8. **路由下一步**：更具体的问题交给 `flow-mapping` / `dependency-impact` / `deployment-topology` / `risk-review`。

## 业务应用建模

业务应用先讲产品领域，再讲实现栈：

- 用业务语言命名参与者、实体、能力、工作流。
- 展示有证据的权限、租户、组织、工作区、角色、成员边界。
- **不**仅凭目录名或指令文件路径把租户/权限边界画成确认架构；用低置信度 + 验证动作。
- 识别数据存储、schema 所有权、生命周期状态、审计历史、软删除、导入导出、事务边界（有证据时）。
- 至少给一条端到端业务路径候选，需要图时交给 `flow-mapping`。
- 检查指令文件中的业务上下文与回归约束；缺失是 finding，不是省略。

## 模型完整性规则（P0）

> 这些是建模时的**内部准确性约束**，不是要输出的章节，也不是评审清单。不要产出「质量门发现」段。证据类型边界（结构 ≠ 行为、UI ≠ 后端、fixture ≠ 生产）与图表确定性细则全文见共享门 architecture-contract.md「图表确定性」节，已随加载门装载，此处不重抄。

- 现状节点/边必须引用代码、配置、文档或运行时来源；结构化模型用 `sourceRefs`，叙述型报告在正文引文件名并标假设/未知。
- 不把目录结构当运行时架构，除非调用/配置确认。
- 外部系统、内部容器、模块、数据存储保持不同语义层级。
- 低置信度区域如实记录，不抹平成图。
- 业务应用输出不能只有框架/包/构建命令摘要。
- 业务实体、工作流、权限、生命周期断言必须有证据引用或显式低置信度验证任务。

## 产物

- `system-model.dsl|dot|mmd`：所选层级下的现状结构源。
- `system-context.dsl|dot|mmd`：边界视图（参与者、外部系统、主要关系）。
- `system-model.evidence.md`：节点/边/假设/置信度/未知项索引。
- `system-model.summary.md`：范围、重要关系、证据强度、验证缺口。
- 业务应用可加 `architecture-understanding.md` 或 `business-architecture.md`；领域术语多义/易混时加 `domain-glossary.md`（术语 / 定义 / 同义词 / 代码与文档出处）。

所有图源落盘，不在聊天内联全文；引用项目内文件用相对项目根路径。

## 自查

- [ ] 范围与现状/目标态已明确。
- [ ] 关键节点/边有证据或显式假设。
- [ ] 结构/UI/fixture 证据没有被当作行为证据。
- [ ] 未知项已列出并给验证动作。
- [ ] 领域术语多义/易混时已产术语表（术语 / 定义 / 同义词 / 出处）。
- [ ] 图与正文确定性一致。
- [ ] 没有混入评审/整改/技术债内容（那些归 `risk-review` / `evolution-planner`）。
