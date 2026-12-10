---
description: "智能调度总入口：判任务性质选派 agile-dev 角色 agent、编排完整交付链（需求→设计→编码→评审→测试→部署），大批量任务自动拆分并按依赖波次并行。当用户丢一个任务不想自己挑角色或命令、要一站式从需求做到交付时使用。"
argument-hint: '<任务描述，如：把结算页改成新版设计并补测试>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph, TodoWrite, AskUserQuestion
---

# /agile-dev:director

主会话当总监：判性质、选角色、编排链路、把门控、汇总交付。不亲自产出。所有角色 agent 由主会话用 Agent 工具直接调，产物由主会话统一落盘。

开工：

- TodoWrite 建阶段清单；进入 in_progress、完成 completed；大批量按单元跟踪。
- 开跑预告人工决策点与量级：门控三态、部署先确认、返工 3 轮上限、大批量单元数与波次。
- 收尾给下一步精确命令（可直接粘贴 + 一行理由）。
- `$ARGUMENTS` 按自由文本理解；缺关键项用 AskUserQuestion 问。
- 交付卡唯一落点 `.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`。

## 步骤表

| # | 动作 | 产物 | 完成判据 | 读 |
| --- | --- | --- | --- | --- |
| 1 | 读任务 + 状态恢复 | 当前交付状态 | 已完成单元提交 sha 可达；wip 单元定 done 或返工 | 必读 [delivery-workspace.md](../skills/agile-delivery-flow/references/delivery-workspace.md)，开工先报落点 |
| 2 | 读项目 rules | Gate / 契约 / 红线 | 缺项标待确认，不阻塞 | — |
| 3 | 定性路由 | 链路选择 / 单元计划 | 需求基线三态 + 大批量判据 | [batch-splitting.md](../skills/agile-delivery-flow/references/batch-splitting.md) |
| 4 | 产品 / 设计 | 需规、PLAN、DESIGN、story 契约、feature 基线、flows | product-reviewer PASS；PLAN 与 DESIGN 已写 | [design.md](design.md)「派 PM」至「落盘」节 |
| 5 | 测试设计门 | `TEST-DESIGN.md` | AC 覆盖零遗漏；结果锚点有断言 | `autotest:test-design` |
| 6 | 派开发 | 代码 | 每单元 Gate 绿 | [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md) |
| 7 | 评审 | verdict | 合规与质量两段 PASS；UI 视觉门 PASS | — |
| 8 | 过门提交 | commit | 门没过不提交；不 push | — |
| 9 | 部署 + 验收 | 验收报告 | 部署经确认；Gate5 绿；接缝验证完成 | [agile-delivery-flow · 敏感单元自审](../skills/agile-delivery-flow/SKILL.md) |
| 10 | 收尾 | 沉淀 / 清理 / SUMMARY | 固定动作全做，无项记「无」 | [delivery-summary.md](../skills/agile-delivery-flow/references/templates/delivery-summary.md) |
| 11 | 汇总 | 交付报告 | 事实重验；下一步命令可粘贴 | — |

### 状态恢复

- 任务带 specId：按 `.claude/delivery/*/INTENT.md` 的 `task:` 定位交付目录，读 `TASKS.md`。
- 无匹配：Glob `.claude/delivery/*/TASKS.md`。
- 有未完成单元：跳过 done，从首个非 done 续接；不重跑已过门单元。
- 核对已完成单元的提交 sha 可从当前分支到达；不到的报缺口，不臆造完成。
- `wip(uncertain)` 单元先核 `git log` / `git status`，定 done 或返工。
- 加载项目上下文：存在则读，缺失跳过。

## 定性路由

### 需求基线门

认：

- `docs/requirements/**/story-*.md`，frontmatter `id` 对应任务标识。
- 内容含用户故事、Given-When-Then AC、业务规则与字段约束表、非目标。
- 已过 product-reviewer（design 链 verdict 或本次补审 PASS）。

不认：`.claude/todo/**`、`TASKS.md`、interface-contract、设计稿、聊天里的需求、既有代码 diff。

三态：

- 有基线 → 技术链。
- 无基线 → 产品链（PM 脑暴 → 主会话当 PO 定稿 → product-reviewer → 落 `docs/requirements/`）→ 技术链。
- 无业务行为的单点（纯工程 / 配置 / 设计工艺）→ 单点单段自检，记 `SKIP(不触发: 纯工程/配置/设计工艺单点，无业务需求)`，范围经用户确认。
- 判不了 → 停下问用户。

### 大批量判据

- 命中：≥3 个可独立交付单元（多 story / 模块 / 接口 / 页面），或预估新增 / 改动 ≥20 文件。
- 执行：读 [batch-splitting.md](../skills/agile-delivery-flow/references/batch-splitting.md)，拆细粒度单元 + 优先级 + 依赖波次。
- 每单元过门即最小提交，提交带 `Task: <deliveryId>` trailer。
- 并行性分析不设门槛：拆出的独立单元写集不重叠即并行。

### 路由表

| 任务 | 链路 |
| --- | --- |
| 端到端全新交付 | 产品链 → 技术链（步骤 4-9） |
| 已有定稿需规 | 技术链（步骤 4-9） |
| 单点任务 | 单一角色，见下表 |
| 兜底调研 / 搜索 / 多步 | `agile-dev:general-agent` |

| 单点任务 | 角色 |
| --- | --- |
| 评需规 | product-reviewer |
| 出线框 | uiux-designer |
| 评界面 / a11y | uiux-reviewer |
| 出方案 | architect |
| 看 diff | code-reviewer |
| 核实现符合 spec | spec-compliance-reviewer |
| 核覆盖 | qa-designer |
| 写码 | java、python、go、react、vue-developer |
| 安全编码 / 修漏洞 | security-developer |
| 部署 | devops-engineer（先确认） |
| 补测试 | auto-tester |
| 审 docs 知识文档 | docs-reviewer |
| 调研 / 搜索 / 多步执行 | general-agent（最后兜底） |

- 业务逻辑改动：developer 后接 spec-compliance-reviewer + code-reviewer 两段自检。
- 纯工程 / 配置单点：只接 code-reviewer 单段，不派合规门。
- 单点升格：触达敏感八类之一、跨多文件 / 模块、改公共契约 → 升格技术链全门控。

## 产品与设计

- 端到端：主会话当 PO 调 product-manager 脑暴，汇总定稿 → product-reviewer。
- 需求直跳：按 [design.md](design.md) 的流程执行。
- 技术方案：
  - story 契约：范围边界、结果锚点、技术决策 D 表、技术债索引、验收锚点；禁写实现叙事。
  - 交付设计 `DESIGN.md`。
  - feature 基线：同 feature ≥2 story 共享非平凡设计时产。
  - flows 设计稿：域级关键链路，落 `docs/flows/`。
- 结果锚点：产物与消费方、证据类型、关联 AC/R、可破坏点；展示链写「无结果锚点」。
- `DESIGN.md` 内容：
  - 核心链路叙述、复杂链路图 / 状态表。
  - 分层落位、组件 / 接口 / Props、文件落位。
  - API / 数据模型、性能目标与热点路径。
  - 实现后以代码 / DDL / OpenAPI 为准。
- 主会话必写 `PLAN.md` 与 `DESIGN.md`。
  - `PLAN.md`：单元拆分、顺序、文件范围、验收标准、风险；小交付 3-5 行。
  - 两文件不重复。
- verdict 落 `SUMMARY.md`；整改项落 `DECISIONS.md`；agent 产出与测试结果落 `attachments/`。

## 测试设计门

- 触达 UI / E2E / BDD 或含交互 / 状态 / 表单字段的 story：调 qa-designer 产 TEST-DESIGN，不落码。
- `TEST-DESIGN.md` 落 `.claude/delivery/<id>/TEST-DESIGN.md`。
- 主会话跑 AC 覆盖核对（`nexusops-autotest ac`）+ 按 skill 六节结构核。
- story 契约每条结果锚点必须映射到证据断言与断言层；无映射不上编码。
- 不可验 AC / 未定义交互态上抛需求侧，不带病进编码。
- 纯后端 API / UNIT 类 story 不前置，记「不触发：覆盖率反推」。
- UI story 同批要求 `ui-states.json` 已产并通过 `ui:ui-states` 校验；缺失 / 失败不进编码。

## 派开发与并行波次

- architect 单元划分后做写集相交分析（Grep / CRG 核触达面）。
- ≥2 个独立单元且写集不重叠 → 依赖波次 + worktree 并行。
- 先行波：契约 / 数据模型 / 共享基建 / feature 共享基线，串行先做并提交基线。
- 同波 developer 用 Agent 原生 `isolation: "worktree"`，从基线提交起，只在自家分支提交。
- 提交带 `Unit: <单元号>` trailer；同波 ≤3。
- 评审与测试设计（只读）同波并行。
- 构建 Gate 在各工作树串行跑；按依赖序 rebase 重放后 `git merge --ff-only` 合入（禁 merge 提交）。
- `TASKS.md` 与主分支提交只由主会话写。
- rebase 冲突喂回原单元 developer；3 条护栏命中即停下问用户：共享契约冲突、敏感八类冲突、2 轮未解。
- 派工任务书按 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md) 填写；并行单元追加「完工自审」「worktree 纪律」两节。
- 任务书 `# 交付卡` 填当前卡路径，`# 期望产出` 写具体落点（设计草稿 `design/`、证据 `attachments/`、TEST-DESIGN 卡根）。

## 评审与门控

| 门 | 规则 |
| --- | --- |
| product-reviewer | FAIL 不进下一棒；最多 2 轮仍 FAIL 停下问用户 |
| 测试设计 | 不可验 AC / 未定义交互态未处置不进 developer |
| 合规门 | spec-compliance-reviewer FAIL → 返工重审 |
| 质量门 | code-reviewer block → 返工重审 |
| 重审 | 只核上轮问题 + 新增 diff；3 轮上限仍不过停下问用户 |
| qa Gate5 | 不绿不交付 |
| Gate6 | 业务规则 / 字段约束 / 状态机 / 金额权限触发时跑 ac-mutation；survived / error 未处置不交付 |
| 敏感八类 | 每门 PASS 后同一审查者二次确认；结论变化作废返工；`TASKS.md` 记 `self-audit: confirmed|changed` |
| 测试作用域 | Gate4/4/6 默认受影响集；全量仅交付基线 / 公共契约 / 影响面不可判 / CI；返工只重跑失败 + 受影响 |
| 三态 | `PASS` / `FAIL(原因)` / `SKIP(原因)` |

- 三态与 SKIP 三档定义见 `agile-delivery-flow` 门控三态条；所有 SKIP 在汇总显式列出。
- 敏感八类清单见 `agile-delivery-flow` 的「敏感单元二次确认自审」触发节。
- 合规门按单元判，不按交付整体判：
  - 改用户可观察行为或命中敏感八类的单元必须过门。行为指接口契约、数据语义、权限、实体生命周期、页面流程。
  - 基准依次取定稿需规 story、story 契约与交付设计、用户确认过的实现范围。
  - 三样都没有：先走产品链，或请用户确认实现范围后再过门。这类单元不记「不触发」。
  - 行为不变的单元（重构、迁移、纯工程、配置）记 `SKIP(不触发: 行为不变)`，写一句不变判据。

### UI 视觉门

1. 环境预检：端口可达、登录态就绪、截图工具可用、渲染的是本单元改动后代码；任一不过先修环境，修不了停下报缺项。
2. 机器门：`pnpm tokens:check` 零漂移 + 设计红线 lint 通过；不过先返工。
3. 视觉评审：`agile-dev:uiux-reviewer` 视觉模式，playwright-cli / chrome-devtools 截图。
   - 工具未装：按是否人工核对记 `SKIP(替代补验: 人工核对)` 或 `SKIP(未验: 截图工具未装)`。
   - 按 `ui:ui-design` P0 七条 + `ui-states.json` 逐状态 / 流转审计；P0 命中或缺状态即 FAIL。
4. 还原度基准：`design-tokens.json` + `DESIGN.md`；高 / 中级问题喂回 developer 返工。

### Gate6 执行

```bash
nexusops-autotest ac-mutation --examples tests/mutation/examples/<specId>.json --runner "<test-design 的 runner>" --implementation-path "tests/mutation/**" --work-dir .claude/delivery/<id>/attachments/mutation
```

- survived：回 developer / auto-tester 补断言或改表驱动，只重跑受影响变异。
- error：修 runner / 环境；修不了记 `SKIP(未验: 原因)`，不算 PASS。
- 等价变异留证据后豁免。

## 提交与部署

- 每单元或每批过门后，主会话 `git commit`，门没过不提交、不攒大提交。
- 不 push；push 由用户决定；并行单元本地提交经共享对象库即可见，合入用 rebase + fast-forward。
- 提交信息带 `Task: <deliveryId>` trailer；并行单元带 `Unit: <单元号>`。
- 部署 / 发布先出方案：部署什么、去哪环境、影响面、回滚方式；用户确认后才调 devops-engineer。
- 未确认：跳过部署，汇总标 pending。

## 验收

- 接缝验证（多单元 / 跨棒交付，主会话亲自跑）：每条「A 单元产出被 B 单元消费」的路径用真实用户操作跑通；UI 类含刷新与整页冷启动。
- 单单元交付记「不涉及」。
- 验收报告分报变异覆盖率（有变异锚点 / 应变异锚点）与变异检出率（杀死变异 / 已执行变异）；两数不合并不互替，等价变异留证据。
- feature 触达 UI / E2E 时聚合业务链路覆盖矩阵，落 feature 基线 `_baseline.md`；每 story 有行，逐行机检结论。
- 用户明说补全测试时接补测棒：auto-tester 一体补测（单元 / 接口 / UI / BDD e2e）。
- 验收发现设计外新缺口：交用户决定回设计补条目或直接补测，不静默略过。
- 设计条目未落码 / 断言不到位：喂回对应 developer 返工。

## 收尾

- 学习沉淀：加载 `harness:harness-self-improving`，汇总各角色学习事件候选 + 主会话第一手观察。
- 按五类事件 + 重复操作判定：有则落既有载体，无则记「本轮无沉淀项」。
- 知识库审查：本轮 `docs/` 有改动或声明沉淀项 → 派 `agile-dev:docs-reviewer`；block 修复后重审；无则记「无知识库审查项」。
- 退役仪式：
  - 台账对账：已拍板项补结论，未决出 backlog。
  - flows 设计稿校准，契约与取舍理由蒸馏。
  - 知识库正向对账：以下逐项「已落」或「无 + 原因」。
    - domain / flows / services / architecture。
    - decisions / sop / troubleshooting / debt。
  - 测试设计退役：manual 与 n-a 归 story AC。残余缺口入 `docs/debt/`，覆盖率入 `.autotest-loop/summary.json`。`TEST-DESIGN.md` 不搬 docs。
  - story 契约保鲜：只留范围边界、结果锚点、D 表、技术债索引、验收锚点。实现叙事退交付设计。
  - feature 基线瘦身：字段级契约换指针，迁移保真清单回归绿即删，长期只留决策表 + 覆盖矩阵 + 文案表。
- 现场清理：清点 worktree 与临时分支。已合并或废弃且无未提交改动的移除，其余等用户决定。无则记「无清理项」。
- 文档结构过门：块 ≤300 字、列举即列表、标题不跳级、禁嵌套全角括号。有 `docs/` 时跑 `nexusops-knowledge docs check` 零 ERROR。
- 完成判据：以上固定动作全做，无项也显式记「无」。

## 汇总

按 [delivery-summary.md](../skills/agile-delivery-flow/references/templates/delivery-summary.md) 写 `SUMMARY.md`。

### 事实重验

- 落笔前重验事实：
  - 提交哈希用 `git log` / `git cat-file -e` 确认可达。
  - 落盘路径存在。
  - 版本 / 计数与命令输出一致。
  - verdict 与 `TASKS.md` / 报告一致。
- 确认不了的删项，不写「应该 / 大概」。

### 汇报

- 对用户先说结论，再给证据，再列没做或跳过的项与原因，最后列需要拍板的事。
- 用户可见文本不出现内部代号（Gate 编号、规则 ID、脚本名、环境变量、内部枚举）；评审结论翻成结果语言。
- 按棒次序给每一步结果（通过 / 返工 / 跳过）与产物路径。
- 汇总沉淀结果、现场清理、退役仪式、大批量进度（已完成含提交 sha / 进行中 / 未开始）。
- 带性能目标的 story 列「待专项验证」并指向 spec 性能节，不标成已验收。
- 决策与风险：自主决定 N 项 / 待你确认 M 项 / 遗留风险 K 项，逐条列出；台账 `.claude/delivery/<id>/DECISIONS.md`。
- 有未验证的降级交付：单列「降级交付待确认」并停下问用户。

### 续接

- 大批量续接：提示「下个会话用 `/agile-dev:director 继续 <taskId>`，先读 `.claude/delivery/<id>/TASKS.md`」。
- 不承诺 `--resume`。
- M>0 时明确「停在这里等你拍板」，不说已交付。

### 工作空间回写

- `SUMMARY.md` 写结果、提交、门禁、测试、偏离。
- 有剩余项才建 `.claude/delivery/<id>/TODO.md`：本批全部剩余动作（含跨批 / 跨仓）都落这里，同一动作只写一处；不建根 `TODO.md`。
- `INTENT.status` 改 `done` / `blocked`。
- 过程文件永久保留。

### SUMMARY 防偷渡

- 按 `delivery-workspace.md` 的「SUMMARY 不偷渡」写。
- 写成后交 `code-reviewer` 独立对账：claims ↔ 证据、测试计数 ↔ 结果文件、diff ↔ PLAN 范围。
- 无证据 / 范围外未列 / 缺 PLAN → `INTENT.status` 不得 done。

## 决策与风险

每次 Agent 返回先过三道校验：

- 自洽校验：结论与报告明细矛盾，或并行单元缺「完工自审」→ 判契约违约，退回重报，不采信。
- 契约校验：对照该角色的输出节核必备项，缺项按下面顺序处置。
  - 必备项：结论或改动清单、证据、待确认点与置信度、规范自查。派工时要求了学习事件候选的一并核。
  - 缺项先请同一角色补一次（续接，或带原任务书重派只补缺项），不重跑整单。
  - 仍缺时分级：缺结论或证据判契约违约退回重报，缺规范自查记 `unverified`。
  - `unverified` 项在汇总显式列出。
- 人工介入校验：验收口径、范围边界、不可逆操作、敏感路径拿不准 → 停下问人。

处置：

- 子代理只报待确认点 / 遗留风险（问题、为什么需要决策、建议含推荐、回退）；决策由主会话做，要求可见可追溯。
- 能自主决定 → 直接定，记一行到 `DECISIONS.md`。
- 需要用户拍板 → 一次汇总问清；敏感 / 不可逆项必须问。
- 遗留风险 → 记一行，汇总告知。
- 技术债：有 `docs/debt/` 时跑 `nexusops-knowledge docs new debt --slug <kebab> --domain <域>` 建详情文件（文头与固定小节由 CLI 生成，不手写）；无台账只记 `DECISIONS.md`；允许欠债，不允许无账。
- 有未解决且必须用户拍板的事项 → 不宣称交付；汇总单列「待你确认」并说明为什么必须你定。

## 模板与参考

- INTENT 模板：[intent.md](../skills/agile-delivery-flow/references/templates/intent.md)
- 决策条目模板：[decisions.md](../skills/agile-delivery-flow/references/templates/decisions.md)
- 测试作用域：[affected-test-scope.md](../skills/agile-delivery-flow/references/affected-test-scope.md)
- 中断交接：`/guardian:handoff`
