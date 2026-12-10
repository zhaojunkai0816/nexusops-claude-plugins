---
description: "轻量直做入口：小改动在主会话直接做完，不派角色 agent，逐批跑门控后最小提交。当改动约 ≤10 文件、单栈、不新增接口契约或表结构，且不想走需求设计链时使用。"
argument-hint: '<要改什么，如：给订单列表加导出按钮>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph, TodoWrite, AskUserQuestion
---

# /agile-dev:quick —— 轻量直做

小改动不走角色流水线。主会话自己按「架构 → 实现 → 测试」三节点做完：每个节点加载对应栈 skill，自己出方案、改代码、跑门控。收尾派一次独立审查。

## 什么改动走这条链

同时满足以下条件才走：

- 改动大约 10 个文件以内。
- 单栈，或前后端各一处小改。
- 需求已经明确。
- 不新增接口契约，不改表结构或迁移。

命中以下任一情况，停下换入口，不硬跑：

- 有 3 个以上能独立交付的单元，或预估改动 20 个文件以上、跨多个模块、大面积改动：转 `/agile-dev:director`。
- 要新增接口契约、DB 迁移、跨服务契约变更：转 `/agile-dev:director`。
- 需求模糊，要先定需求：转 `/agile-dev:design`。
- 拿不准：问用户，或按 director 走。宁可升级，不偷工。

## 开工先做

- 先用 Skill 工具加载 `agile-dev:agile-delivery-flow`。
- 不跑产品链：不调度 PM 和 product-reviewer，不产需规，不跑合规门。
- 工作空间、状态文件、测试作用域、上下文预算按 `agile-dev:agile-delivery-flow` 做。到哪个阶段读哪个 reference，不要一上来全读。
- 用 TodoWrite 按三节点加收尾建清单。进入某节点标 in_progress，完成标 completed。
- 中途只在方向有分歧或高风险项时停下问。收尾给下一步能直接粘贴的命令，附一行理由。

## 1. 摸现状

- 读项目上下文。缺失就跳过，标「项目未 init」，不阻塞。
- 跑 `git status`、`git diff --stat`、`git log --oneline -5`。确认工作区现状，避免覆盖未提交改动。
- 有非本任务的未提交改动：从当前分支最新提交派生 `wt/<slug>` 隔离直做，提交在 worktree 里；不 stash、不覆盖、不代为提交。判据见交付流「并行与提交」。
- 判断项目栈，然后读 [skill-loading-rules.md](../skills/agile-delivery-flow/references/skill-loading-rules.md)，拿本栈的必载清单。
- 结构性问题，比如实现在哪、谁调用、影响面多大，先用 CRG 图谱查。查法：先用 ToolSearch 载入工具，显式传 `repo_root`。只有调用报错才回退 Grep，并在产出里写原因。

## 2. 架构节点

这一节点只出轻量方案，不产正式 spec。

- 已有定稿需规、story 契约或交付设计，就直接读。没有就用 CRG 影响面加项目现有代码约定推方案。
- 按加载表加载本栈架构节点 skill。例如 `java:ddd-architecture` 或 `react:react-coding-style`。
- 在会话里给用户 3 到 5 行方案，写清：改哪些文件和模块、接口契约有没有变化、数据模型有没有变化、风险与待确认点。方案明确就继续实现，不额外等确认。
- 出现方向性分歧或高风险项才停下问。
- 只有涉及接口契约或 DB 变更，才建轻量交付卡，落 `INTENT.md` 和 `PLAN.md`。其余情况不落盘。
- 方案阶段发现要新增契约、做迁移或跨多个模块，停下，建议转 `/agile-dev:director`。

## 3. 实现节点

- 加载本栈的核心必载 skill。没加载不写代码。按需 skill 命中才加载，不要一次全载。
- 核心逻辑和修 bug 按 `tdd:tdd` 先写测试。样式、胶水、CRUD 可以先写实现，事后补测试。
- 每批跑门控：
  - 编译和 lint：命令取项目 `verification-gates.md`。项目没写就用栈 skill 给的默认命令。
  - 风险打分：优先用 CRG 的 `detect_changes`。不可用时人工审 diff，记 `SKIP(替代补验: 人工审 diff)`。
  - 单测：只跑受影响集，全绿才算过。
- 作用域判定和全量触发条件见 [affected-test-scope.md](../skills/agile-delivery-flow/references/affected-test-scope.md)。没写触发条件，不许跑全量。
- 门控三态和 SKIP 三档见 `agile-delivery-flow`。`SKIP` 不等于通过，不算已过门。所有 SKIP 在汇总里列出来。
- 触达 UI 视觉或交互的批次：
  - 按 `ui:ui-design` 过 P0 七条，并渲染真实页面检查。P0 零命中再进收尾审查。截图和未跑项写进交付说明。
  - 触达 UI 状态，比如弹窗、提交、空态、权限、跳转：按 `ui:ui-states` 产状态清单并跑 `validate`。纯样式或文案微调免。
- 踩坑对照 `known-bad-patterns`。命中就返工。
- 临时实现和兼容绕行可以做，但不允许无账。现场留 `debt-<域>-<3位序号>` 标记。
  - 项目有 `docs/debt/` 台账时，用 `nexusops-knowledge docs new debt` 建详情文件。文件头和小节由 CLI 生成，不手写。
  - 没有台账时，在审查报告里列出并提示补建。不要因为「改动小」就豁免。

## 4. 测试节点

- 加载本栈测试 skill，补足单测。新增或改动的核心逻辑必须有测试。纯文案或配置批次，写「该批无单测意义」。
- 触达 UI 交互面时，比如表单、浮层、权限可见性、空态加载错误态、导航回退：先枚举交互面再落码。
  - 枚举方法按 `autotest:pytest-autotest` 的 `case-design/ui.md`「交互面清单」节。
  - 清单在会话里给，不产设计文档。纯展示、文案、样式微调免。
- 改接口或改 UI 的测试，加载 `autotest:pytest-autotest`。
- 跑受影响用例，不跑全量回归。接口按受影响用例或 marker，UI 按受影响 spec。
- 受影响集全绿才算过。只有交付基线、公共契约、影响面不可判时才跑全量。
- 命中热点路径或有性能目标时，在交付说明里列「待专项验证」，并指向交付设计的性能节。
- 长日志和大量输出落盘再引用：
  - 测试和构建输出落 `.claude/logs/gate/`。只读失败行和末尾摘要，证据带日志路径。
  - 大文件按 `offset` 和 `limit` 分段读。
  - 截图、DOM 快照、长日志存文件，会话里只记结论和路径。
  - 同页多轮核对复用已有截图，不反复重抓。

## 5. 收尾

固定步骤，缺一条都不算交付。

中断例外：任务反复失败没进展、会话要断、guardian 提示失败循环，或上下文到了交接水位，就不硬凑交付。先运行 `/guardian:handoff` 写交接文件，落 `.claude/handoff/`。「已排除的假设」「Do not」必填。guardian 交接硬门在交接文件出现后放行。

### 5.1 同步文档

- 改动让项目文档失效时，比如接口、命令用法、配置项、架构约定、README 说明，同批更新对应文档。
- 文件引用用 markdown 相对链接。
- 落点读项目 `AGENTS.md` 的「文档落点」。缺失时更新现有文档，不擅自新建目录。
- 更新或新建的文档要过可读性：块不超过 300 字、列举用列表、标题不跳级、禁嵌套全角括号。
- 有 `docs/` 时跑 `nexusops-knowledge docs check`。
- 需规或 story 跟实现漂移，属于需求变化，不在 quick 里擅自改。如实列出，建议转 `/agile-dev:director`。不许只列漂移就交付。
- 没碰文档就写「无文档同步项」。

### 5.2 决策与风险

- 自主决定的事逐条记：结论、一句理由、回退。
- 需要用户拍板的事，比如敏感、不可逆、方向性的，汇总成「待你确认」。有待确认项就不宣称交付。
- 条目模板：[decisions.md](../skills/agile-delivery-flow/references/templates/decisions.md)。
- 遗留风险逐条记：风险、影响、回退。技术债按实现节点的规则登记。

### 5.3 沉淀知识

- 用 Skill 工具加载 `harness:harness-self-improving`。这一步是必须的，不凭记忆。
- 按五类学习事件和重复操作判定。
- 有沉淀项就落项目既有载体：memory、known-bad-patterns、或带日期前缀的 `.claude/todo/<YYYYMMDD>-<slug>.md`。
- 没有就记「本轮无沉淀项」。
- skill 没装或加载被拒，如实标待确认，不冒充已加载。
- 项目 `collaboration-contract.md` 有收尾回写的特化约定，就按它做。

### 5.4 清理现场

- 清点调试或试验留下的临时文件、开关、脚本。列单子让用户确认后清理。没有就写「无清理项」。
- 用 `git worktree list` 清点 worktree 和临时分支。已经合回主分支、或者确认可以清理，并且没有未提交改动的，确认后 `git worktree remove`。
- 有未提交改动的，等用户决定，不代删。

### 5.5 自检

逐条过，任一不过就返工。

- 核心 skill 已加载，规范自查能指出 skill 名和条目。
- 每批门控证据齐全，写明作用域和命中原因。跳过的批次写 `SKIP(不适用)` 和理由。没把 SKIP 当 PASS。
- 没拿无触发条件的全量构建或全量测试代替受影响集。返工只重跑失败和受影响用例。
- `known-bad-patterns` 对应栈条目已对照。
- 注释自包含，没有轮次、拍板这类过程痕迹。
- 没偏离架构节点定的方案，没夹带方案外改动。
- 文档同步、决策与风险、知识沉淀、现场清理都做了。

### 5.6 独立审查

- 用 Agent 工具调 `agile-dev:code-reviewer`。
- 传任务描述、`git diff`、改动清单。建了交付卡就附 `SUMMARY.md` 和证据路径。
- 结论口径用 code-reviewer 自己的契约，不另设分级。
- 对账按 `delivery-workspace.md` 的「SUMMARY 不偷渡」：结论和证据、测试计数和结果文件、diff 和 PLAN 范围，逐项对。
- 除非用户明说「1 到 3 个文件的琐碎改动不用审」，默认都要派。这是本链唯一的独立会话门。
- code-reviewer 判 block 就返工。改完重跑门控再送审。最多 3 轮仍 block，停下问用户，不提交。
- 返回先核必备项：结论、带证据的问题清单、规范自查。缺规范自查记 `unverified`，缺结论或证据退回重报。
- 本轮改了 `docs/`，就同时派 `agile-dev:docs-reviewer`。可以和 code-reviewer 并行。没改 docs 就记「无文档同步项」。

### 5.7 提交与汇总

- 审查 PASS 后，主会话做最小 `git commit`，不 push。提交信息用中文，按 conventional commits 写。
- 署名和会话 id 由宿主或提交钩子注入。不手写，也不剥除。
- 建了交付卡时，提交信息带 `Task: <deliveryId>`。
- 用 `git log -1` 确认提交真的落地，才算完成。没落地就如实报失败。
- 建卡门槛：改契约或表结构、跨模块、大批量等。满足时先找已有卡复用，没有就新建 `.claude/delivery/<id>/` 加 `INTENT.md` 和 `PLAN.md`（3 到 5 行）。
- 目录和建卡规则见 [delivery-workspace.md](../skills/agile-delivery-flow/references/delivery-workspace.md)。
- 收尾写 `SUMMARY.md`，模板在 delivery-summary.md。verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`，证据落 `attachments/`。
- `.gitignore` 要有 `.claude/delivery/**/attachments/`。过程文件永久保留，不删除。
- 汇总前重验事实：提交哈希能到达、路径存在、门控证据和实际输出一致、文档同步项和工作区一致。确认不了的删项。
- 汇总按顺序给：改动清单、各节点验证结果、文档同步结果、审查结论。
  - 验证结果要带测试范围和全量触发条件。
  - 没做或跳过的项，逐条写替代补验、未验或不适用，并写原因。没有就写「无」。
- 决策与风险报三个数：自主决定 N 项、待你确认 M 项、遗留风险 K 项。
- 有未确认项或未验证的降级交付，明确说「停在这里等你拍板」，不说已交付。

## 边界

- 不产需求，不跑产品链。不调度 PM 和 product-reviewer，不产需规。
- 不派角色 agent 干活。架构、编码、测试都由主会话做，只派 code-reviewer 独立审查。
- 不跑 devops 部署。用户明确要求部署时，单独调 `@agile-dev:devops-engineer`，先出方案并确认。
- 不跳门控，不攒大提交，不 `git push`。
- 不留过期文档。改动触达的文档同批更新，不许只列漂移。
- 不省收尾固定步骤。文档同步、决策与风险、知识沉淀、现场清理，缺一条都不算交付。
- 不超轻量边界。上下文吃紧或改动超过判据，就停下说明，建议转 `/agile-dev:director`。
- 引用项目内文件一律用 markdown 相对链接。禁绝对路径，禁用行内代码包真实路径。
