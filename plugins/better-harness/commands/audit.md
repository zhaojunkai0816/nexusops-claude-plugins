---
description: "只读审查插件内 Harness 或其中的组件：盘点现状、找问题和根因，按优先级给整改建议。"
argument-hint: "<审计目标，如：plugins/better-harness / 某个组件目录 / 审查这个 hook>"
allowed-tools: Read, Grep, Glob, Skill, Agent, Write, TodoWrite, AskUserQuestion, Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/*), Bash(claude plugin validate *), Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git rev-parse:*), Bash(git show:*)
---

# Harness 审查

本 Command 是只读审查任务入口：审一个组件、一组组件或整套 Harness。主会话负责编排、证据整合与最终交付；共享协议与专业方法由 `better-harness:better-architecture` 及按需装配的专业 Skill 持有。

## 开工

1. 用 Skill 工具加载 `better-harness:better-architecture`，按任务路由判定范围与复杂度。
2. 把 `$ARGUMENTS` 当自由文本读；空值时先取证仓库与插件现状，仍缺关键输入用 AskUserQuestion 问，不静默开工。
3. 用 TodoWrite 建立阶段清单：任务识别、基线与盘点、现状分析、专家复核与验证、综合与报告。
4. 向用户预告需要拍板的点：审计范围与排除项、是否允许运行静态脚本或测试、报告落点；返工上限 2 轮。

## 任务边界

- 目标限插件级 Harness 与混合仓库中的插件部分；范围由内容分析决定为 L1 / L2 / L3。
- 默认只读，不修改被审资产；允许的写入仅限目标项目 `.claude/reports/` 下新建本次 Markdown 审计报告，不覆盖已有报告。
- 主会话是唯一写入者；委派 Agent 只返回文本。
- 不执行任意被审仓库代码或生产 Hook；运行静态脚本、测试或宿主验证需单独授权。

## 执行要点

共享协议见 `better-harness:better-architecture` 的 `workflow-protocol.md`，本命令只写增量：

1. **基线与盘点**：确认仓库、分支/提交快照、范围与授权；先运行 `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inspect_harness.py" "<目标根>"` 盘点文件与引用，再对有文档/脚本/技能等组件形态的目标运行 `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/component-check/check.py" "<目标根>"`（必要时加 `validate.py`）取得机检结果；清单区分存在、未检查、不适用。
2. **现状分析**：L1/L2/L3 按 `better-harness:better-architecture` 的评审方法取证；L2/L3 可委派 `better-harness:harness-analyst`；主会话读取关键文件核验。追踪 `用户任务 → 入口 → 编排 → 专业方法 → 执行者/工具 → 产物 → 消费者 → 验收 → 用户结果`。
3. **能力装配**：为命中的组件加载对应设计层与官方规范层 Skill；不重复维护专家方法，不为形式完整全量加载。
4. **专家复核与验证**：高风险架构结论委派 `better-harness:harness-architecture-reviewer`；组件集合评审委派 `better-harness:component-reviewer`（交接附机检命令、退出码与 ERROR/WARN）；大范围表达审查委派 `better-harness:writing-reviewer`。委派写清六项交接；按 `PASS` / `FAIL` / `BLOCKED` / `SKIP` 分流。优先使用目标仓库自身工具和 CI（需用户授权）；插件形态可运行 `claude plugin validate <路径>`；静态通过不得升级为运行时通过。
5. **综合与报告**：按根因与用户影响归并问题，不按文件罗列；区分观察事实、推断与 `UNKNOWN`；报告至少包含总体结论、基线与覆盖、资产与能力概览、端到端路径、按优先级排序的问题（位置、证据、影响、根因、建议）、正向发现与应保留设计、整改顺序、验证结果与未验证项。

## 完成标准

审查范围与快照明确；端到端路径与证据链完整；问题按根因与影响分级并带位置证据；正向发现与未验证项已列出；报告落盘或说明限制。

## 完成后

- 报告按统一输出契约写入目标项目 `.claude/reports/`；若目录不可写，在对话交付并说明限制。
- 收尾给出下一步：需要整改时 `/better-harness:optimize <报告路径>`；已通过时说明无需下一步。

## 停止条件

- 目标、范围或授权不明确：暂停并问关键问题。
- 盘点或关键脚本失败：保留错误证据，不依赖失败结果过门禁。
- 关键证据不可获得：标记 `UNKNOWN` / `PARTIAL`，不编造结论。
- 仓库快照变化：刷新基线并重新检查受影响资产。
- 用户要求实施整改：结束只读审计，转入独立优化任务并重新确认范围与授权。
