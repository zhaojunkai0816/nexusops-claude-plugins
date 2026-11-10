# 五大过程域（Process Area, PA）

> AINMM 将 AI Native 研发能力分解为五大过程域，每个对应 Harness 一层。本文件是 PA 定义真相源，[ml-definitions.md](ml-definitions.md) 各等级的关键过程域要求引用此处的 SG/SP 编号。
> 借鉴 AINMM 框架

## 速查

| PA | 过程域 | 对应 Harness 层 | 核心问题 |
| --- | --- | --- | --- |
| PA1 | 上下文工程（Context Engineering） | Layer 1 | AI 能否"认识"项目？ |
| PA2 | 能力封装（Capability Encapsulation） | Layer 2 | AI 有没有"可控的手脚"？ |
| PA3 | 验证回路（Verification Loop） | Layer 3 | AI 的产出"可信任"吗？ |
| PA4 | 协作契约（Collaboration Contract） | Layer 4 | 人和 AI 的边界清晰吗？ |
| PA5 | 自进化（Self-Evolution） | Layer 5 | 系统越用越好吗？自进化可控吗？ |

每个 PA 包含：特定目标（SG）、特定实践（SP）、通用目标（GG）、度量指标。下文给每个 PA 的目标与实践骨架；**各等级对哪个 PA 提强制要求、达标判据，见 [ml-definitions.md](ml-definitions.md)**。

---

## PA1 上下文工程（Context Engineering）

**核心问题**：AI 能否"认识"项目——不靠人在对话框反复补充背景。

### SG1：仓库即真相源（Repository as Single Source of Truth）
- SP1.1 创建 AGENTS.md（或等效结构化上下文文档），含项目概览、技术栈、目录结构、编码规范、禁止事项；遵循"地图而非手册"原则（~100-200 行，索引指路而非面面俱到）。
- SP1.2 建立 docs/ 目录，结构化存放设计文档、架构说明、中间件参考；不追求完美，先覆盖"AI 不知道就会写错"的关键知识。
- SP1.3 信息分级——"AI 不知道就会写错"的放 AGENTS.md，"只是写不够好"的放 docs/ 链接。

### SG2：新人（人或 AI）能通过读文档上手
- SP2.1 AI Agent 能正确回答"项目做什么、用什么技术栈、哪些事不能做"。

### 可演进目标（ML2 起）
- AGENTS.md 版本化，变更有记录。
- 建立 MEMORY.md，记录踩坑经验（问题→根因→解法）。
- 上下文覆盖核心业务领域，AI 能理解业务语境。

> **落地参考**：`ainmm:ainmm-norms` 的 [memory-convention.md](../../ainmm-norms/references/memory-convention.md)（memory 存放约定）即 PA1 的工程实现。

---

## PA2 能力封装（Capability Encapsulation）

**核心问题**：AI 有没有"可控的手脚"——执行能力被结构化封装为可复用 Skill。

### SG1：高频操作 Skill 化
- SP2.1 识别 Top 3 高频操作（如新增 API、改 DB 字段、代码审查），封装为 SKILL.md。
- SP2.2 Skill 定义包含：触发条件（何时用）、执行步骤（做什么）、验证标准（怎么确认做对）、已知陷阱（Gotchas）。

### SG2：AI 能触达生产系统
- SP2.3 协议桥/API 网关就位，AI 能调用生产系统做端到端验证。

### 可演进目标（ML3 起）
- 核心业务链路有 Skill 覆盖。
- Skill 库持续演进，Skill 调用频次、成功率被监控。

---

## PA3 验证回路（Verification Loop）

**核心问题**：AI 的产出"可信任"吗——通过自动化门禁用证据验证，不靠人工全量 Review。

### SG1：建立基础门禁（ML2）
- SP3.1 Gate 1（编译/类型检查）就位。
- SP3.2 Gate 2（架构约束验证）就位，报错信息含"违反了什么规则 + 为什么是问题 + 怎么修"。

### SG1+：验证门禁覆盖全链路（ML3）
- SP3.3 Gate 1-4 全链路覆盖：编译 → 架构 → 单元测试 → 集成/E2E。
- 存量问题建立基线，只报新增 issue（避免"一上来几千条报错"的劝退效应）；**基线条目必须登记 backlog（owner + 复评期限），按缺陷排期偿还**——有基线无偿还计划视为永久兼容，不通过该项评估。

### 可演进目标（ML4 起）
- 验证门禁指标（通过率、平均修复时间）被监控。
- Critic Agent 运行（AI 审 AI + 橡皮图章检测）。

> **落地参考**：`ainmm:ainmm-norms` 的 [verification-gates.md](../../ainmm-norms/references/verification-gates.md)（Gate1-4 命令与判定映射）即 PA3 的工程实现。

---

## PA4 协作契约（Collaboration Contract）

**核心问题**：人和 AI 的边界是什么、边界清晰吗——通过契约式设计定义协作范围。

### SG1：契约式设计落地
- SP4.1 前置断言（开工前复述目标 + 成功标准）、后置断言（完成时用外部证据验证）、不变式（外部 Spec 不可篡改）定义清晰。

### SG2：置信度路由运行
- SP4.2 四级分流规则部署：高置信（>90%）自动推进、中置信（60-90%）标记审查、低置信（30-60%）暂停等人、极低置信（<30%）拒绝执行。阈值可基于数据校准。

### SG3：8 阶段协作 SOP 标准化
- SP4.3 团队内推行统一协作流程：目标收敛 → 状态恢复 → 上下文装配 → 任务分块 → 链路设计 → 执行前校准 → 外部验证 → 回写。每阶段有明确输入、输出、完成判据。
- SP4.4 偏航检测信号定义清晰：绕过阶段目标直接谈总目标、跳过中间产物直接改代码、用主观语气替代客观证据、混淆阶段完成和全局完成。

> **落地参考**：`ainmm:ainmm-norms` 的 [collaboration-contract.md](../../ainmm-norms/references/collaboration-contract.md)（DbC + 置信度路由 + 8 阶段 SOP + 偏航检测）即 PA4 的工程实现。

---

## PA5 自进化（Self-Evolution）

**核心问题**：系统越用越好吗、自进化可控吗——经验自动沉淀、机制与运行时解耦、成果可复用。

### SG1：经验沉淀（ML2 起）
- SP5.1 MEMORY.md 按"问题→根因→解法"结构化；Gotchas 清单运行。

### SG1+：关键指标量化管理（ML4）
- SP5.2 Gate 通过率、Review 修改率、AI 自主完成率、举手频率、Skill 调用频次等指标持续采集；**skill 使用指标（使用频率/落地率/绕过率）+ 月度观测报告**（见 `ainmm:ainmm-observation` skill）。

### SG2：自进化机制运行（ML4）
- SP5.3 定期 Skill 审查 + 离线优化。
- SP5.4 自进化与主运行时解耦：运行时产生轨迹 → 离线进化器分析优化 → 人工确认 → 写回。

### SG3：对抗式审查（ML4）
- SP5.5 Critic Agent 运行，配合橡皮图章检测（大 diff + 零 issue = 可能走过场）。

### 跨域能力（ML5）
- SP5.6 进化成果可复制：个体项目优化出的 patterns、Skill、阈值能复用给新项目。
- SP5.7 虚拟 Monorepo 运行：AI 上下文从代码扩展到产品/设计/运维文档。
- SP5.8 组织级 AI Native 能力：人员轮岗不影响 AI 协作能力，能力成为组织资产。

> **落地参考**：把"经验沉淀"做成"飞轮反哺"（如 hook 自动扫 spec 完整性 + 分析 session log 反哺物料）即 PA5 的雏形；完整观测闭环（Hook 采集 → 5 指标 → 观测报告 → 反馈调优）见 `ainmm:ainmm-observation` 的 [SKILL.md](../../ainmm-observation/SKILL.md)。
