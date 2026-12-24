---
name: better-plugin
description: 当用户要创建、设计、审查、拆分或发布 Claude Code 插件，处理插件边界、Manifest、组件目录、依赖、Bundle、Marketplace 与版本，或说「这个功能该做成插件吗」「plugin.json 怎么配」「拆两个插件还是一个」「发版前查什么」时使用。
user-invocable: true
---

# Better Plugin（插件端到端工程）

Better Plugin 是 Claude Code 插件产品架构、端到端开发工作流和生命周期治理的统一入口。它将 Anthropic 官方 plugin-dev 的平台专业能力、NexusOps 设计与质量标准与 Better Harness 编排能力组织为一个可执行流程。

## 职责与 Owner

- **Better Plugin**：插件产品定位、边界、组件归属、Manifest、插件间关系、工作流调度、生命周期与最终交付。
- **Anthropic 官方 plugin-dev**：Claude Code 插件平台知识、组件实现规范、官方创建辅助 Agent 与 Validator。平台事实以上游官方能力为准。
- **Better Harness**：Harness 任务建模、组件选型、Skill 组合、加载、协作、交接和整体验收。
- **Better Harness 内的专业 Skills**：`better-skill`、`better-agent`、`better-hook` 和 `better-writing` 分别维护组件设计与质量标准、表达质量。
- **项目 Owner / Better Project**：项目级 AI 工程体系（项目 Harness 与成熟度评估），不归 Better Plugin 接管。

Better Plugin 对 Better Harness 和官方 plugin-dev 声明必需安装依赖；Better Harness 同样直接依赖 plugin-dev，平台机制由官方 plugin-dev 提供，设计与质量标准由 Better Harness 内的专业 Skills 提供。专业 Better Skills 是 Better Harness 插件内的 Skill，不是独立插件依赖。

## 五种工作模式

| 模式 | 目标 | 默认行为 |
| --- | --- | --- |
| Design | 建立插件产品边界、组件模型、依赖和验证方案 | 只读设计 |
| Implement | 按批准方案创建或修改插件 | 有明确目标和授权后写入 |
| Audit | 独立审查产品架构、平台规范、依赖和行为证据 | 只读 |
| Refactor | 拆分、合并、迁移或调整插件关系 | 按授权修改 |
| Release | 版本、依赖、安装、加载、兼容和发布准备 | 默认不执行发布 |

新插件创建的固定用户入口是 `/better-plugin:create-plugin`。不要为了同一创建任务同时启动官方 `/plugin-dev:create-plugin`；Better Command 已吸收并扩展其创建阶段，避免双重编排。

## 任务路由

按任务读取 Reference，不默认全量加载：

| 任务 | 必读 Reference | 条件追加 |
| --- | --- | --- |
| Design / 插件定位、拆分合并、组件归属、Manifest | `references/plugin-ecosystem-architecture.md`、`references/plugin-development-workflow.md` | 涉及跨插件关系时追加依赖 Reference |
| Implement / 创建或修改组件 | `references/plugin-development-workflow.md` | 按产品边界和依赖变更追加对应 Reference |
| Audit / 架构与实现审查 | `references/plugin-development-workflow.md` | 按审查对象追加架构或依赖 Reference |
| Refactor / 迁移与重构 | 三份 Reference 按实际范围读取，通常全部需要 |
| Release / 安装、版本、升级和发布 | `references/plugin-dependency-and-lifecycle.md`、`references/plugin-development-workflow.md` | 组件或平台结构变化时追加架构 Reference |

## 官方能力调用规则

官方 plugin-dev 是必需的上游平台能力，不是可选参考。凡涉及 Claude Code 插件结构、组件设计/实现、配置、验证或发布行为，必须显式调用对应官方 Skill；只提及名称或引用 URL 不算调用。

| 任务对象 | 必须加载的官方 Skill |
| --- | --- |
| 插件结构、Manifest、组件发现和目录 | `plugin-dev:plugin-structure` |
| Skill 创建或修改 | `plugin-dev:skill-development` |
| Agent 创建或修改 | `plugin-dev:agent-development` |
| Hook 创建或修改 | `plugin-dev:hook-development` |
| 传统 Slash Command 创建或修改 | `plugin-dev:command-development` |
| MCP Server 集成 | `plugin-dev:mcp-integration` |
| 插件配置与设置 | `plugin-dev:plugin-settings` |

插件创建和组件实现任务始终加载 `plugin-dev:plugin-structure`。其他官方 Skill 按实际涉及的组件加载。平台事实有冲突时，以目标 Claude Code 版本官方文档和官方 Skill 为准；Better 标准只能增加团队要求，不能覆盖平台约束。

官方 Agent 按需使用：

- `plugin-dev:agent-creator`：新建或实质性修改 Agent。
- `plugin-dev:skill-reviewer`：新建或实质性修改 Skill。
- `plugin-dev:plugin-validator`：实现完成、审查或发布前执行插件验证。

官方 `plugin-dev:create-plugin` 是上游通用创建工作流。Better Plugin 的 `create-plugin` Command 是本体系唯一创建流程 Owner；不要嵌套启动官方 Command。官方 Agent、Skills 和脚本仍可在 Better Command 的相应阶段调用。

## Better 能力装配

- 插件由单一或少量组件组成，且无复杂协作时，不强制调用 Better Harness 的完整编排流程。
- 涉及多个 Skill / Agent / Hook、复杂加载、并行、交接、状态或整体验收时，显式调用 `better-harness:better-harness`。
- 新建或修改 Skill 时调用 `better-harness:better-skill`。
- 新建或修改 Agent 时调用 `better-harness:better-agent`。
- 新建或修改 Hook 时调用 `better-harness:better-hook`。
- 需要审查 Harness 资产表达质量时调用 `better-harness:better-writing`。

Better 专业能力与官方平台能力必须分别参与对应任务：前者负责团队质量标准，后者负责平台实现事实。

## 工作规则

1. 先识别目标仓库、分支、提交、现有资产和用户授权；不根据 README 推断文件已存在或行为已运行。
2. Design 先判断是否真的需要独立 Plugin，再确定产品边界、非目标、Owner、组件、依赖和验收标准。
3. Implement 先读取现状和设计方案，按组件逐个装配官方与 Better 专业能力；不得把未批准的方案直接变成大范围写入。
4. Audit 默认只读，区分已观察事实、静态推断、运行时证据和 UNKNOWN。
5. Refactor 先建立迁移映射、消费者影响、兼容和回滚方案，再按授权分批修改。
6. Release 分别验证 Manifest、依赖解析、安装、发现/加载、行为、升级和发布可发现性；静态校验不等于运行时通过。
7. 主会话是最终集成 Owner；Agent 只交付其委派范围的报告或产物，主会话复核证据并验收。
8. 必需依赖或官方 Skill 不可用时，相关开发任务标记 BLOCKED；不得悄悄改用记忆或未经核验的旧知识。
9. 不因官方资产数量而机械创建本地副本；不复制官方 Skill、Agent、脚本或长篇规范。
10. 不自动发布、安装到用户环境、推送或执行不可逆动作，除非用户明确授权。

## 完成标准

目标、边界和 Owner 明确；相关官方 Skill 已实际加载；组件设计与质量标准已按组件装配；Manifest 和依赖方向正确；实现、验证与交付证据可追溯；所有未验证行为明确标记 UNKNOWN；无必需能力缺失却继续执行的静默降级。
