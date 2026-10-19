---
name: ainmm-knowledge
description: 项目知识库建设方法论（原 ainmm-docs 并入扩展）——两层内容。结构层：知识目录按需装配（不选结构套餐——目录总览四组：业务知识组 domain/flows/services/decisions/infrastructure/references · 需求流组 requirements/spec/backlog · 应用设计组 architecture/design/data-model/ops · 库/工具文档组 guide/api/examples/changelog/troubleshooting/topics，扫信号给组推荐、AskUserQuestion multiSelect 用户勾选后按组建，全不选仅 README 兜底）+ 单仓/多模块工作区两种落位（工作区知识库集中 workspace 根，模块仓按需薄建不全家桶）+ README 知识地图段；内容层：知识分流矩阵（AGENTS/工作区 docs/模块 docs/MEMORY/pitfalls 载体分界）、沉淀判断三问、知识文档写法（元语消歧/场景链路/ADR/文头元数据）、反向填实（AI 初稿待人工确认）、回源原则、保鲜废弃（deprecated 不删）。当用户要「建 docs 结构/项目文档怎么组织/docs 目录怎么设计/建知识库/业务知识怎么沉淀/知识库放哪/跨模块知识/多模块工作区知识库/知识地图/设计决策记下来/为什么这样设计要记录/反向填实知识/知识库怎么保鲜」时使用。不要用于：memory 记忆与学习事件沉淀（用 ainmm:ainmm-self-improving）、陷阱清单（用 ainmm:ainmm-norms 的 pitfalls 体系）、成熟度评估（用 ainmm:ainmm-guide）、版本管理（用 ainmm:ainmm-versioning）、非知识类文档正文撰写。
disable-model-invocation: true
---

# ainmm-knowledge —— 项目知识库建设方法论

跨项目通用，正交能力（**非全员模块，禁自动加载**——不占项目上下文/不因提到 docs、知识相关词被 Claude 自动加载；不设 `user-invocable: false`，用户可 `/ainmm:ainmm-knowledge` 显式调）。由 `/ainmm:init` 2.6 / `/ainmm:reorg` 在**用户确认需要知识库结构**后读本 skill 的 references 落地；`/ainmm:update` 对账漂移时读；独立场景——用户直接问「知识库该怎么建/业务知识怎么沉淀」或 `/ainmm:ainmm-knowledge` 显式调——按本 skill 出方案。

**docs/ 就是项目知识库的容器**——需求文档、设计文档、业务知识都是知识库的一部分，方法论统一在一个 skill。

## 两层内容

| 层 | 载体 | 管什么 |
| --- | --- | --- |
| **结构层**（知识库骨架） | [references/general-docs-layout.md](references/general-docs-layout.md) | 目录总览（业务知识/需求流/应用设计/库工具四组）、按需装配流程、单仓/工作区落位、创建动作 |
| **内容层**（知识方法论） | [references/knowledge-methodology.md](references/knowledge-methodology.md) | 什么知识值得沉淀、往哪个载体分流、知识文档怎么写、知识地图怎么维护、反向填实、回源与保鲜 |

**需求流组**（跑 `/agile-dev` 的落点约定 + docs-convention.md）细节在 [references/agile-docs-layout.md](references/agile-docs-layout.md)。

## 核心原则

- **不自动判定，按需装配**：**不选结构套餐**——从目录总览推导本项目需要的目录组，AskUserQuestion multiSelect 用户勾选后才落地；需求流目录只在用户勾选时建，不因扫到 DDD/需求信号自动建。
- **知识库落位跟工作区形态走**：单仓 → docs/ 在仓根；多模块工作区（根 git + sibling 独立 git 子仓）→ **知识库集中 workspace 根 docs/**，模块仓默认不建、按需薄建（跨模块知识留工作区、模块知识留模块、接口处互链不复制）。
- **按组建不按目录挑**：勾一个组建全组——组内目录互为覆盖约束（空目录即知识缺口清单），README 知识地图给 AI 确定性阅读路径，不让它自己搜。
- **AI 产出不当事实**：反向填实的初稿一律标「AI 初稿待人工确认」；业务规则不凭代码臆断，回源查已确认知识。

## 装配：扫描证据 → 组推荐 → 用户勾选

1. **扫信号**：产物形态（`package.json` exports / pom 应用 vs 库 / `bin/` / `deploy/` / 纯 md）；**工作区布局**（根 git + sibling 独立 git 子仓）；业务域信号（DDD 分层包、业务名词密集）；需求流信号（已有 `docs/requirements/` 等 / 用户明说要跑 `/agile-dev`）；已有 `docs/` 现状。
2. **AskUserQuestion（一题 multiSelect，四组选项）**：每选项给组名 + 一句定位 + 目录清单 preview，按信号在描述标推荐依据。**全不选 = 仅 README 兜底**。规则详见 general-docs-layout.md「组装」节。
3. **工作区形态加一问**：「模块仓是否按需薄建 docs」（默认不建）。

## 落地动作（用户确认后）

- **按勾选组建全组目录**，每空目录 `.gitkeep`——已有目录**跳过不覆盖**；工作区形态建在 workspace 根 `docs/`。
- `docs/README.md` 索引按实际建的目录列；**勾业务知识组 → 增设「知识地图（按需查阅路径）」段**（写法见 knowledge-methodology.md）。
- AGENTS.md「目录结构」段按勾选组拼片段；工作区形态增补「仓库布局」模块清单表。
- **勾需求流组**产 `.claude/rules/docs-convention.md` 落点薄索引；其余组不产。
- **勾业务知识组 + 存量系统** → 可选**反向填实**（经用户确认，方法见 knowledge-methodology.md「反向填实」节）。
- 全不选 → 不建任何子目录，AGENTS.md 目录段写"子目录按主题出现时再建"。

> 命令执行编排（扫描/询问交互/落盘时机）由 `/ainmm:init`、`/ainmm:reorg` 命令正文负责，本 skill 只给知识目录总览与方法论全集，不依赖命令侧文件。
