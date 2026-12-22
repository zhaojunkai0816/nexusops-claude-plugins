# Better Harness

用于设计、分析、审查和改进项目级、插件级及混合 Harness 的通用架构工具。核心职责是理解 Harness 中上下文、规则、专业能力、任务入口、执行角色、自动化和工具如何协作；不审查插件以外不存在的边界，也不取代各组件的专业 Owner。

适用于 Claude Code。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops-plugins
```

## 核心任务入口

| Command | 用途 | 变更边界 |
| --- | --- | --- |
| `/better-harness:harness-audit` | 对项目级、插件级或混合 Harness 执行完整只读审查 | 不修改被审查资产；仅在目标 `.claude/reports/` 新建 Markdown 报告与可选检查点 |
| `/better-harness:harness-optimize` | 基于审查结果设计并实施 Harness 优化 | 每批写入前确认目标分支、范围和授权 |

简单的单组件问题可直接提出，由模型按需加载对应专业 Skill，不需要进入完整编排流程。

## 评审层级

| 层级 | 关注点 | 方法 |
| --- | --- | --- |
| L1 单组件 | 单个组件是否必要、清晰、正确且可用 | [component-review-method.md](skills/better-harness/references/component-review-method.md) |
| L2 组件协作 | 多个组件的职责、依赖、加载、交接、门禁和恢复是否合理 | [component-review-sweep.md](skills/better-harness/references/component-review-sweep.md) 与 [orchestration-architecture.md](skills/better-harness/references/orchestration-architecture.md) |
| L3 整体 Harness | 完整系统是否围绕真实任务形成可验证的能力闭环 | [harness-review-method.md](skills/better-harness/references/harness-review-method.md) |

三层是分析视角，不要求每次任务都执行三套完整流程。完整 Harness 审查默认读取 [behavior-and-runtime-validation.md](skills/better-harness/references/behavior-and-runtime-validation.md)。

## 能力体系与 Owner

| 能力 / Owner | 主要职责 |
| --- | --- |
| better-harness | 跨组件架构、组合编排、L1/L2/L3 评审路由与整体验收 |
| better-skill | Skill 的必要性、触发、方法、Reference 与平台兼容性 |
| better-agent | Agent 角色契约、工具权限、上下文、Skill 装配与委派 |
| better-hook | Hook 生命周期、处理器契约、实现、优化与验证 |
| better-writing | 跨组件写作表达质量；不裁定专业内容正确性 |

Better Harness 分析项目上下文与 Rules 在整体 Harness 中的作用域、冲突、覆盖和协作关系；其专业写作标准由目标项目或环境提供的 Owner 维护。Manifest、Marketplace、安装、版本和分发只在插件形态下作为条件适配内容，不构成通用 Harness 理论。本插件不声明对其他插件的依赖。

## Reference 体系

| Reference | 唯一知识域 | 加载时机 |
| --- | --- | --- |
| [harness-review-method.md](skills/better-harness/references/harness-review-method.md) | L3 整体审查、证据组织、严重程度与报告规范 | 完整 Harness 审查 |
| [component-review-method.md](skills/better-harness/references/component-review-method.md) | L1 单组件结构与质量评审 | 单组件评审 |
| [component-review-sweep.md](skills/better-harness/references/component-review-sweep.md) | L2 跨组件协作审查 | 多组件关系审查 |
| [orchestration-architecture.md](skills/better-harness/references/orchestration-architecture.md) | 组件职责、依赖、组合、交接、状态与恢复 | 设计或分析协作架构 |
| [command-design.md](skills/better-harness/references/command-design.md) | Claude Code Slash Command 的平台适配设计 | 设计或评审该宿主的 Command |
| [loading-model.md](skills/better-harness/references/loading-model.md) | Claude Code 加载模型与载体卫生 | 需要验证该宿主加载行为时 |
| [behavior-and-runtime-validation.md](skills/better-harness/references/behavior-and-runtime-validation.md) | 行为、运行时和证据验证 | 完整审查默认读取；其他任务按需 |

Reference 不是组件清单，不要求全量加载。每份 Reference 只维护一个知识域；消费者引用权威 Owner，不复制完整方法。

## Agent

- `harness-architecture-reviewer`：项目级、插件级或混合 Harness 的独立只读架构复核者。
- `component-reviewer`：单组件质量评审员；只返回报告文本，由调用方落盘；需要跨组件结论时追加 L2 方法。
- `writing-reviewer`：大范围表达质量审查的只读专家。

主会话承担整体编排和最终验收。不为每个 Skill 配置 Agent，不为每个阶段创建 Agent。

## 架构原则

- 先从用户任务和预期结果建模，再选择组件机制。
- 上下文、规则、专业方法、任务入口、执行角色、自动化和工具各有职责。
- 每项专业事实和方法只有一个权威 Owner。
- 组件组合由真实依赖、交接和独立验收需求驱动，不按文件数量扩张。
- 宿主支持、加载、调用和权限行为必须有证据；未知明确标记 UNKNOWN。
- 审查报告统一使用 Markdown，归档在目标项目 `.claude/reports/`；遵循目标项目既有约定，不创建无消费者的 JSON 报告或状态数据库。

## 确定性检查

从仓库根目录执行：

```bash
python3 plugins/better-harness/scripts/component-check/check.py plugins/better-harness
python3 plugins/better-harness/scripts/validate.py
python3 -m unittest discover -s plugins/better-harness/scripts/component-check/tests -v
```

脚本输出只证明其覆盖的静态检查；不代表宿主已发现、加载或执行 Command / Agent。
