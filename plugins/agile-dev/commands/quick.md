---
description: 轻量直做入口（手动触发）。主会话不派角色 agent，自己按「架构 → 实现 → 测试」三节点直线执行小改动：每节点用 Skill 工具加载对应栈方法论 skill，架构节点只出 3–5 行轻量方案不产 spec，实现节点主会话直接改码并逐批跑 Gate1-3；收尾做文档同步 / 决策与风险 / 知识沉淀 / 现场清理固定步骤，派 code-reviewer 独立审查（触达文档时并派 docs-reviewer）后最小提交。当改动不大（约 ≤10 文件、单栈、不新增接口契约/表结构）、只想在主会话直接做完、不需要需求设计链时使用。不要用于：需求设计定稿（用 /agile-dev:design）、大批量/多模块/新接口契约/DB 迁移任务（用 /agile-dev:director）、纯代码审查（直接 @agile-dev:code-reviewer）。
argument-hint: '<要改什么，如：给订单列表加导出按钮>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph, TodoWrite, AskUserQuestion
---

# /agile-dev:quick —— 轻量直做（主会话亲自执行）

你是执行者，不是调度者。小改动不走角色 agent 流水线，你按「**架构 → 实现 → 测试**」三节点直线做完：每节点显式加载对应栈 skill，自己出方案、自己改码、自己跑 Gate，收尾派一次独立审查。

## 不跑产品链

不调度 product-manager / product-reviewer，不产需规，不跑 spec-compliance-reviewer 合规门（无 spec 可对照）。

## 交付流纪律

工作空间与状态文件、测试作用域、上下文预算按 `agile-dev:agile-delivery-flow` 执行——命中对应阶段读其 references，不一上来全读。

## 进度跟踪

开工先用 TodoWrite 按三节点 + 收尾建任务清单——进入某节点置 in_progress、完成即置 completed，让用户全程看得到进度。

## 交互约定

中途只在方向分歧或高风险项停下问，其余自主推进；收尾必给「下一步精确命令」（完成给交付说明，命中升级判据给 `/agile-dev:director` 转链命令，可直接粘贴 + 一行理由）。

## 适用判据（起跑先判）

走本链：

- 改动约 ≤10 个文件、单栈（或前后端各一处小改）、需求已明确
- 不新增接口契约、不改表结构/迁移

不走本链，停下建议换入口（不硬跑）：

- ≥3 个可独立交付单元或预估 ≥20 文件、多模块、大面积改动 → `/agile-dev:director`
- 新增接口契约、DB 迁移、跨服务契约变更 → `/agile-dev:director`
- 需求模糊、要先定需求 → `/agile-dev:design`
- 拿不准 → 问用户或按 director 走（宁可升级，不偷工）

## 1. 摸现状

- 加载项目上下文（存在则读、缺失跳过）。
- repo_root 速查看项目 `.claude/code-review-graph.yaml`（`repo_root`/`repos` 字段，仓外参考仓看 `project.local.yaml` 的 KEY）。缺项如实标「项目未 init，建议 /project:new」、不凭记忆、不阻塞。
- Bash 跑 `git status` + `git diff --stat` + `git log --oneline -5`，确认工作区现状，避免覆盖未提交改动。
- 栈判定（项目根特征）后加载 `agile-dev:stack-loading-map`，拿本栈的节点加载表。
- 结构性问题（实现在哪/谁调用/影响面）先用 CRG 图谱：ToolSearch 载入工具、显式传 `repo_root`；仅调用报错才回退 Grep 并注明原因。

## 2. 架构节点（轻量，不产 spec）

- 已有定稿 spec / 需求文档 → Read 按它；没有 → 用 CRG 影响面 + 项目现有代码约定推方案。
- 按加载表加载本栈架构节点 skill（如 `java:ddd-code-style`、`react:react-coding-method`）。
- 产出 **3–5 行方案**，会话内给用户：改动文件/模块｜接口契约变化（有/无）｜数据模型变化（有/无）｜风险与待确认点。方案明确即继续实现，不额外等确认；出现方向性分歧或高风险项才停下问。
- 只有涉接口契约或 DB 变更才落 `.claude/specs/<slug>/PLAN.md`；其余不落盘。
- 方案阶段发现命中「新增契约 / 迁移 / 多模块」→ 停，建议 `/agile-dev:director`。

## 3. 实现节点

- 按加载表加载本栈**核心必载** skill；未加载不开始写码。按需 skill 命中触发才加载，不一次性全载。
- 分批编码：核心逻辑/修 bug 按 `tdd:tdd-method` test-first（红-绿-重构）；样式/胶水/CRUD 可 code-first 事后补测试。
- 主会话直接用 Edit/Write 改码。
- 每批跑 Gate：
  - Gate1 编译/lint —— 命令取项目 `verification-gates.md`；缺失时用栈 skill 给的默认命令。**只做增量编译/类型检查**，不在每批跑 `mvn verify` / `npm run build` / 全栈启动
  - Gate2 风险打分 —— 优先 CRG `detect_changes`；不可用则人工审 diff 并记 `SKIP(替代补验: 人工审 diff)`
  - Gate3 单测 —— **只跑受影响集**（改动对应测试 + 被改符号的调用方测试），全绿才算过；作用域判定与全量触发条件见 [../skills/agile-delivery-flow/references/affected-test-scope.md](../skills/agile-delivery-flow/references/affected-test-scope.md)。没触发条件不许跑全量
- **门控三态**：`PASS` / `FAIL(原因)` / `SKIP(原因)`——`SKIP(替代补验: 手段)` 已做等价检查、可继续但不算 PASS；`SKIP(未验: 原因)` 无替代、不提交，停下问用户；`SKIP(不适用: 原因)` 仅用于该门对本批改动本就不适用（纯文案/配置批次无单测意义），不算降级。所有 SKIP 汇总显式列出。
- 触达 UI 视觉/交互的批次，按 ui:ui-design 过 P0 七条并渲染真实页面检查；P0 零命中再进收尾审查，截图与未跑项记入交付说明。
- 触达 UI 交互状态（弹窗/提交/空态/权限/跳转）的改动，按 ui:ui-states 产状态清单并 `validate`，放 `.claude/specs/<slug>/ui-states.json`；纯样式/文案微调免。
- 踩坑对照 `known-bad-patterns.md`，命中即返工。
- 临时实现/兼容绕行允许，但**不允许无账**：现场留 `debt-<域>-<3位序号>: <维护成本>` 标记，项目有 `docs/debt/` 台账时按模板建详情文件（`debt-YYYYMMDD-<域>-<3位序号>-<slug>.md`，固定小节：成因与取舍 / 影响 / 偿还方案即建议/成功判据/回退/触发/承接 / 证据）+ README 索引行——只留一句话或一个编号的条目不收（格式见 `ainmm:ainmm-norms` 协作契约 §3.2）；无台账则在收尾审查报告列出，提示补建——不做「小改动」豁免。

## 4. 测试节点

- 按加载表加载本栈测试 skill，补足单测：新增/改动的核心逻辑必须有测试；纯文案/配置批次注明「该批无单测意义」。
- 触达 UI 交互面（表单/浮层/权限可见性/空加载错误态/导航回退）的改动，先按 `autotest:playwright-ui-autotest` 的 `ui-case-design.md` §二 枚举交互面再落码（清单在会话内给，不产设计文档）；纯展示/文案/样式微调免。
- 改接口 → `autotest:pytest-api-autotest`；改 UI → `autotest:playwright-ui-autotest`；跑**受影响用例**，不是项目全量回归：接口按受影响用例/marker，UI 按受影响 spec（`playwright test <spec>` / `--last-failed`）。
  - 全量只在交付基线/公共契约/影响面不可判时跑；作用域与命令见 [agile-delivery-flow · affected-test-scope](../skills/agile-delivery-flow/references/affected-test-scope.md)。
- Gate3 受影响集全绿才算过。
- 改动命中热点路径或存在性能目标时，在交付说明列出「待专项验证」项并指向 spec 性能节（无 spec 时写清目标 + 数据量/并发 + 场景）。
- **长日志与大量输出落盘引用**：测试/构建命令输出落 `.claude/logs/gate/`，只读失败行与末尾摘要，Gate 证据带日志路径；大文件按 `offset` / `limit` 分段读（口径见 [../skills/agile-delivery-flow/references/context-budget.md](../skills/agile-delivery-flow/references/context-budget.md)）。
- **UI 验证大结果落盘引用，不整段读入会话**：页面截图/DOM 快照/长日志存文件、会话只记结论与路径；同页多轮核对复用已有截图做对比，不反复重抓（反复抓取撑大上下文会挤占主任务进度，读不完还容易丢刚拿到的失败信息）。
- 不改测试熟练度之外的东西：测试只覆盖本次改动，不顺手重构无关代码。

## 5. 收尾（固定步骤，逐条做完才算交付）

> 中断例外：任务反复失败无进展、会话要断、guardian 失败循环提醒，或上下文水位到交接阈值——不硬凑交付，先按 [`plugins/guardian/references/handoff-template.md`](../../guardian/references/handoff-template.md) 写 `handoff-<slug>.md` 落 `.claude/handoff/`（「已排除的假设」「Do not」必填）再结束；guardian 水位硬门会在交接文件出现后放行，拉起后继按模板的拉起说明执行。

### 5.1 文档同步（硬约束）

- 改动使项目文档所述内容失效（接口契约 / 命令用法 / 配置项 / 架构约定 / README 使用说明）→ **同批更新对应文档**，文件引用用 markdown 相对链接（目标相对当前文档）；落点读项目根 `AGENTS.md`「目录结构」段「文档落点」约定，缺失时更新现有文档、不擅自新建目录。
- 更新/新建的文档过正文可读性标准：块 ≤300 字、列举即列表、标题不跳级、禁嵌套全角括号；有 `docs/` 时跑 `nexusops-rules docs check`。
- 需规 / story 与实现漂移属于需求变化，不在 quick 擅自改：如实列出并建议 `/agile-dev:director`；**不许只列漂移就交付**。
- 无文档触达 → 显式记「无文档同步项」，不静默跳过。

### 5.2 决策与风险

- 自主决定逐条记（结论 + 一句理由 + 回退）；需用户拍板的（敏感 / 不可逆 / 方向性）汇总单列「待你确认」，**M>0 不宣称交付**。
- 遗留风险逐条记（风险 + 影响 + 回退）；确认的技术债按第 3 节登记。

### 5.3 知识沉淀判断（固定步骤）

- 用 Skill 工具加载 `ainmm:ainmm-self-improving`（MANDATORY——不凭记忆），按五类学习事件 + 重复操作识别判定：有则落项目既有载体（项目 memory / known-bad-patterns / 带日期前缀的 `.claude/todo/<YYYYMMDD>-<slug>.md`），无则记「本轮无沉淀项」；skill 未装 / 加载被拒如实标待确认，不冒充已加载。
- 项目 `.claude/rules/collaboration-contract.md` 的 SOP ⑧ 有特化约定则从之（存在则读、缺失如实标「项目未 init，建议 /project:new」、不阻塞）。

### 5.4 现场清理

- 调试 / 试验废弃物（临时文件 / 开关 / 脚本）清点，列单征用户确认后清理；无废弃物显式记「无清理项」。
- git worktree / 临时分支清点（`git worktree list`）：已合并或废弃的，确认无未提交改动后 `git worktree remove`；有未提交改动的等用户决定，不代删。

## 5. 收尾（自检·审查·提交）

### 5.5 自检（逐条，任一不过即返工）

- 核心 skill 已实际加载，规范自查能指出出处（skill 名 + 条目）
- 每批 Gate 证据齐全且写明作用域（受影响集与命中原因；全量须写触发条件），跳过单测的批次记 `SKIP(不适用: 无单测意义)` 并注明理由，没有把 SKIP 当 PASS
- 未用无触发条件的全量构建/全量测试代替受影响集；返工只重跑失败 + 受影响用例
- known-bad-patterns 对应栈条目已对照
- 注释自包含，无轮次/拍板等过程痕迹
- 未偏离架构节点定的方案、未夹带方案外改动
- 文档同步已核对：改动触达的文档已更新，或已显式记「无文档同步项」
- 决策与风险、知识沉淀、现场清理已做，未做不算交付

### 5.6 独立审查

- 用 Agent 工具调 `agile-dev:code-reviewer`，传任务描述 + `git diff` + 改动清单 + 期望「分级结论（block / 建议 / nit）」；若建了交付卡，附 `SUMMARY.md` + 证据路径，要求按 `../skills/agile-delivery-flow/references/delivery-workspace.md`「SUMMARY 不偷渡」对账（claims ↔ 证据、测试计数 ↔ 结果文件、diff ↔ PLAN 范围）。除非用户明说「1–3 个文件的琐碎改动不用审」，否则默认派——这是本链唯一保留的独立会话门，用来对抗自查的确认偏差。
- code-reviewer 判 block → 返工，改完重跑 Gate 再送审；不提交。
- 本轮改动触达 `docs/` 时并派 `agile-dev:docs-reviewer`（可与 code-reviewer 同轮并行），传改动文档清单 + 本轮沉淀项；block 项返工后重审。无 `docs/` 改动不派，按 5.1 记「无文档同步项」。

### 5.7 提交与汇总

**对用户怎么说**：先说结论（做了什么、结果如何），再说可复核的证据（路径/命令），再列没做或跳过的项与原因，最后列需要你拍板的事。用户可见文本不出现内部代号（Gate 编号、规则 ID、脚本名、环境变量、内部枚举）。评审结论翻成结果语言（可以合并 / 先修完再合并 / 现在不能合并，通过 / 退回 / 待确认）。产物文件里可以保留。

- PASS → 主会话最小 `git commit`（**不 push**，conventional commits 中文，无 AI 署名；建卡时提交信息带 `Task: <deliveryId>` trailer）；确认提交真实落地（`git log -1` 可见）才算完成，未落地如实报失败，不记完成。
- **交付工作空间**：满足建卡门槛（改契约/表结构、跨模块、大批量等）时，按 `../skills/agile-delivery-flow/references/delivery-workspace.md` 找已有目录（复用并报一句当前状态）；无则建 `.claude/delivery/<YYYYMMDDHHmmss>-<slug>/` + `INTENT.md` + `PLAN.md`（3–5 行）。
  - 收尾写 `SUMMARY.md`；代码审查 verdict→`SUMMARY.md`、需整改项→`DECISIONS.md`、agent 产出/测试结果→`attachments/`。
  - 确保 `.gitignore` 有 `.claude/delivery/**/attachments/`（附件不入 git）；过程文件永久保留，不删除。
  - 未满足门槛时只写 ainmm 任务台账、不建目录；决策与风险记 `.claude/specs/DECISIONS.md` 并随交付汇总告知。
- **汇总前先重验事实**：提交哈希可达、改动路径存在、Gate 证据与实际输出一致、文档同步项与工作区一致；确认不了的删掉该项，不写「应该/大概」。
- **汇总交付**：改动清单（文件 + 摘要）｜各节点的验证结果（含测试范围与全量触发条件）｜**没做或跳过的**（每条写替代补验/未验/不适用 + 原因；无则「无」）｜文档同步结果（更新文件 / 「无文档同步项」）｜决策与风险（自主决定 N 项 / 待你确认 M 项 / 遗留风险 K 项）｜沉淀结果（落点 / 「本轮无沉淀项」）｜现场清理（清单 / 「无清理项」）｜审查结论｜待确认点。**有待确认项或存在未验证的降级交付时明确「停在这里等你拍板」**，不说已交付。

## 边界

- **不产需求/不跑产品链**：PM、product-reviewer、需规落盘都不做。
- **不派角色 agent 干活**：架构、编码、测试都由主会话完成；只派 `agile-dev:code-reviewer` 做独立审查。
- **不跑 devops 部署**：用户明确要求部署时，单独调 `@agile-dev:devops-engineer`（先出方案并确认）。
- **不跳门控、不攒大提交**：门不过不提交；不 `git push`。
- **不留下过期文档**：改动触达的文档同批更新（文档同步是收尾固定步骤），不许只列漂移。
- **不省收尾固定步骤**：文档同步 / 决策与风险 / 知识沉淀 / 现场清理缺一不算交付。
- **不超出轻量边界**：上下文吃紧（多 skill + 大 diff）或改动超判据 → 停下说明，建议转 `/agile-dev:director`。
- **引用项目内文件一律 markdown 相对链接**（写 plan / 汇总时；目标相对当前文档，文本保留项目根相对路径），禁绝对路径、禁行内代码包真实路径。

## 与其他入口分工

- `/agile-dev:design` —— 从需求想法产出定稿需规。
- `/agile-dev:director` —— 完整交付链（需规补审 → 架构 → 分批编码 → 两段式评审 → 部署 → QA → 收尾沉淀），大批量任务必经。
- `/agile-dev:quick` —— 小改动、主会话直做、不产文档。
