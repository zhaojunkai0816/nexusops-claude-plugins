# Better Harness

用于设计、审查和改进 Claude Code 插件级 Harness 的专业工具集，负责插件级架构与 Harness 组件规范。项目级 Harness 由 `better-project` 负责。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops-plugins
```

## 核心任务入口

| Command | 用途 | 变更边界 |
| --- | --- | --- |
| `/better-harness:harness-audit` | 用户主动启动，对插件或项目 Harness 执行完整只读审计 | 不修改被审计资产；仅新建 Markdown 报告 |
| `/better-harness:harness-optimize` | 用户主动启动，基于审计设计并实施分批优化 | 每批写入前确认目标分支、范围和授权 |

简单的组件设计、写作、Skill、Agent 或 Hook 问题可直接提出，由模型按需加载对应专业 Skill，不需要进入完整编排流程。

## 能力体系

Better Harness 采用编排式架构：Command 面向用户提供显式启动的复杂任务入口并组织执行流程；Skill 维护专业知识和方法；Agent 只承担确有隔离、权限或并行价值的专业执行；Script 负责确定性检查；Hook 处理必须绑定生命周期的自动行为。

| 组件 / Skill | 主要职责 |
| --- | --- |
| Command | 用户主动发起复杂任务的入口，组织阶段、专业能力装配、必要委派和结果验收 |
| better-harness | 插件产品边界、组件架构、Command 编排、组合关系、审计、打包与运行时效果 |
| better-writing | 跨组件写作风格审查；不判断专业内容正确性 |
| better-skill | Skill 的必要性、触发、方法、参考资料、加载与平台兼容性 |
| better-agent | Agent 的必要性、角色契约、工具权限、上下文、Skill 装配与委派 |
| better-hook | Hook 的必要性、生命周期设计、处理器契约、实现、优化与验证 |

项目上下文与项目级 Harness 治理由 `better-project:project-context` 统一负责；本插件只提供插件级架构与组件专业规范。本插件的审计与优化入口可按目标类型装配该 Skill；它不是 `better-harness` 的内置资产，也不构成反向插件依赖。

## Agent

- `plugin-architecture-reviewer`：大范围插件审计或高风险跨组件重构的独立只读复核者。
- `writing-reviewer`：大范围风格审查的只读专家，预加载 better-writing。
- `component-reviewer`：组件质量评审员，按统一评审方法出 scorecard 与返工清单；支持单组件、类型面与项目面。

主会话承担整体编排和最终验收。不为每个 Skill 配置 Agent；不为每个阶段创建 Agent。

## 架构原则

- Command 负责工作流编排，Skill 负责专业知识；二者不是互相替代关系。
- Agent 只有在独立上下文、权限差异、真实并行或独立交付带来收益时才创建。
- Script 负责可重复、可确定的操作；语义判断由专业 Skill 负责。
- Hook 只用于必须绑定宿主生命周期的自动行为；没有真实需求就不创建。
- 专业知识只有一个权威 Owner；使用者引用 Owner，不复制整套方法。
- 审查报告统一使用 Markdown，归档在目标项目 `.claude/reports/`；不创建 JSON 报告或状态数据库。
- 静态定义、宿主发现、加载、调用和结果有效性分别验证，未知行为明确标记 UNKNOWN。

Command / Agent 的职责、门禁与官方样本对照见 [Command 与 Agent 编排设计](docs/command-agent-architecture.md)。完整架构基线见 [编排式 Harness 架构设计方案](docs/orchestration-architecture.md)。

## 审计与架构记录

- [初始现状审计](../../.claude/reports/2026-12-21-better-harness-current-state-audit.md)
- [内容级审计](../../.claude/reports/2026-12-21-better-harness-content-audit.md)
- [架构就绪度审查](../../.claude/reports/2026-12-21-better-harness-architecture-readiness.md)
- [编排入口与 Agent 实施报告](../../.claude/reports/2026-12-21-better-harness-orchestration-implementation.md)
- [Skill 规范归属与脚本检查优化报告](../../.claude/reports/2026-12-21-better-harness-skill-script-optimization.md)

以上前三份是历史基线报告，需结合各自记录的分支和提交快照阅读；当前实现状态以最新 dev 和实施报告为准。
- [整体端到端语义审查与第一批架构重构](../../.claude/reports/2026-12-21-better-harness-end-to-end-semantic-audit-and-refactor-round-6.md)
- [知识 Owner 清理与验证/报告契约统一](../../.claude/reports/2026-12-21-better-harness-knowledge-owner-cleanup-round-7.md)

## Claude Code 宿主验证

- [M0 平台兼容性验证计划](docs/m0-platform-compatibility-spike.md)
- [M0 可丢弃宿主探针 Fixture 与执行手册](tests/fixtures/m0-probe/README.md)

以上是待执行的验证材料，不代表宿主验证已经通过。实际验证需在安装了目标 Claude Code 版本的本机环境中执行。

## 确定性检查

从仓库根目录执行：

```bash
python3 plugins/better-harness/scripts/validate.py
python3 -m unittest discover -s plugins/better-harness/tests -v
```

脚本输出只证明其覆盖的静态检查；不代表 Claude Code 已发现、加载或执行 Command / Agent。

## 已知验证边界

当前仓库实现了 Command 和架构复核 Agent 的静态定义。实际插件安装、命令发现、Skill 装配、Task 委派和 Agent 工具权限仍需在目标 Claude Code 版本完成宿主验证。
