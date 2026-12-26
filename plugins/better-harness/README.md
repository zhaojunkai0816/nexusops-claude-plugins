# Better Harness

设计、审查和优化 Claude Code Harness 资产：插件里的 skills、agents、commands、hooks，以及项目常驻的 AGENTS.md 和规则文件。先判断该建什么、怎么拆分和协作，再按官方规范写出来并验证。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-plugins
/plugin install better-harness@nexusops-plugins
```

## 快速开始

- 单个资产：`/better-harness:better-skill 改写 skills/foo`、`/better-harness:better-agent 优化 agents/foo.md`、`/better-harness:better-hook 排查 hook 没生效`、`/better-harness:better-command 整理 commands/foo.md`、`/better-harness:better-agent-md 优化 AGENTS.md`、`/better-harness:better-rule 整理 .claude/rules`、`/better-harness:better-writing 压缩这段表述`
- 组件关系或整套 Harness：`/better-harness:better-architecture 设计并建设敏捷开发插件的 Harness`
- 整套插件只读审查：`/better-harness:audit plugins/foo`

## 任务入口

| 入口 | 形态 | 负责范围 | 变更边界 |
| --- | --- | --- | --- |
| `/better-harness:better-skill` | Skill | 单个 Skill 的设计、创建、审查、改写 | 确认授权后实施，改完跑机检 |
| `/better-harness:better-agent` | Skill | 单个 Agent 的设计、创建、审查、改进 | 同上 |
| `/better-harness:better-hook` | Skill | 单个 Hook 的设计、创建、审查、排查 | 同上 |
| `/better-harness:better-command` | Skill | 单个 Command 的设计、创建、审查、优化 | 同上 |
| `/better-harness:better-writing` | Skill | 通用表达、组织与改写保真 | 同上 |
| `/better-harness:better-agent-md` | Skill | AGENTS.md 的内容、结构、加载与审查 | 同上 |
| `/better-harness:better-rule` | Skill | `.claude/rules` 等规则的准入、写法、加载与治理 | 同上 |
| `/better-harness:better-architecture` | Skill | 整套 Harness 或跨组件架构的设计、创建、审查、优化 | 先设计，获得写入授权后分批实施 |
| `/better-harness:audit` | Command | 整套插件 Harness 的整体只读审查 | 不修改被审资产；仅在目标 `.claude/reports/` 新建 Markdown 报告 |

领域能力由 Skill 直接承担，用户 `/` 调用和模型自动加载都可用；单个组件走组件 Skill，组件集合或跨组件关系走 `better-architecture`。每个组件 Skill 自包含设计、写作与审查判据。`audit` Command 只负责整套插件 Harness 的整体只读审查。

## 架构层

- **组件 Skill**：`better-skill`、`better-agent`、`better-hook`、`better-command`、`better-agent-md`、`better-rule` 分别持有对应资产的设计、写作与审查方法，可直接调用。
- **架构方法 Skill**：`better-architecture` 持有能力分解、组件选型、协作编排与评审方法，负责 L2/L3 与整体 Harness。
- **通用写作 Skill**：`better-writing` 持有跨资产的表达质量、组织质量与行为契约保真方法；资产专属写法在各组件 Skill 内。
- **Command**：`audit`，整套插件 Harness 的只读审查入口，加载 `better-architecture` 的评审方法。
- **官方规范层**：`plugin-dev:*` 维护 Claude Code 平台事实与实现规范；AGENTS.md 与 Rules 没有对应官方 Skill，按目标宿主文档、源码或实测取证。

本插件不内置 Agent；分析、设计、实施和评审由主会话按 Skill 执行，需要隔离或并行只读分析时使用宿主通用能力。

## Reference 体系

| Skill | Reference | 唯一知识域 | 加载时机 |
| --- | --- | --- | --- |
| better-architecture | [architecture-method.md](skills/better-architecture/references/architecture-method.md) | 工作负载、能力分解、执行模型、组件综合、交互与状态、自动化与保障、权衡与验证、正反案例 | 架构设计与能力拆分 |
| better-architecture | [orchestration-and-coordination.md](skills/better-architecture/references/orchestration-and-coordination.md) | 能力装配、多 Skill 组合、执行顺序、交接、状态、门禁与失败恢复 | 多组件协作与编排 |
| better-architecture | [review-method.md](skills/better-architecture/references/review-method.md) | L1/L2/L3 评审、设计门禁、严重程度、置信度与评审验收 | 单组件、协作或整体评审 |
| better-architecture | [verification.md](skills/better-architecture/references/verification.md) | 运行时证据模型、触发测试、行为评测与验证安全边界 | 运行时验证与行为评测 |
| better-architecture | [harness-workflow.md](skills/better-architecture/references/harness-workflow.md) | 整体 Harness 的创建/优化流程、范围判定、授权门禁与输出契约 | 整套 Harness 或跨组件创建、优化 |
| better-skill | [design-criteria.md](skills/better-skill/references/design-criteria.md) | 职责拆分、Owner、触发、references/scripts 准入、自由度与工作流模式 | 判断职责、触发边界与结构选型 |
| better-skill | [authoring-workflow.md](skills/better-skill/references/authoring-workflow.md) | description 硬口径、正文骨架、reference 边界、scripts/assets、改写保护与验证 | 创建、改写、验收 |
| better-skill | [review-cases.md](skills/better-skill/references/review-cases.md) | Skill 设计典型错误判例 | 排错与判断校准 |
| better-agent | [agent-contract.md](skills/better-agent/references/agent-contract.md) | Agent 角色契约、输入输出、停止条件、写作要点与试派 | 编写或评审 Agent 契约 |
| better-agent | [review-cases.md](skills/better-agent/references/review-cases.md) | Agent 设计典型失败案例 | 排查 Agent 设计问题 |
| better-hook | [design.md](skills/better-hook/references/design.md) | Hook 机制选择、最小架构、事件与 matcher 设计、写作要点 | 设计 Hook |
| better-hook | [events-and-matchers.md](skills/better-hook/references/events-and-matchers.md) | 事件、matcher 与 hooks.json 装配增量 | 选事件、写 matcher |
| better-hook | [protocol-and-fail-open.md](skills/better-hook/references/protocol-and-fail-open.md) | 失败静默、运行协议校正、解释器与调试 | 写 hook 脚本或排障 |
| better-hook | [review.md](skills/better-hook/references/review.md) | Hook 审查清单与常见反模式 | 审查 Hook |
| better-hook | [verification.md](skills/better-hook/references/verification.md) | Hook 四级测试与结论等级 | 验证 Hook |
| better-writing | [writing-quality.md](skills/better-writing/references/writing-quality.md) | 表达质量、组织质量、修改尺度与重组动作 | 写作判断与改写 |
| better-writing | [behavior-contract.md](skills/better-writing/references/behavior-contract.md) | 跨语言语义保真与行为契约保真 | 改写执行型规则 |
| better-writing | [harness-asset-writing.md](skills/better-writing/references/harness-asset-writing.md) | Template、脚本说明、README、审查报告、迁移说明的写作要点 | 文档类资产写作 |
| better-writing | [asset-writing-examples.md](skills/better-writing/references/asset-writing-examples.md) | 跨资产重复、职责错位与结构重组示例 | 对照改前改后 |
| better-agent-md | [content-and-structure.md](skills/better-agent-md/references/content-and-structure.md) | AGENTS.md 的内容价值、归属、结构与维护方法 | 判断内容去留与结构 |
| better-agent-md | [host-loading-and-cross-tool.md](skills/better-agent-md/references/host-loading-and-cross-tool.md) | AGENTS.md 的宿主加载建模、跨工具决策与验证 | 核对加载与跨工具 |
| better-agent-md | [review-cases.md](skills/better-agent-md/references/review-cases.md) | AGENTS.md 审查框架、失败模式与判断示例 | 审查与判例 |
| better-rule | [design-and-writing.md](skills/better-rule/references/design-and-writing.md) | 规则准入、作用域、写法、协作契约与治理方法 | 判断规则该不该存在与怎么写 |
| better-rule | [loading-and-frontmatter.md](skills/better-rule/references/loading-and-frontmatter.md) | 规则加载建模、frontmatter 决策与跨工具映射 | 核对加载与可见性 |
| better-rule | [review-cases.md](skills/better-rule/references/review-cases.md) | 规则审查框架、常见失败模式与判断示例 | 审查与判例 |

每份 Reference 只维护一个知识域；消费者引用权威 Owner，不复制完整方法。

## 架构原则

- 先从用户任务和目标结果建模，再选择组件机制。
- 领域能力由 Skill 直接承担，用户与模型都可调用；Command 只做跨组件/整体的分析与编排，不按组件类型拆命令。
- 每项专业事实和方法只有一个权威负责人。
- 每个组件 Skill 自包含设计、写作与审查判据，单独调用即可完成工作。
- 组件组合由真实依赖、交接和独立验收需求驱动，不按文件数量扩张。
- 宿主支持、加载、调用和权限行为必须有证据；无法验证的行为写清未验证。
- 审查报告统一使用 Markdown，归档在目标项目 `.claude/reports/`；遵循目标项目既有约定。
- 依赖 `plugin-dev` 提供平台事实与实现规范；缺失必需官方能力时停止并说明。

## 确定性检查

从仓库根目录执行：

```bash
python3 plugins/better-harness/scripts/inspect_harness.py plugins/better-harness
python3 plugins/better-harness/scripts/component-check/check.py plugins/better-harness
python3 plugins/better-harness/scripts/validate.py
python3 -m unittest discover -s plugins/better-harness/scripts/component-check/tests -v
python3 -m unittest discover -s plugins/better-harness/scripts/tests -v
claude plugin validate plugins/better-harness --strict --json
```

存在 Hook 配置时额外运行：

```bash
python3 plugins/better-harness/scripts/validate_hooks_config.py <hooks.json>
```

脚本输出只证明其覆盖的静态检查；不代表宿主已发现、加载或执行 Command / Agent。
