# Better Harness Dogfooding 第一轮：编排工作流与上下文边界审计

- 日期：2026-12-21
- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 审计快照：`21ee4d0b5c0180af2569335e7ebfc5d4d4083ded18734455ac5da4d9efae24e0`
- 审计对象：`plugins/better-harness` 插件级 Harness
- 审计轮次：Dogfooding Round 1
- 本轮主题：完整审计的执行规模、上下文分区、跨上下文恢复与只读报告边界
- 性质：基于 Git Tree 与源文件的静态架构审计；未执行 Claude Code 宿主测试

## 1. 执行结论

Better Harness 已经建立了相对完整的编排架构：Command 负责用户任务入口和全局流程，Skill 负责专业知识，Agent 按需承担隔离任务，Script 负责确定性工作；架构文档也定义了阶段状态、检查点、失败恢复和 Markdown 报告。

但本轮发现，**架构协议与实际执行入口之间仍存在关键落差**：`harness-audit` 将完整审计描述为六阶段工作流，却没有规定何时单上下文完成、何时拆分独立工作单元、何时持久化检查点，以及后续上下文如何可靠恢复。现有 Agent 主要被定义为独立复核者，没有被纳入可按需分区的分析执行模型。

另发现只读边界和报告写入规则在不同文件中表述不一致。以上问题不否定现有组件划分，但会使大型审计过度依赖单个上下文，并让自审的报告写入权限产生歧义。

## 2. 审计范围与证据

本轮检查：
- 当前 `dev` 分支引用与递归 Git Tree；
- `commands/harness-audit.md`、`commands/harness-optimize.md`；
- `agents/plugin-architecture-reviewer.md`；
- `skills/better-harness/SKILL.md`；
- `references/plugin-audit-method.md`、`references/composition-contracts.md`、`references/report-format.md`；
- `docs/command-agent-architecture.md`；
- `docs/orchestration-architecture.md` 中的状态机、阶段契约、上下文基线、检查点、恢复和报告归档约定；
- 现有历史审计与实施报告、README、CI 工作流。

本轮未逐字审阅全部 30 份 References，也未审查所有六个 Skill 的全部专业细节；不对这些范围作质量结论。未运行脚本、CI 或 Claude Code 宿主测试。

## 3. 资产与结构观察

当前递归树确认 Better Harness 包含：
- 6 个 Skill；
- 2 个 Command：`harness-audit`、`harness-optimize`；
- 2 个 Agent：`plugin-architecture-reviewer`、`writing-reviewer`；
- 6 个 Script；
- 30 份 Reference；
- 1 份脚本单元测试文件；
- 插件文档、manifest、README 和仓库级 CI。

本轮不把资产数量作为质量判断依据。重点是这些资产能否支撑复杂任务的真实执行边界。

## 4. 确认问题

### DOGFOOD-01：完整审计缺少可执行的上下文规模策略

**优先级：P1**

涉及：
- `plugins/better-harness/commands/harness-audit.md`
- `plugins/better-harness/skills/better-harness/references/composition-contracts.md`
- `plugins/better-harness/docs/orchestration-architecture.md`

证据：
- `harness-audit.md` 定义阶段 1 至阶段 6，并要求主编排者组织流程，但没有定义审计规模评估、执行单元拆分条件或跨上下文恢复入口。
- `composition-contracts.md` 指出单次会话的简单任务可能不需要交接文件，但没有给出复杂任务何时必须持久化、如何划分工作单元的判断规则。
- `orchestration-architecture.md` 第 15 节定义了检查点字段和快照恢复规则，但没有将其与 Command 的执行策略、Agent 委派条件和报告交付形成完整的操作指令。
- `plugin-architecture-reviewer` 被定义为独立只读复核者；Command 只在需要第二视角时委派，没有说明如何为多个独立问题域建立边界清晰的分析单元。

影响：
- 大型插件审计容易退化为一个上下文连续读取所有文件、执行所有分析并在末尾综合的单体任务。
- 上下文压力出现时，Command 缺少明确的分区和交接决策，容易丢失早期证据或降低综合质量。
- 如果直接按阶段或文件数量创建 Agent，又会造成过度拆分、重复读取和结果整合成本。

根因：
- 设计把阶段、执行者和上下文边界混在同一工作流叙述中；已有检查点是抽象协议，未明确“何时拆、按什么拆、谁综合、何时恢复”。

整改：
- 区分逻辑阶段与独立执行单元。
- 增加单上下文、分区执行、跨上下文恢复三种策略，并按独立判断目标、关系复杂度、资料规模和上下文保留能力决定。
- 主会话负责全局计划、冲突处理和最终验收；Agent 仅在隔离、并行或权限差异有实际收益时承担边界明确的工作单元。
- 跨上下文恢复使用 Markdown 检查点和阶段报告，不引入 JSON 状态协议或状态数据库。
- 明确当前没有已验证的自动创建新主会话机制；后续会话通过重新调用工作流并读取检查点恢复。

### DOGFOOD-02：审计只读边界与报告写入例外相互矛盾

**优先级：P1**

涉及：
- `plugins/better-harness/commands/harness-audit.md`
- `plugins/better-harness/docs/command-agent-architecture.md`
- `plugins/better-harness/docs/orchestration-architecture.md` 第 16 节

证据：
- Command 的任务边界禁止创建、删除、覆盖或提交被审计仓库文件，同时又要求将报告写入目标仓库的 `.claude/reports/`。
- Command-Agent 设计文档明确报告目录允许新建 Markdown 报告。
- 架构文档第 16 节明确将报告视为独立交付物，并允许在目标目录写入。

影响：
- 当 Better Harness 审计自身仓库时，报告路径位于被审计仓库内，执行者可能错误地拒绝写报告，或错误地扩大写入权限。
- 只读承诺无法准确表达审计对象与审计交付物的边界。

整改：
- 明确被审计资产保持只读；在目标 `.claude/reports/` 新建本次 Markdown 报告是唯一写入例外。
- 禁止覆盖、修改其他目标文件或执行提交；目录不可写时退回对话交付。

## 5. 正向发现与应保留设计

1. Command 与 Skill 按用户任务和专业知识分工；没有为每个 Skill 配置 Agent。
2. 插件级 `better-harness` 与项目级 `better-project-harness` 有明确审计对象边界。
3. Agent 被限制为独立工作角色，不拥有最终全局验收权。
4. 现有架构文档已区分阶段状态、最终结论和 BLOCKED 恢复状态。
5. 已明确不使用 JSON 报告协议、证据数据库或状态数据库；Markdown 适合作为可读、可复核的跨上下文交付物。
6. 静态证据与宿主运行时证据分级的原则正确，应继续保留。

## 6. 本轮实施的第一批修订

本轮在审计后直接修订以下文件：

| 文件 | 修订 |
| --- | --- |
| `plugins/better-harness/commands/harness-audit.md` | 增加执行规模与上下文策略、工作单元边界、检查点触发条件、恢复流程；明确报告写入是唯一只读例外 |
| `plugins/better-harness/skills/better-harness/references/composition-contracts.md` | 增加逻辑阶段与执行单元的区别、上下文分区准则、检查点最小信息、快照有效性和恢复规则 |
| `.claude/reports/2026-12-21-better-harness-dogfood-round-1.md` | 记录本轮审计证据、问题、修订和限制 |

修订遵循以下限制：
- 未新增 Command、Agent、Skill、Hook 或 Script。
- 未引入 JSON 报告、状态文件、状态数据库或复杂协议。
- 未声称具备自动跨主会话编排；恢复依赖 Markdown 检查点和后续工作流调用。
- 未修改 `main` 分支。

## 7. 本轮完成标准与剩余验证

已完成：
- 固定 `dev` 快照并读取递归 Git Tree；
- 静态检查审计 Command、架构协议、Agent 职责和报告约定；
- 识别上下文边界与只读报告权限问题；
- 修订审计入口与组合契约；
- 形成第一轮 Markdown 审计报告。

未执行：
- Claude Code 宿主中的 Command 发现、Skill 装配、Agent 委派与跨会话恢复测试；
- 本地脚本、单元测试或 CI 运行；
- 全部 30 份 Reference 的逐项审查。

因此本轮结论是**静态架构审计与文档级修订已完成**，不是端到端运行时能力已验证。

## 8. 下一轮审计建议

下一轮应检查专业分析层是否真正能支撑上述执行模型，重点是：
1. 六个 Skill 的触发边界和相互路由是否清楚；
2. Reference 是否存在失效路由、隐式依赖或重复 Owner；
3. 专业 Skill 是否把完整工作流复制进自身，或反过来依赖 Command 才能独立使用；
4. Agent 的预加载方法是否最小且与角色匹配；
5. 现有 Agent 是否能承担被委派的独立工作单元，还是只适合第二视角复核。

不要预设新增 Agent；先根据实际执行边界判断现有组件是否足够。
