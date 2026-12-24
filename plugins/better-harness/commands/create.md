---
description: "创建一套插件 Harness 或其中的组件：先建模并出方案，确认后按授权实施并验证。"
argument-hint: "<创建目标，如：设计并建设敏捷开发插件的 Harness；先只出方案>"
allowed-tools: Read, Grep, Glob, Edit, Write, Skill, Agent, TodoWrite, AskUserQuestion, Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/*), Bash(claude plugin validate *), Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git rev-parse:*), Bash(git show:*)
---

# Harness 创建

本 Command 是创建任务入口：创建一套 Harness，或其中一个 / 多个组件及其协作方式。主会话是编排者、唯一写入集成者与最终验收者；共享协议与专业方法由 `better-harness:better-architecture` 持有。

## 开工

1. 用 Skill 工具加载 `better-harness:better-architecture`，按任务路由判定范围与复杂度。
2. 把 `$ARGUMENTS` 当自由文本读，提取目标、对象、约束、已有方案与授权；缺关键输入用 AskUserQuestion 只问必要问题，不猜目标。
3. 用 TodoWrite 建立阶段清单：任务识别、基线与取证、架构设计、设计门禁、实施、集成验证、交付。进入某阶段置进行中，完成置完成。
4. 向用户预告需要拍板的点：架构方案确认、写入范围与授权、设计门禁结果处理、返工上限 2 轮。

## 任务边界

- 目标是插件级 Harness 或混合仓库中的插件部分；范围由内容分析决定为一个组件、一组组件或整套 Harness。
- 默认先出设计方案、不写入；用户明确要求创建或已提供确认方案时，在写入授权明确后进入实施。
- 设计确认与写入授权分开处理；不可逆、删除、发布、凭据或外部写入另取授权。
- 主会话是唯一写入集成者；委派 Agent 返回报告或产物，不各自定义整体架构。

## 执行要点

共享协议见 `better-harness:better-architecture` 的 `workflow-protocol.md`，本命令只写增量：

1. **基线与工作负载**：先问清谁用、要完成什么、成功标准、失败成本、硬约束与需人工拍板的决定点；盘点现有 skill、agent、command、hook 与引用关系。
2. **能力与架构设计**：按「专业知识 → Skill、独立执行 → Agent、用户入口 → Command、必须自动发生 → Hook」列候选，每个候选写一句存在理由。复杂任务可委派 1–3 个 `better-harness:harness-analyst` 从不同视角产出候选，主会话读取关键证据并裁决。
3. **能力装配**：为涉及的组件配对加载设计层 Skill 与官方规范层 Skill，例如 `better-harness:better-skill` + `plugin-dev:skill-development`；插件结构任务加载 `plugin-dev:plugin-structure`。必需官方能力不可用时停止并说明，不得用未核验记忆替代。
4. **设计门禁**：L2/L3 或高风险设计委派 `better-harness:harness-architecture-reviewer` 独立评审，按 `PASS` / `CONDITIONAL` / `BLOCKED` 分流；`BLOCKED` 返工，返工上限 2 轮。
5. **实施**：按授权与组件类型调用 `better-harness:skill-implementer`、`better-harness:agent-implementer`、`better-harness:hook-implementer`；Command、Manifest 与跨组件接线由主会话完成；不同实施者不得共享写入文件；写前确认范围。
6. **验证与交付**：运行目标已有的静态检查；对插件目标运行 `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/component-check/check.py" <目标>`（必要时加 `validate.py`），记录命令、退出码与 ERROR/WARN；实施后按需委派 `better-harness:component-reviewer` / `better-harness:writing-reviewer`，交接时附机检结果；插件形态运行 `claude plugin validate`。目标仓库测试或 CI 需用户授权后执行，否则请用户执行并记录结果；未执行项标记 `UNKNOWN`。

## 完成标准

目标工作负载与能力模型完整；组件与协作者有明确负责人与存在理由；设计层与规范层能力实际装配；设计门禁通过或受限项明确；实施结果与设计一致；机检与宿主验证分别记录；未验证项与剩余风险明确。

## 停止条件

- 目标、范围、快照或写入授权不清：暂停并问关键问题。
- 必需官方能力不可用、设计门禁 `BLOCKED` 且返工达上限、验证失败：停止并说明，不宣称完成。
- 用户只要求设计：在阶段 3 后交付方案，不进入实施。
- 范围升级或发现体系性根因需要改变目标范围：先确认再继续。

## 收尾

给出结论、实际执行模式（只设计 / 设计并实施 / 按方案实施）、验证证据与未验证项；需要独立验收或后续优化时，下一步可用 `/better-harness:audit <目标根>` 或 `/better-harness:optimize <目标根>`。
