# 落地与回退

方案确认后才进入落地。落地顺序只有一个原则：**仓库真相源先于平台对象，平台对象先于 issue，issue 先于真实 run。**

## 落地前确认

在创建任何对象前，向用户给出：

- 对象清单：要建哪些状态、标签、属性、workflow、agent、project、resource。
- 关键字段：名称、key、分类、handler、lead、执行模式。
- 回退顺序：如果方案被否，按什么顺序撤销。
- 影响面：会改哪些现有项目、workflow 与 agent。

用户确认后再写。不要用「先建一个看看」代替确认。

## 对象清单

### 仓库侧

- 角色文件：`.claude/agents/*.md`。
- 编排 runbook：command 或 skill。
- 状态与流程配置：仓库内可审查的配置文件。
- 单元契约与计划。
- 审查报告、验证报告与证据目录。
- 平台前置段：跨角色约束。

这些路径必须先存在，agent instructions 才能引用。**不要先建 agent 再补仓库文件。**

### 水位接线

上下文水位是落地的一部分，不是上线后的优化项：

- 项目级安装并启用 `guardian`，登记项目 `.claude/settings.json` 的 `enabledPlugins`。
- 配置 `GUARDIAN_CONTEXT_MODE=handoff`、提醒与交接阈值；团队统一值放 `project.yaml` 的 `nexusops.env`，机器特定值才放 `project.local.yaml`。
- 在 run worktree 内执行 `nexusops-plugins env`，确认能读到 `GUARDIAN_CONTEXT_MODE/WARN/HANDOFF`。
- 确认长任务走 issue run；chat 不加载项目 hook，不作为水位载体。
- 设计里写清检查点路径、交接文件模板与续跑 issue 协议。
- 首次 run 前验证 `guardian-context-meter.jsonl` 有记录，不出现 `no-usage` 持续堆积；任务目录会清理，需留存时用 `GUARDIAN_LOG_DIR` 重定向。

### 平台侧

| 对象 | 建什么 | 依赖 |
| --- | --- | --- |
| 状态 | 自定义状态 + 复用内置状态 | workspace 权限 |
| 标签 | 工作性质标签 | 无 |
| 属性 | 类型、阶段、批次、证明、阻塞原因等 | owner/admin |
| workflow | 步骤、handler、instructions、next/back | 状态目录 |
| agent | 编排器 instructions、并发、runtime、权限 | 仓库角色文件 |
| project | 标题、description、lead | 无 |
| resource | `github_repo` 或 `local_directory` | daemon |
| 绑定 | project workflow、agent skills | workflow / skill |
| issue | 父 issue、单元 issue、台账项 | project / property |

## 依赖顺序

1. 仓库角色文件与 runbook。
2. 状态目录。
3. 标签与属性。
4. workflow。
5. agent。
6. project。
7. project resource。
8. 绑定 workflow。
9. 绑定 agent 技能。
10. 建 issue。
11. 第一次真实 run。

每步创建前先读现状查重；已存在则只更新差异。

## 写操作确认门

以下动作必须先提议、后执行：

- 创建或归档状态。
- 创建或替换 workflow，切换项目 workflow。
- 创建、更新、复制 agent，改 instructions、并发、runtime、权限。
- 修改 project resource，尤其 `local_directory`。
- 批量创建 issue 或子 issue。
- 触发真实 run。

批量操作前先给对象清单与回退顺序；单次操作至少说明影响面。

## 核对

落地后按对象逐项核对：

- 状态：数量、名称、key、分类、颜色是否符合方案。
- workflow：步骤顺序、handler、门负责人、next/back 是否正确。
- agent：instructions 是否与仓库文件一致，并发、runtime、权限是否合理。
- project：lead、description、workflow 绑定、resource 执行模式是否正确。
- 绑定：agent 技能列表是否包含目标技能。
- issue：类型、阶段、parent、stage、属性是否齐全。
- 水位：guardian 是否加载、模式与阈值是否生效、issue run 是否产生水位流水。

具体读取命令查 `multica:multica-platform` 的 projects-workflows、agents-squads 与 issues。

## 同步与幂等

- 仓库保存 agent 的 instructions、描述、并发、runtime 绑定与权限。
- 平台 UI 变更后立即做声明式同步，再体检比对。
- 同步脚本先读取、比对，只对差异执行更新。
- 编排器创建单元前按业务键查重，重复唤醒不重复建。
- 批量脚本失败时从失败点继续，不从头重跑写操作。

## 回退

回退顺序与创建相反：

1. 解绑或关闭项目 workflow。
2. 删除或关闭 issue。
3. 删除 project 或解除 resource。
4. 解绑 agent 技能。
5. 归档 agent。
6. 项目 workflow 切回 Default。
7. 归档状态；有 issue 占用时先迁移 issue。

- 删除前记录对象 id 与配置，便于恢复。
- 有 issue 占用的状态不能归档。
- workflow 被项目使用时不能删除。
- 回退计划要写进方案，不要等出事再想。

## 第一次真实 run

首次 run 只验证设计，不追求产量：

- 观察 run 结束后 issue 是否停在编排器显式设置的状态。
- 观察 blocked 是否保持，是否被平台自动改回。
- 观察子 issue 的阶段屏障是否按预期唤醒父 assignee。
- 观察产物是否落在仓库预期路径，issue 是否只留指针。
- 观察评论长度与附件范围是否符合约定。
- 观察 token 用量与失败原因是否可查。
- 观察水位链路：临时降低阈值验证提醒或交接；确认检查点与续跑 issue。

任一项不符合，先修设计或平台对象，再扩量。不要用第二次 run 掩盖第一次的问题。
