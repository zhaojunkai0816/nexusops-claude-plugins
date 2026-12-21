# Command 与 Agent 编排设计

- 状态：首批实现决策
- 适用范围：Better Harness 插件级工作流
- 基线：2026-12-21 的官方代码库样本与当前 dev 资产盘点
- 运行时状态：文件已定义；Claude Code 宿主发现、调用与权限边界仍待实测

## 1. 设计决策

Better Harness 采用“Command 主导编排、Skill 持有专业方法、Agent 承担必要的独立复核、Script 执行确定性检查”的结构。

Command 是用户主动发起完整任务的入口，不是 Skill 的转发包装。Skill 可以独立调用，也可以由 Command 按需装配。主会话负责任务状态、阶段门禁、证据整合和最终验收；不额外创建通用 Orchestrator Agent。

## 2. Command 划分

| Command | 用户任务 | 副作用等级 | 交付 |
| --- | --- | --- | --- |
| `/better-harness:harness-audit` | 对插件或项目 Harness 执行只读全面审计 | 只读；允许在目标 `.claude/reports/` 新建 Markdown 报告 | 资产/架构审计报告、证据、风险与整改建议 |
| `/better-harness:harness-optimize` | 根据审计结果设计并实施 Harness 优化 | 写入；每次实施必须确认目标分支、范围和授权 | 架构设计、分批变更、验证记录和实施报告 |

两者按风险和完成标准分离，而不是按内部阶段拆分。审计不能偷偷实施；优化不能跳过审计基线。简单组件问答和单项 Skill 任务仍直接使用 Skill，不进入重型 Command。

## 3. Agent 划分

| Agent | 独立价值 | 权限 | 方法装配 | 交付 |
| --- | --- | --- | --- | --- |
| `plugin-architecture-reviewer` | 大范围或高风险插件审查的独立只读第二视角 | Read / Grep / Glob | `better-harness:better-harness` | 架构复核意见 |
| `writing-reviewer` | 大范围表达审查的隔离执行 | Read / Grep / Glob | `better-harness:better-writing` | 写作审查意见 |

不新增通用编排 Agent，不为每个 Skill 配 Agent，不为每个 Command 阶段创建 Agent。Agent 仅返回独立证据和意见，主会话负责冲突处理、变更和最终验收。

## 4. 任务执行模型

```mermaid
flowchart TD
  U[用户目标与授权] --> C{任务入口}
  C --> A[/better-harness:harness-audit/]
  C --> O[/better-harness:harness-optimize/]
  A --> B[基线与资产盘点]
  B --> D[整体架构分析]
  D --> E[按需加载专业 Skill]
  E --> F{是否需要独立复核}
  F -->|是| R[plugin-architecture-reviewer]
  F -->|否| V[静态/运行时验证]
  R --> V
  V --> Q[主会话综合与验收]
  Q --> P[Markdown 审计报告]
  O --> A
  O --> T[目标架构与分批计划]
  T --> I[授权后实施]
  I --> X[每批验证与独立复核]
  X --> Z[实施报告]
```

## 5. 统一门禁

- **基线门禁：**目标、范围、分支/提交和授权明确；快照变化时刷新。
- **盘点门禁：**资产来源和覆盖范围明确；未检查不等于不存在。
- **分析门禁：**事实、推断和未知分离；每个问题有路径或证据。
- **专家门禁：**只加载命中问题域的 Skill；文字提及不等于调用。
- **委派门禁：**Agent 有独立目标、只读权限、明确输入和可验收输出。
- **实施门禁：**写入前确认分支、文件现状和 SHA；删除前完成知识迁移与消费者核对。
- **验证门禁：**静态、测试、宿主运行时证据分层记录；UNKNOWN 不得升级为 VERIFIED。
- **交付门禁：**主会话按用户目标验收；报告 Markdown 归档到目标项目 `.claude/reports/`，不覆盖已有文件。

## 6. 官方实践对照与适用边界

本设计参考 Anthropic 官方 `claude-plugins-official` 仓库的真实实现样本：
- `plugins/code-review/commands/code-review.md`：多阶段 Command、早停、并行审查、候选问题二次验证、误报过滤和外部评论授权。
- `plugins/plugin-dev/agents/skill-reviewer.md`：Agent 触发场景、职责、审查步骤、正向发现和结构化交付。
- `plugins/plugin-dev/skills/plugin-structure/SKILL.md`：插件根目录组件组织和可选目录原则。

官方样本提供工程实践证据，不自动构成平台契约。平台字段、工具权限、命令发现和 Agent 行为仍需以当前 Claude Code 官方文档及目标宿主实测为准。特别是只读 Agent 的工具声明不等于经过宿主验证的安全边界。

## 7. 尚待宿主验证

- Command 是否被目标 Claude Code 版本正确发现、命名和调用；
- Command 是否能够按预期调用插件内 Skill；
- Task 委派是否启动目标 Agent，Agent 的预加载 Skill 是否有效；
- Read / Grep / Glob 是否确实构成该 Agent 的只读可用工具集合；
- `${CLAUDE_PLUGIN_ROOT}` 在各组件和脚本调用位置的解析行为；
- 报告目录创建、权限和失败处理；
- 端到端审计及优化流程的停止、恢复和最终验收。

在上述验证完成前，Command / Agent 的实现状态为“静态定义完成，运行时 UNKNOWN”。
