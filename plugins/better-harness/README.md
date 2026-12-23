# Better Harness

用于设计、分析、审查和改进项目级、插件级及混合 Harness 的通用架构工具。核心职责是理解 Harness 中上下文、规则、专业能力、任务入口、执行角色、自动化和工具如何协作；不审查插件以外不存在的边界，也不取代各组件的专业 Owner。

适用于 Claude Code。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops-plugins
```

## Quick Start

- 完整审查：`/better-harness:harness-audit 当前项目`
- 单组件评审：直接说「评一下这个 SKILL.md 的质量」
- 按报告整改：`/better-harness:harness-optimize .claude/reports/<报告>.md`

## 核心任务入口

| Command | 用途 | 变更边界 |
| --- | --- | --- |
| `/better-harness:harness-audit` | 对项目级、插件级或混合 Harness 执行只读审查（默认完整覆盖，可指定范围） | 不修改被审查资产；仅在目标 `.claude/reports/` 新建 Markdown 报告与可选检查点 |
| `/better-harness:harness-optimize` | 基于审查结果设计并实施 Harness 优化 | 每批写入前确认目标分支、范围和授权 |

简单的单组件问题可直接提出，由模型按需加载对应专业 Skill，不需要进入完整编排流程。

## 评审层级

| 层级 | 关注点 | 方法 |
| --- | --- | --- |
| L1 单组件 | 单个组件是否必要、清晰、正确且可用 | [harness-validation.md](skills/better-harness/references/harness-validation.md) 的 L1 |
| L2 组件协作 | 多个组件的职责、依赖、加载、交接、门禁和恢复是否合理 | [orchestration-and-coordination.md](skills/better-harness/references/orchestration-and-coordination.md) |
| L3 整体 Harness | 完整系统是否围绕真实任务形成可验证的能力闭环 | [harness-validation.md](skills/better-harness/references/harness-validation.md) 的 L3 |

三层是分析视角，不要求每次任务都执行三套完整流程。静态、运行时和行为验证统一见 [harness-validation.md](skills/better-harness/references/harness-validation.md)。

## 专业能力范围

- 本插件负责 Harness 架构、组件协作、整体评审与验收。
- Claude Code 平台机制由官方 `plugin-dev` 提供，本插件声明依赖；平台基线（组件格式、字段、事件与协议）按 `plugin-dev:*` 与当前官方文档核验。
- 组件设计、优化、评审与验收质量标准由 `better-skill`、`better-agent`、`better-hook`、`better-writing` 维护，只保留官方基线未覆盖或经实测校正的平台增量。
- `better-writing` 的资产写法与案例参考 Anthropic 官方 plugin-dev 插件的 Skill、Command、Agent、Hook 组织实践。

### 外部实践来源

`better-writing` 资产级案例参考以下外部实践（只记录出处，不复制原文）：

- 来源仓库：`claude-plugins-official`，插件 `plugin-dev@0.1.2`，仓库提交 `c9308d8`。
- Command 正文写给 Claude、审查型 Command：`skills/command-development/SKILL.md`「Critical: Commands are Instructions FOR Claude」。
- 分析型 Agent 标准章节结构：`skills/agent-development/references/system-prompt-design.md`「Core Structure」与「Pattern 1: Analysis Agents」。
- Skill 结构与按需加载：`skills/skill-development/SKILL.md`「Skill Structure」「References」。

## Reference 体系

| Reference | 唯一知识域 | 加载时机 |
| --- | --- | --- |
| [harness-architecture.md](skills/better-harness/references/harness-architecture.md) | 任务能力建模、组件选型、Owner、加载域、人工/自动调用与 Reference 分层 | 架构设计与能力拆分 |
| [orchestration-and-coordination.md](skills/better-harness/references/orchestration-and-coordination.md) | 多 Skill 组合、执行顺序、并行、Agent 预载、交接、状态、门禁与 Command 入口 | 多组件协作与编排 |
| [harness-validation.md](skills/better-harness/references/harness-validation.md) | L1/L2/L3 评审、证据组织、行为/运行时验证与验收 | 单组件、协作或整体审查 |

Reference 不是组件清单，不要求全量加载。每份 Reference 只维护一个知识域；消费者引用权威 Owner，不复制完整方法。

## Agent

- `harness-architecture-reviewer`：项目级、插件级或混合 Harness 的独立只读架构复核者。
- `component-reviewer`：单组件质量评审员；只返回报告文本，由调用方落盘；需要跨组件结论时追加 L2 方法。
- `writing-reviewer`：大范围写作质量审查与优化收益复核的只读专家；日常审查与润色直接用 `better-writing`。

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
python3 -m unittest discover -s plugins/better-harness/scripts/tests -v
```

脚本输出只证明其覆盖的静态检查；不代表宿主已发现、加载或执行 Command / Agent。
