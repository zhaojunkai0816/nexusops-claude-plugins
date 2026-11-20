---
name: multica-integration
description: "本 skill 用于设计并评审 Multica 接入方案：当用户要设计或评审 Multica 交付链、把现有流程搬到 Multica、规划状态与 workflow、判断怎么拆 issue、设计编排器与子代理分工时使用。覆盖交付/台账项目、issue 层级、人工门、并行与上下文水位续跑。不用于：日常平台命令与 issue 操作、run 现场排障（用 multica:multica-platform）；通用敏捷交付角色方法论（用 agile-dev）。"
user-invocable: false
allowed-tools: Bash(multica *), Bash(git *), Bash(nexusops-rules *), Read, Grep, Glob
---

# 设计 Multica 接入

本 skill 产出一份**按用户现状定制**的接入设计方案，不是一套通用模板。

先采访、再设计、确认后落地。没问清交付单元与团队约束前，不要画状态图。

具体平台命令查 `multica:multica-platform`；本文只管设计、取舍与落地顺序。

## 路由

| 打开 | 什么时候 |
| --- | --- |
| `references/interview.md` | 刚开始，需要问清用户现状与约束；含问题库与适配矩阵 |
| `references/design-catalog.md` | 做建模决策：issue 层级、状态/阶段/类型、workflow、门、编排器、并行、续跑、自动化 |
| `references/mature-patterns.md` | 用户场景接近批量重构/迁移、多业务域、强门控交付时，借用成熟形态 |
| `references/context-watermark.md` | 必读：上下文水位指标、阈值、接线、检查点与续跑协议 |
| `references/output-template.md` | 把设计写成可评审、可落地的方案文档 |
| `references/rollout.md` | 方案已确认，排对象清单、初始化顺序、验证与回退 |
| `references/pitfalls-runtime.md` | 排查运行、状态、工作树、配置同步类问题 |
| `references/pitfalls-collaboration.md` | 排查技能加载、协作内容、代码探索、上下文续跑类问题 |
| `references/checklists.md` | 评审、开跑前、收尾验收 |

## 五步流程

### 1. 采访

按 `references/interview.md` 提问。一次最多 4 个，优先问会改变结构的问题；能从仓库或平台读到的不要问。

至少问清：

- 交付对象有哪几类，哪些需要独立流程。
- 现有阶段与人工审批点。
- 团队角色，谁负责审查与验证。
- 单仓还是多仓，是否需要并行，文件集能否隔离。
- 任务时长与续跑频率。
- 已有平台对象、权限与运行环境。

headless 或用户说「你看着办」时取默认值，把假设写进方案的「开放问题」。

采访结束先复述一份设计简报，让用户确认或纠正，再进入建模。简报格式见 `references/interview.md` 的「设计简报」。

### 2. 建模

按 `references/design-catalog.md` 逐项做取舍：

- 一个 issue 的最小编排单位是什么。
- 要不要父子 issue，拆到多细。
- 状态、阶段、类型三轴怎么分工。
- 哪些是人工门，谁接。
- 几个编排器，各自调哪些仓库子代理。
- 串行还是 worktree 并行。
- 什么时候续跑，检查点放哪。
- 上下文水位用什么指标、阈值、动作与续跑协议（必读 `references/context-watermark.md`）。
- 哪些环节才需要 reconciler、wakeup、autopilot。

如果用户场景接近批量重构、迁移、多业务域或强门控交付，先读 `references/mature-patterns.md`，按需借用「交付项目 + 台账项目、父 issue + 单元 + 续跑、两条工作流、六个编排器」的形态；不接近就按 `design-catalog.md` 裁剪。

每个决定都要能回答「为什么适合这个用户」，不是「通用最佳实践」。

### 3. 出方案

按 `references/output-template.md` 产出设计文档，至少写清：

- 目标与非目标。
- 交付单元与 issue 层级。
- 状态、阶段、类型与门。
- 编排器与子代理分工。
- 仓库真相源路径。
- 平台对象清单与初始化顺序。
- 并行、失败恢复、上下文水位与续跑。
- 验收、回退、开放问题。

方案先给用户确认。**未确认前不建任何平台对象。**

### 4. 落地

按 `references/rollout.md`：

1. 先写仓库 runbook、角色文件、契约与证明载体。
2. 再按依赖顺序建平台对象。
3. 再建 issue。
4. 最后跑第一次真实 run。

任何写命令先提议再执行；批量创建前给对象清单、关键字段与回退顺序，取得用户确认。

### 5. 验收

按 `references/checklists.md` 验证：

- 对象齐全、字段正确、workflow 绑定生效。
- 第一次真实 run 的状态迁移符合设计。
- 单元闭环走完，门能退回与重开。
- 上下文水位链路生效：提醒或交接触发、检查点写入、续跑 issue 可执行。
- stale run 能被发现并置 blocked。
- 回退路径可用。

不要用 dry-run、Fake 客户端或单元测试代替真实 run。

## 四条硬约束

1. **三层分离**：平台管编排，编排器管 issue 流程，仓库子代理管专业交付。平台 instructions 只做指针，不复写角色正文。
2. **单一真相源**：角色、runbook、契约、证明都在仓库；平台对象是投影。投影与仓库不一致时以仓库为准。
3. **状态管谁接，阶段管做到哪，类型管走哪条路**。人工门必须是状态，不是评论约定。
4. **上下文水位是必选项**：每个方案都要写指标、阈值、提醒与交接动作、检查点位置、续跑协议；没有水位策略的方案不算完成。用 `guardian` 的 context hook 落地，长任务走 issue run。

## 异常分类与转交

- 日常命令、状态迁移、评论、mention、wakeup 的现场问题 → `multica:multica-platform`。
- worktree、baseline 提交、daemon 回收、runtime 在线等运行时问题 → `multica:multica-platform` 的 runtimes-environments。
- 设计层的 run 不推进、门没人接、并行冲突、上下文膨胀 → 先查两份 pitfalls，再回 design-catalog 调整。
- 通用交付角色与流程 → `agile-dev` 插件。

## 相关插件

- 平台命令契约：`multica:multica-platform`
- 敏捷交付流程与角色：`agile-dev` 插件
- 代码探索与影响面：`code-review-graph:code-review-graph`