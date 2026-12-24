# Better Harness

设计、审查和改进 Claude Code 插件里的 skills、agents、commands 和 hooks：先判断该建什么、怎么拆分和协作，再按官方规范写出来并验证。只看一个组件或梳理整套插件都可以。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops-plugins
```

## 快速开始

- 创建一套 Harness：`/better-harness:create 设计并建设敏捷开发插件的 Harness` → 先得到设计方案，确认后按授权实施
- 审查插件内的 Harness 与组件：`/better-harness:audit 审查这个插件的 skills 与 agents` → 得到带证据、行号和整改顺序的审查报告
- 按报告整改：`/better-harness:optimize .claude/reports/<报告>.md`
- 单组件任务：`/better-harness:optimize 优化这个 Skill 的写作风格`；`/better-harness:audit 审查这个 Hook`

## 任务入口

| Command | 任务意图 | 目标范围 | 变更边界 |
| --- | --- | --- | --- |
| `/better-harness:create` | 创建 Harness 或其中组件与协作（先设计，按授权实施） | 单组件、组件集合或整套 Harness，由内容分析决定 | 默认只出方案；获得授权后实施 |
| `/better-harness:audit` | 只读审查现有 Harness 或组件 | 同上 | 不修改被审资产；仅在目标 `.claude/reports/` 新建 Markdown 报告 |
| `/better-harness:optimize` | 优化、重构或迁移现有 Harness 或组件 | 同上 | 每批写入前确认目标分支、范围和授权 |

三个命令共享 `workflow-protocol.md` 的任务识别、内容范围判定、复杂度分级、门禁与交付协议；用户不需要先区分「组件级还是系统级」。

## 架构层

- **主 Skill**：`better-architecture`，维护 Harness 架构方法、任务与范围路由、能力装配、共享工作流协议与分层验证。
- **专业 Skill**：`better-skill`、`better-agent`、`better-hook`、`better-writing` 分别持有组件设计与写作质量方法；它们是知识层，不作为独立任务入口。
- **官方规范层**：`plugin-dev:*` 维护 Claude Code 平台事实与实现规范；与设计层同时按组件类型装配。

## Reference 体系

| Skill | Reference | 唯一知识域 | 加载时机 |
| --- | --- | --- | --- |
| better-architecture | [architecture-method.md](skills/better-architecture/references/architecture-method.md) | 工作负载、能力分解、执行模型、组件综合、交互与状态、自动化与保障、权衡与验证、正反案例 | 架构设计与能力拆分 |
| better-architecture | [orchestration-and-coordination.md](skills/better-architecture/references/orchestration-and-coordination.md) | 能力装配（设计层 + 规范层）、多 Skill 组合、Agent 委派与加载、并行、交接、状态、门禁与失败恢复 | 多组件协作与编排 |
| better-architecture | [review-method.md](skills/better-architecture/references/review-method.md) | L1/L2/L3 评审、设计门禁、严重程度、置信度与评审验收 | 单组件、协作或整体评审 |
| better-architecture | [verification.md](skills/better-architecture/references/verification.md) | 运行时证据模型、触发测试、行为评测与验证安全边界 | 运行时验证与行为评测 |
| better-architecture | [workflow-protocol.md](skills/better-architecture/references/workflow-protocol.md) | 三个命令共用的任务识别、内容范围判定、复杂度分级、阶段流程、授权、交接与输出契约 | 所有命令与主会话编排 |
| better-skill | [design-criteria.md](skills/better-skill/references/design-criteria.md) | 职责拆分、Owner、触发、references/scripts 准入、自由度与工作流模式 | 判断职责、触发边界与结构选型 |
| better-skill | [authoring-workflow.md](skills/better-skill/references/authoring-workflow.md) | description 硬口径、正文骨架、reference 边界、scripts/assets、改写保护与验证 | 创建、改写、验收 |
| better-skill | [review-cases.md](skills/better-skill/references/review-cases.md) | Skill 设计典型错误判例 | 排错与判断校准 |
| better-agent | [agent-contract.md](skills/better-agent/references/agent-contract.md) | Agent 角色契约、输入输出、停止条件、机检与试派 | 编写或评审 Agent 契约 |
| better-agent | [review-cases.md](skills/better-agent/references/review-cases.md) | Agent 设计典型失败案例 | 排查 Agent 设计问题 |
| better-hook | [design.md](skills/better-hook/references/design.md) | Hook 机制选择、最小架构、事件与 matcher 设计 | 设计 Hook |
| better-hook | [events-and-matchers.md](skills/better-hook/references/events-and-matchers.md) | 事件、matcher 与 hooks.json 装配增量 | 选事件、写 matcher |
| better-hook | [protocol-and-fail-open.md](skills/better-hook/references/protocol-and-fail-open.md) | 失败静默、运行协议校正、解释器与调试 | 写 hook 脚本或排障 |
| better-hook | [review.md](skills/better-hook/references/review.md) | Hook 审查清单与常见反模式 | 审查 Hook |
| better-hook | [verification.md](skills/better-hook/references/verification.md) | Hook 四级测试与结论等级 | 验证 Hook |
| better-writing | [writing-quality.md](skills/better-writing/references/writing-quality.md) | 表达质量、组织质量、修改尺度与重组动作 | 写作判断与改写 |
| better-writing | [behavior-contract.md](skills/better-writing/references/behavior-contract.md) | 跨语言语义保真与行为契约保真 | 改写执行型规则时保护行为 |
| better-writing | [harness-asset-writing.md](skills/better-writing/references/harness-asset-writing.md) | Skill / Command / Agent / Hook / Reference / Template / README / 报告写作要点 | 识别资产类型与写作审查 |
| better-writing | [asset-writing-examples.md](skills/better-writing/references/asset-writing-examples.md) | 各类资产的完整改写示例 | 需要对照改前改后示例时 |

每份 Reference 只维护一个知识域；消费者引用权威 Owner，不复制完整方法。

## Agent

- `harness-analyst`：只读分析者；现状、工作流、组件关系与架构候选方案。
- `skill-implementer` / `agent-implementer` / `hook-implementer`：专业实施者，运行时加载对应设计层与官方规范层 Skill。
- `harness-architecture-reviewer`：实施前设计门禁与重大变更后的独立架构复核。
- `component-reviewer`：实施后单组件或同类组件集合质量评审。
- `writing-reviewer`：大范围写作质量与跨文件一致性审查。

主会话承担整体编排、Command/Manifest/接线与最终验收。Agent 按任务复杂度动态调用，不固定每次全开；Command 由主会话统一实现。

## 架构原则

- 先从用户任务和目标结果建模，再选择组件机制。
- 任务意图决定入口，内容分析决定范围与复杂度；组件类型不是入口维度。
- 每项专业事实和方法只有一个权威负责人。
- 组件组合由真实依赖、交接和独立验收需求驱动，不按文件数量扩张。
- 宿主支持、加载、调用和权限行为必须有证据；无法验证的行为写清未验证。
- 审查报告统一使用 Markdown，归档在目标项目 `.claude/reports/`；遵循目标项目既有约定，不创建无消费者的 JSON 报告或状态数据库。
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
