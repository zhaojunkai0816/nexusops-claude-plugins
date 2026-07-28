---
name: evolve
description: AINMM 成熟度提升路径（借鉴 AINMM 框架，来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g）。基于 assess 评估结果，给当前成熟度等级到下一级的具体提升路径（核心行动 + 步骤 + 预期耗时 + 常见障碍 + 关键里程碑）。当用户要「提升 AI Native 成熟度/从 ML1 到 ML2/怎么补短板/演进路径/下一步做什么/Context Day/Skill Sprint/Gate Sprint/Contract Sprint」时使用。
argument-hint: "[--no-write] <当前等级 ML1-ML5>  # 如 ML1；可省略，则先读 .claude/assess/ainmm-report.md 取等级"
allowed-tools: ["Read", "Glob", "Grep", "Bash", "Write"]
---

# evolve —— AINMM 成熟度提升路径

基于 assess 评估结果，给当前等级到下一级的具体提升路径。借鉴 AINMM 框架（来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g）。

## 执行流程

### 1. 确定当前等级 + 校验

- 若参数给了等级（如 `ML1`），直接用。
- 若没给，读 `.claude/assess/ainmm-report.md` 取等级。文件不存在则提示用户先跑 `/ainmm:assess`。
- **校验（参数 vs 报告不一致）**：若参数等级 ≠ 报告等级，以参数为准，但在输出开头提示「报告等级为 MLx，与传入 MLy 不一致，按 MLy 出路径，建议重跑 assess 确认」。

### 2. ML5 封顶判断

当前级为 ML5 → 不升一级，读 [references/paths.md](references/paths.md) 的「ML5 封顶」段，转向跨项目复用与生态建设（PA5 跨域能力）。结束。

### 3. 读对应提升路径段

读 [references/paths.md](references/paths.md) 里**当前级→下一级**那一段（只读这一段，不加载全部）：
- ML1 起点 → 「ML1 起点：Context Day」
- ML1 → ML2 → 「ML1 → ML2：Skill Sprint + Gate Sprint」
- ML2 → ML3 → 「ML2 → ML3：Contract Sprint」
- ML3 → ML4 → 「ML3 → ML4：Metrics Sprint + Evolution Sprint」
- ML4 → ML5 → 「ML4 → ML5：Ecosystem Sprint」

同时读 [../assess/references/ml-definitions.md](../assess/references/ml-definitions.md) 拿目标级的关键过程域 SG/SP（用于短板就近补强）。

### 4. 结合短板就近补强

若 assess 报告在，读其最弱维度（PA）。**按当前级别就近补强**——不回到低级别已做过的步骤，而是在**目标级**的 ML 定义里找该 PA 的 SP 作为本次重点：
- 例：当前 ML2 升 ML3 且 D1 偏弱 → 指向 ML3 的 PA1「上下文覆盖核心业务领域」（ml-definitions.md 的 SP1.1），不回到 ML1 的「建 AGENTS.md」。
- 通用判据：最弱维度 → 目标级 ml-definitions 里该 PA 的 SP → 作为路径里优先加粗的步骤。

### 5. 按转型主动拉规范细节

输出路径后，**按本次转型涉及的维度主动读**本插件 `project-rules` skill 的对应 reference 给具体写法（不等用户问）：
- 涉及 Gate 升级（→ML2 建门禁 / →ML3 扩 Gate1-4）→ 读 [../project-rules/references/verification-gates.md](../project-rules/references/verification-gates.md) 给具体 Gate 命令与判定。
- 涉及契约（→ML3）→ 读 [../project-rules/references/collaboration-contract.md](../project-rules/references/collaboration-contract.md) 给 DbC + 置信度路由 + 8 阶段 SOP 写法。
- 涉及踩坑沉淀（→ML2/ML4）→ 读 [../project-rules/references/known-bad-patterns.md](../project-rules/references/known-bad-patterns.md) 给 Gotchas 清单范例。
- 涉及 memory 机制（→ML1/ML2）→ 读 [../project-rules/references/memory-convention.md](../project-rules/references/memory-convention.md) 给存放约定。

### 6. 输出 + 落盘

输出：核心行动 + 步骤（短板维度优先加粗）+ 预期耗时 + 常见障碍 + 关键里程碑。

**默认落盘**到 `.claude/assess/evolve-plan-<当前级>-to-<下一级>.md`（跟 repo 走）。`--no-write` 参数则只输出不落盘。落盘用 `Write` 工具（主会话有交互权限），失败则在对话输出，不阻塞。

## 红线

- **不一次性铺全部等级**——只给当前级→下一级，逐级递进（paths.md 按段加载）。
- **不脱离 assess 空谈**——若 assess 报告在，按其短板维度在目标级就近补强，不回退到已做过的基础步骤。
- **不硬定时间**——预期耗时是参考（文章原文也是"供参考"），按团队实际。
- **不被动等问**——涉及 Gate/契约/踩坑/memory 的转型，主动拉 project-rules 对应 reference 给具体写法。

## 何时读 reference

本 skill 给流程骨架。五段提升路径在 [references/paths.md](references/paths.md)，等级定义在 `../assess/references/ml-definitions.md`，规范细节在本插件 `project-rules` skill 的 references。
