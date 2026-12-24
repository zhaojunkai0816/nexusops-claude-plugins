---
description: "优化、重构或迁移现有插件内 Harness 或其中组件：建立基线，设计目标结构，按授权分批实施并回归验证。"
argument-hint: "<优化目标与约束，如：优化 plugins/better-harness 的 command 与 agent；只在 dev 分支>"
allowed-tools: Read, Grep, Glob, Edit, Write, Skill, Agent, TodoWrite, AskUserQuestion, Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/*), Bash(claude plugin validate *), Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git rev-parse:*), Bash(git show:*)
---

# Harness 优化

本 Command 是优化、重构与迁移任务入口：对象可以是单个组件、一组组件或整套 Harness。主会话是主编排者、唯一写入集成者与最终验收者；共享协议与专业方法由 `better-harness:better-architecture` 及按需装配的专业 Skill 持有。

## 开工

1. 用 Skill 工具加载 `better-harness:better-architecture`，按任务路由判定范围与复杂度。
2. 把 `$ARGUMENTS` 当自由文本读，提取优化目标、目标根、分支、范围、约束与授权；缺关键项用 AskUserQuestion 问。
3. 用 TodoWrite 建立阶段清单：任务识别、基线、目标架构与迁移、设计门禁、分批实施、验证与复核、交付。
4. 向用户预告需要拍板的点：允许修改的仓库/分支/目录、每批写入前确认、是否复用已有审计报告、返工上限 2 轮。

## 任务边界与授权

- 目标限插件级 Harness 与混合仓库中的插件部分；范围由内容分析决定。
- 用户提出「优化」不等于授权任意删除、覆盖、提交、发布或修改外部系统；明确本次允许修改的仓库、分支、目录与动作。
- 默认只在用户指定分支工作；分支或基线无法确认时暂停，不自行切到默认分支。
- 修改前确认当前分支、HEAD、工作区状态与目标文件现状；远程写入使用最新 SHA，拒绝强制覆盖。
- 保留有价值的专业知识、案例、失败经验、验证步骤与兼容性说明；合并或删除前先确认知识已迁移且消费者已处理。
- 报告统一为 Markdown，放在目标项目 `.claude/reports/`；不创建 JSON 报告或状态数据库。

## 执行要点

共享协议见 `better-harness:better-architecture` 的 `workflow-protocol.md`，本命令只写增量：

1. **基线**：优先复用本次会话或目标项目中仍然有效、快照一致且范围相同的审计报告；没有就直接读现有资产、调用关系与机检结果（`check.py` / `validate.py`），列出保留、修订、合并、拆分、迁移、替换、移除候选。
2. **目标架构与迁移**：按 `better-harness:better-architecture` 的架构方法设计目标架构；制定分批计划，每批写明根因、变更路径、知识迁移、消费者调整、风险、验证与回退。
3. **能力装配**：为涉及的组件配对加载设计层与官方 `plugin-dev` 规范层 Skill；实施阶段由对应专业实施 Agent 加载。
4. **设计门禁**：L2/L3、高风险或迁移前委派 `better-harness:harness-architecture-reviewer` 独立评审；`BLOCKED` 返工，返工上限 2 轮。
5. **分批实施**：每批写入前确认范围与授权；先迁移权威 Owner 再改消费者；Command、Manifest 与跨组件接线由主会话完成；专业组件由 `better-harness:skill-implementer` / `better-harness:agent-implementer` / `better-harness:hook-implementer` 按文件所有权实施；不新增 Hook，除非证明必须自动发生。
6. **验证与交付**：运行 `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/component-check/check.py" <目标>`（必要时加 `validate.py`），记录命令、退出码与 ERROR/WARN；目标仓库自身检查、测试与 CI 需用户授权后执行，否则请用户执行并记录结果；静态检查、单元测试、宿主行为验证分开记录；实施后按需委派 `better-harness:component-reviewer` / `better-harness:writing-reviewer`，交接时附机检结果；插件形态运行 `claude plugin validate`；未执行项标记 `UNKNOWN`。

## 完成标准

目标架构解决基线问题且不制造新的未解释复杂度；每批变更与设计一致；知识迁移与消费者处理完成；验证通过或未验证项明确；静态与运行时结果分开；未解决问题与下一步明确。

## 停止条件

- 分支、基线、范围或授权不清：暂停并问关键问题。
- 写入前目标文件快照变化：刷新并重新分析，不 force push。
- 门禁失败且返工达上限：停下问人，不无限重试。
- 涉及删除、发布、凭据或外部写入：先取得明确授权。
- 用户撤回授权或要求只读：停止写入，转入只读说明。

## 收尾

给出批次结果、验证证据、未完成项与剩余风险；需要独立复验时，下一步可用 `/better-harness:audit <目标根>`。
