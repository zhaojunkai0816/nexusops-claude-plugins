---
description: "智能调度总入口：判任务性质选派 agile-dev 角色 agent、编排完整交付链，大批量任务自动拆分并按依赖波次并行。当用户丢一个任务不想自己挑角色或命令、要一站式从需求做到交付时使用。"
argument-hint: '<任务描述，如：把结算页改成新版设计并补测试>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph, TodoWrite, AskUserQuestion
---

# /agile-dev:director

主会话当总监。你负责判性质、选角色、编排链路、把门控、汇总交付。你不亲自写产物。角色 agent 用 Agent 工具调，产物由主会话统一落盘。

## 开工

开工先用 Skill 工具加载 `agile-dev:agile-delivery-flow`。然后做六件事：

1. 检查工作区：有非本交付的未提交改动，直接从当前分支最新提交派生 `wt/<deliveryId>` 隔离推进，不问用户；主工作区的改动不 stash、不覆盖、不代为提交。判据见交付流「并行与提交」。
2. 用 TodoWrite 建阶段清单，按单元或波次跟踪。
3. 向用户预告要拍板的点：门控结论只有三种、部署前先确认、返工最多 3 轮、大批量有几个单元和几波。
4. 把 `$ARGUMENTS` 当自由文本读。缺关键项用 AskUserQuestion 问。
5. 交付卡只落 `.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`。
6. 收尾给下一步能直接粘贴的命令，并附一行理由。

门控结论只有三种：

- `PASS`：通过。
- `FAIL(原因)`：不通过，写明原因。
- `SKIP(原因)`：跳过，写明原因。跳过不等于通过。

## 步骤

1. 读任务，恢复状态。 产物是当前交付状态。完成标准：已完成单元的提交 sha 能从当前分支到达；状态不确定的单元已定成完成或返工。必读 [delivery-workspace.md](../skills/agile-delivery-flow/references/delivery-workspace.md)。
2. 读项目 rules。 拿到门控命令、契约和红线。缺项标待确认，不阻塞。
3. 判链路，拆单元。 完成标准：需求基线三态已判；大批量判据已过。读 [batch-splitting.md](../skills/agile-delivery-flow/references/batch-splitting.md)。
4. 做产品与设计。 产物是需规、PLAN、DESIGN、story 契约、feature 基线、flows。完成标准：product-reviewer 返回 PASS；PLAN 和 DESIGN 已写。读 [design.md](design.md)。
5. 过测试设计门。 产物是 `TEST-DESIGN.md`。完成标准：AC 覆盖零遗漏；每条结果锚点有断言。读 `autotest:test-design`。
6. 派开发。 产物是代码。完成标准：每个单元门控通过；任务书含 `# 技能加载`。读 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md)。
7. 评审。 产物是 verdict。完成标准：合规与质量两道门都 PASS；UI 视觉门 PASS。
8. 过门提交。 完成标准：门没过不提交；不 push。
9. 部署并验收。 产物是验收报告。完成标准：部署经用户确认；验收通过；接缝验证完成。读 [敏感单元自审](../skills/agile-delivery-flow/SKILL.md)。
10. 收尾。 产物是沉淀、清理、SUMMARY。完成标准：固定动作全做；没有的项写「无」。读 [delivery-summary.md](../skills/agile-delivery-flow/references/templates/delivery-summary.md)。
11. 汇总。 产物是交付报告。完成标准：事实重验过；下一步命令能直接粘贴。

### 状态恢复

1. 任务带 specId 时，到 `.claude/delivery/*/INTENT.md` 里找 `task:` 对得上的交付目录，读它的 `TASKS.md`。
2. 找不到时，用 Glob 列出 `.claude/delivery/*/TASKS.md`。
3. 有未完成单元时，跳过已完成的，从第一个未完成的接着做。不要重跑已过门的单元。
4. 核对已完成单元的提交 sha 能不能从当前分支到达。到不了的报缺口，不要写成已完成。
5. 状态标成 `wip(uncertain)` 的单元，先看 `git log` 和 `git status`，再定完成还是返工。
6. 项目上下文存在就读，缺失就跳过。

## 判链路

### 需求基线门

先判断有没有定稿需规。认这三种：

- 文件在 `docs/requirements/**/story-*.md`。
- frontmatter 的 `id` 对得上任务标识。
- 内容有用户故事、Given-When-Then AC、业务规则与字段约束表、非目标，并且过了 product-reviewer。

以下都不算定稿需规：`.claude/todo/**`、`TASKS.md`、interface-contract、设计稿、聊天里的需求、既有代码 diff。

判断结果有三种：

- 有基线：直接走技术链。
- 没有基线：先走产品链。主会话当 PO 调 product-manager 脑暴，汇总定稿，过 product-reviewer，落到 `docs/requirements/`，再走技术链。
- 没有业务行为的单点，比如纯工程、配置、设计工艺：只做单点自检，记 `SKIP(不触发: 纯工程/配置/设计工艺单点)`，范围先问用户确认。
- 判不了：停下问用户。

### 大批量判据

命中任一条就按大批量做：

- 有 3 个以上能独立交付的单元，比如多个 story、模块、接口或页面。
- 预估新增或改动 20 个以上文件。

按大批量做时：

1. 读 [batch-splitting.md](../skills/agile-delivery-flow/references/batch-splitting.md)。
2. 拆成细粒度单元，排优先级和依赖波次。
3. 每个单元过门后立即做最小提交，提交信息带 `Task: <deliveryId>`。

拆出的独立单元只要改动文件不重叠，就可以并行。并行不设额外门槛。

### 路由表

| 任务 | 怎么走 |
| --- | --- |
| 端到端全新交付 | 产品链，再走技术链的第 4 到第 9 步 |
| 已有定稿需规 | 技术链的第 4 到第 9 步 |
| 单点任务 | 只派一个角色，见下表 |
| 兜底调研、搜索、多步执行 | `agile-dev:general-agent` |

| 单点任务 | 派谁 |
| --- | --- |
| 评需规 | product-reviewer |
| 出线框 | uiux-designer |
| 评界面或 a11y | uiux-reviewer |
| 出方案 | architect |
| 看 diff | code-reviewer |
| 核实现是否符合 spec | spec-compliance-reviewer |
| 核覆盖率 | qa-designer |
| 写代码 | 对应栈的 developer |
| 安全编码或修漏洞 | security-developer |
| 部署 | devops-engineer，先确认 |
| 补测试 | auto-tester |
| 审 docs 知识文档 | docs-reviewer |
| 调研、搜索、多步执行 | general-agent，最后兜底 |

写代码按栈派：Java 用 `java-developer`，Python 用 `python-developer`，Go 用 `go-developer`，React 用 `react-developer`，Vue 用 `vue-developer`。

单点任务的补门规则：

- 改业务逻辑时，developer 之后接 spec-compliance-reviewer 和 code-reviewer 两道自检。
- 纯工程或配置单点，只接 code-reviewer 一道，不派合规门。
- 单点升格：触达敏感八类、跨多个文件或模块、改公共契约时，改走技术链全门控。

## 产品与设计

- 端到端交付时，主会话当 PO 调 product-manager 脑暴，汇总定稿，再过 product-reviewer。
- 已有需求直跳时，按 [design.md](design.md) 的流程做。
- 技术方案要产四样：story 契约、交付设计 `DESIGN.md`、feature 基线、flows 设计稿。
  - story 契约写范围边界、结果锚点、技术决策 D 表、技术债索引、验收锚点。禁写实现叙事。
  - 交付设计写核心链路、复杂链路图或状态表、分层落位、组件与接口、Props、文件落位、API 与数据模型、性能目标与热点路径。实现后以代码、DDL、OpenAPI 为准。
  - feature 基线只在同一个 feature 有两个以上 story 共享非平凡设计时才产。
  - flows 设计稿写域级关键链路，落 `docs/flows/`。
- 结果锚点写四样：产物与消费方、证据类型、关联 AC 或 R、可破坏点。没有消费方的展示链写「无结果锚点」。
- 主会话必写 `PLAN.md` 和 `DESIGN.md`，两个文件不重复。
  - `PLAN.md` 写单元拆分、顺序、文件范围、验收标准、风险。小交付写 3 到 5 行。
- verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`，agent 产出和测试结果落 `attachments/`。

## 测试设计门

触达以下任一情况时，先调 qa-designer 产 `TEST-DESIGN.md`，不落码：

- UI、E2E、BDD。
- 有交互、状态或表单字段。

执行规则：

1. 把 `TEST-DESIGN.md` 落到 `.claude/delivery/<id>/TEST-DESIGN.md`。
2. 主会话跑 `nexusops-autotest ac` 核 AC 覆盖，再按六节结构核。
3. story 契约里每条结果锚点都要映射到证据断言和断言层。没有映射就不进编码。
4. 不可验 AC 或未定义交互态，退回需求侧补，不带病进编码。
5. 纯后端 API 或 UNIT 类 story 不前置测试设计，记「不触发：覆盖率反推」。
6. UI story 同批要求 `ui-states.json` 已产，并通过 `ui:ui-states` 校验。缺失或失败不进编码。

## 派开发与并行波次

1. architect 划完单元后，用 Grep 或 CRG 核每个单元改哪些文件，做写集相交分析。
2. 有两个以上独立单元，且改动文件不重叠，就排依赖波次，用 worktree 并行。
3. 先行波放契约、数据模型、共享基建、feature 共享基线。这些串行先做，先提交成基线。
4. 同一波的 developer 用 Agent 原生的 `isolation: "worktree"`，从基线提交起，只在自家分支提交。提交信息带 `Unit: <单元号>`。同一波最多 3 个。
5. 评审和测试设计是只读角色，可以和开发同波并行。
6. 构建门在各工作树里串行跑。按依赖顺序 rebase 重放后，用 `git merge --ff-only` 合入，禁 merge 提交。
7. `TASKS.md` 和主分支提交只由主会话写。
8. rebase 冲突喂回原单元的 developer。命中这三条护栏就停下问用户：共享契约冲突、敏感八类冲突、2 轮没解决。
9. 任务书按 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md) 填。
   - `# 技能加载` 填栈、节点、核心必载 skill、强制触发项。
   - `# 交付卡` 填当前卡路径。
   - `# 期望产出` 填设计草稿 `design/`、证据 `attachments/`、TEST-DESIGN 卡根。
   - 并行单元额外加「完工自审」和「worktree 纪律」两节。

## 评审与门控

- product-reviewer 返回 FAIL：不进下一棒。最多 2 轮，仍 FAIL 就停下问用户。
- 测试设计没处置不可验 AC 或未定义交互态：不进 developer。
- spec-compliance-reviewer 返回 FAIL：返工重审。
- code-reviewer 返回 block：返工重审。
- 重审：只核上轮问题和新增 diff。3 轮仍不过就停下问用户。
- 验收：不通过不交付。
- 变异门：业务规则、字段约束、状态机、金额权限触发时才跑。有 survived 或 error 没处置就不交付。
- 敏感八类：每道门 PASS 后，由同一个审查者再确认一次。结论变了就作废返工。`TASKS.md` 记 `self-audit: confirmed` 或 `self-audit: changed`。
- 测试作用域：默认只跑受影响集。只有交付基线、公共契约、影响面不可判、CI 时才跑全量。返工只重跑失败和受影响的用例。

补充规则：

- 门控三态和 SKIP 的三档定义见 `agile-dev:agile-delivery-flow` 的「门控三态」条。所有 SKIP 都要在汇总里列出来。
- 敏感八类清单见 `agile-dev:agile-delivery-flow` 的「敏感单元二次确认自审」触发节。
- 合规门按单元判，不按整个交付判。
  - 改了用户能观察到的行为，或命中敏感八类的单元，必须过合规门。用户能观察到的行为指接口契约、数据语义、权限、实体生命周期、页面流程。
  - 行为没变的单元，比如重构、迁移、纯工程、配置，记 `SKIP(不触发: 行为不变)`，并写一句为什么算行为不变。

### UI 视觉门

1. 先做环境预检：端口能访问、登录态就绪、截图工具可用、渲染的是本单元改动后的代码。任一不过先修环境，修不了就停下报缺项。
2. 跑机器门：`pnpm tokens:check` 零漂移，设计红线 lint 通过。不过先返工。
3. 再做视觉评审：调 `agile-dev:uiux-reviewer` 的视觉模式，用 playwright-cli 或 chrome-devtools 截图。
   - 截图工具没装时，人工核对过的记 `SKIP(替代补验: 人工核对)`，没核对的记 `SKIP(未验: 截图工具未装)`。
   - 按 `ui:ui-design` 的 P0 七条和 `ui-states.json` 逐状态、逐流转审计。P0 命中或缺状态就 FAIL。
4. 最后核还原度：基准是 `design-tokens.json` 和 `DESIGN.md`。高、中级问题喂回 developer 返工。

### 变异门执行

```bash
nexusops-autotest ac-mutation --examples tests/mutation/examples/<specId>.json --runner "<test-design 的 runner>" --implementation-path "tests/mutation/**" --work-dir .claude/delivery/<id>/attachments/mutation
```

- 有 survived：回 developer 或 auto-tester 补断言、改表驱动，只重跑受影响的变异。
- 有 error：修 runner 或环境。修不了记 `SKIP(未验: 原因)`，不算 PASS。
- 等价变异留证据后可以豁免。

## 提交与部署

- 每个单元或每批过门后，由主会话 `git commit`。门没过不提交，不攒大提交。
- 不 push。要不要 push 由用户决定。并行单元的本地提交能通过共享对象库互相看到，合入用 rebase 加 fast-forward。
- 提交信息带 `Task: <deliveryId>`。并行单元再带 `Unit: <单元号>`。
- 部署或发布前先出方案：部署什么、去哪个环境、影响面、怎么回滚。用户确认后才调 devops-engineer。没确认就跳过部署，汇总里标 pending。

## 验收

- 多单元或跨棒交付时，主会话亲自跑接缝验证：每条「A 单元产出被 B 单元消费」的路径，都用真实用户操作跑通。UI 类还要刷新和整页冷启动。单单元交付记「不涉及」。
- 验收报告分开报两个数：变异覆盖率和变异检出率。两个数不合并，也不互相替代。等价变异留证据。
- feature 触达 UI 或 E2E 时，聚合业务链路覆盖矩阵，落到 feature 基线的 `_baseline.md`。每个 story 一行，逐行写机检结论。
- 用户明说要补全测试时，接补测棒：由 auto-tester 一体补测单元、接口、UI、BDD e2e。
- 验收发现设计外的新缺口，交用户决定：回设计补条目，还是直接补测。不要静默略过。
- 设计条目没落码或断言不到位，喂回对应 developer 返工。

## 收尾

- 学习沉淀：加载 `harness:harness-self-improving`，汇总各角色的学习事件候选，加上主会话自己的第一手观察。按五类事件和重复操作判定。有就落到既有载体，没有就记「本轮无沉淀项」。
- 知识库审查：本轮 `docs/` 有改动，或声明了沉淀项，就派 `agile-dev:docs-reviewer`。block 修复后重审。没有就记「无知识库审查项」。
- 退役仪式：
  - 台账对账：已拍板的补结论，没定的出 backlog。
  - flows 设计稿校准，契约和取舍理由蒸馏。
  - 知识库正向对账：domain、flows、services、architecture、decisions、sop、troubleshooting、debt 逐项写「已落」或「无 + 原因」。
  - 测试设计退役：manual 和 n-a 归 story AC。残余缺口入 `docs/debt/`，覆盖率入 `.autotest-loop/summary.json`。`TEST-DESIGN.md` 不搬 docs。
  - story 契约保鲜：只留范围边界、结果锚点、D 表、技术债索引、验收锚点。实现叙事退到交付设计。
  - feature 基线瘦身：字段级契约换指针，迁移保真清单回归通过就删。长期只留决策表、覆盖矩阵、文案表。
- 现场清理：清点 worktree 和临时分支。已经合回主分支、或者确认可以清理，并且没有未提交改动的，移除。其余等用户决定。没有就记「无清理项」。
- 文档结构过门：有 `docs/` 时跑 `nexusops-knowledge docs check`，ERROR 必须为零。
- 完成判据：以上固定动作全做。没有的项也要写「无」。

## 汇总

按 [delivery-summary.md](../skills/agile-delivery-flow/references/templates/delivery-summary.md) 写 `SUMMARY.md`。

### 事实重验

落笔前逐项重验：

- 提交哈希用 `git log` 或 `git cat-file -e` 确认能从当前分支到达。
- 落盘路径存在。
- 版本和计数与命令输出一致。
- verdict 与 `TASKS.md`、报告一致。

确认不了的删掉该项，不写「应该」「大概」。

### 汇报

- 先说结论，再给证据，再列没做或跳过的项与原因，最后列需要用户拍板的事。
- 用户能看到的文字不出现内部代号。评审结论翻成结果语言：可以合并、先修完再合并、现在不能合并。
- 按棒次给每一步结果和产物路径。
- 汇总沉淀结果、现场清理、退役仪式、大批量进度。已完成单元带提交 sha。
- 带性能目标的 story 列「待专项验证」，指向 spec 的性能节，不标成已验收。
- 决策与风险报三个数：自主决定 N 项、待你确认 M 项、遗留风险 K 项。台账在 `DECISIONS.md`。
- 有未验证的降级交付时，单列「降级交付待确认」，停下问用户。

### 续接

- 大批量续接时提示：「下个会话用 `/agile-dev:director 继续 <taskId>`，先读 `TASKS.md`」。不承诺 `--resume`。
- 有待确认项时明确说「停在这里等你拍板」，不说已交付。

### 回写工作空间

- `SUMMARY.md` 写结果、提交、门禁、测试、偏离。
- 有剩余项才建 `.claude/delivery/<id>/TODO.md`。同一动作只写一处，不建根 `TODO.md`。
- `INTENT.status` 改成 `done` 或 `blocked`。过程文件永久保留。

### SUMMARY 防偷渡

- 按 `delivery-workspace.md` 的「SUMMARY 不偷渡」写。
- 写成后交 `code-reviewer` 独立对账：结论和证据对不对得上、测试计数和结果文件对不对得上、diff 和 PLAN 范围对不对得上。
- 没证据、范围外改动没列、缺 PLAN，`INTENT.status` 就不能标 done。

## 决策与风险

每次 Agent 返回，先过三道校验：

1. 自洽校验：结论和报告明细矛盾，或并行单元缺「完工自审」，判契约违约，退回重报。
2. 契约校验：必备项是结论或改动清单、证据、待确认点与置信度、规范自查。缺项先请同一个角色补一次。补完仍缺，缺结论或证据就退回重报，缺规范自查就记 `unverified`。
3. 人工介入校验：验收口径、范围边界、不可逆操作、敏感路径拿不准，就停下问人。

处置规则：

- 子代理只报待确认点和遗留风险，每条写问题、为什么需要决策、建议（含推荐）、回退。决策由主会话做，要可见可追溯。
- 能自主决定的，直接定，记一行到 `DECISIONS.md`。
- 需要用户拍板的，一次汇总问清。敏感或不可逆项必须问。
- 技术债：有 `docs/debt/` 时跑 `nexusops-knowledge docs new debt --slug <kebab> --domain <域>`。没有台账就只记 `DECISIONS.md`。允许欠债，不允许无账。
- 有未解决且必须用户拍板的事项，不宣称交付。汇总单列「待你确认」，写清为什么必须你定。

## 模板与参考

- INTENT 模板：[intent.md](../skills/agile-delivery-flow/references/templates/intent.md)
- 决策条目模板：[decisions.md](../skills/agile-delivery-flow/references/templates/decisions.md)
- 测试作用域：[affected-test-scope.md](../skills/agile-delivery-flow/references/affected-test-scope.md)
- 中断交接：`/guardian:handoff`
