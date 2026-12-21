# Better Harness 知识 Owner 清理与验证/报告契约统一

- 日期：2026-12-21
- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 基线：e19e17d4b3fcd5d36cc62c25bcd9da702be62b344203188226e3f8410efd0f6a
- 本批目标：完成批次 2 的通用契约 Owner 清理，不改变组件数量和产品入口。

## 1. 本批审查结论

本批重新检查了架构基线、组合契约、插件级审计方法与报告模板、项目级审计方法与报告模板、两套运行时验证方法、项目级 Skill 和迁移映射。

确认了三类需要治理的问题：

1. **验证模型重复。** 插件级与项目级 Runtime Reference 各自维护六层验证模型和 VERIFIED / FAILED / PARTIAL / UNKNOWN / NOT_APPLICABLE 结论等级；两者语义一致，但独立维护，存在未来漂移风险。
2. **严重程度词汇冲突。** 架构基线使用 BLOCKER / HIGH / MEDIUM / LOW；插件报告和项目报告使用 P0 / P1 / P2 / P3。两套词汇没有正式映射，导致同一问题可能在架构门禁和报告中被赋予不同等级。
3. **工作流阶段与工作单元状态易混淆。** 架构基线拥有 BASELINE / DISCOVERY / ANALYSIS / EXPERT_REVIEW / VALIDATION / SYNTHESIS 以及 ACCEPTED / PARTIAL / FAILED / BLOCKED；组合契约另有 PENDING / IN_PROGRESS / PASS / FAIL / BLOCKED / SKIPPED。两者实际属于不同层级，但此前没有在状态定义处直接说明。

另外，项目级审计方法重复了一份报告问题字段模板；报告结构已经由 project-report-format 唯一维护。现已改为引用。

## 2. Owner 决策

| 内容 | 唯一 Owner | 其他文件职责 |
| --- | --- | --- |
| 系统工作流阶段、终态与风险门禁 | `docs/orchestration-architecture.md` | Command 遵循，不复制状态机 |
| 工作单元状态、交接、幂等与恢复 | `skills/better-harness/references/composition-contracts.md` | 架构文档只描述顶层工作流阶段 |
| 六层验证模型与证据结论 | `skills/better-harness/references/runtime-verification.md` | 项目级 Runtime Reference 只维护项目专项测试 |
| 严重程度等级 | `docs/orchestration-architecture.md` 第 17.1 节 | 插件/项目报告模板引用同一等级 |
| 插件报告章节 | `skills/better-harness/references/report-format.md` | 插件审计方法只定义分析步骤 |
| 项目报告章节 | `skills/better-project-harness/references/project-report-format.md` | 项目审计方法引用，不复制模板字段 |
| 插件审计方法 | `skills/better-harness/references/plugin-audit-method.md` | Command 只编排 |
| 项目审计方法 | `skills/better-project-harness/references/project-review.md` | 保留项目上下文、规则继承和工程工具专属审计判据 |

## 3. 本批实际修改

1. 架构文档不再重复维护六层验证表与证据结论等级，改为明确指向通用 Runtime Reference。
2. 架构文档明确工作流阶段/终态、工作单元状态、证据结论是三个不同维度。
3. 组合契约明确 PENDING 等状态只用于工作单元，不定义全局工作流阶段。
4. 项目级 Runtime Reference 移除重复的六层模型和结论等级，保留项目上下文、规则继承、Skill/Agent/Hook、脚本/测试/CI 的专项验证方法。
5. 插件报告模板和项目报告模板统一引用架构基线的 BLOCKER / HIGH / MEDIUM / LOW 严重程度等级，不再使用未经定义映射的 P0–P3。
6. 项目审计方法不再重复报告字段模板，改为引用项目报告格式。
7. 项目级 Skill 明确引用通用 Runtime Owner 与项目专项 Runtime 方法的关系。
8. 迁移映射更新为“通用验证/证据等级共用，项目专项方法独立”，避免历史映射误导为两套独立模型。

## 4. 有意保留的差异

本批没有合并插件级和项目级审计方法、报告模板或全部运行时检查。

- 插件审计关注 manifest、Marketplace、插件目录、组件发现、分发与插件级调用链。
- 项目审计关注 CLAUDE.md / AGENTS.md、规则作用域、继承优先级、项目事实、构建测试和 CI。
- 插件报告和项目报告保留各自的资产盘点、架构分析和领域专属章节。
- 两种审计共用证据模型与严重程度等级，不代表所有审计步骤必须相同。

这种设计避免了两个极端：既不让通用不变量被复制维护，也不为了消除相似文字而破坏领域知识。

## 5. 验证与限制

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| 最新 dev 基线 | VERIFIED | 本轮重新读取 HEAD 与递归树 |
| 核心 Owner 文件审查 | COMPLETED | 架构、组合契约、运行时、报告、项目审计和迁移映射 |
| 文档重构 | MODIFIED | 本批 8 个既有文件修改 |
| 链接/引用静态验证 | NOT_RUN | 本轮未运行本地校验器 |
| 单元测试 | NOT_RUN | 未执行测试 |
| CI | NOT_RUN | 未运行 CI |
| Claude Code 宿主验证 | UNKNOWN | 本轮未执行真实 Skill/Command/Agent 调用 |

本批不宣称测试、CI 或宿主验证通过。所有修改均为文档 Owner 与引用关系调整，没有新增组件或删除专业领域方法。