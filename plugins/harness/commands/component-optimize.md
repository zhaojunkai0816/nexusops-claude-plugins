---
description: "项目组件与知识资产深度优化（手动触发）：审 skill、command、agent、rules、hooks、docs 的设计、内容、冗余、文风、过时、自动化缺口与触发链路，产出可执行优化方案。当用户要「优化项目组件、skill 质量体检、command 设计审查、agent 分工优化、规则冗余治理、文风优化、内容过时治理、自动化缺口、触发失效、知识库优化」时使用。"
argument-hint: "<项目根或插件目录 + 优化范围，如：全量 / 只优化 skills / 只优化重构流程 / 只优化知识库；可省略>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, Skill, TodoWrite, AskUserQuestion
---

# /harness:component-optimize —— 组件与知识资产深度优化

一条命令完成审查与优化：command 承载协议，复用现有审查 agent；审完出方案，逐项确认后落地并复评。全量 harness 结构、上下文、memory、settings 与插件优化走 `/harness:harness-optimize`。

## 一、开工

- 用 TodoWrite 建八阶段：开工、范围、取证、深审、汇合、审批、优化、复评。进入置 in_progress，完成置 completed。
- 用 Skill 工具加载 `writing-style:operational-writing`，作为表达面审查、汇合与审批的判据；加载不到返回 `BLOCKED(方法论未加载)`，不凭记忆审。
- 报告目录缺省 `.claude/reports/harness/component-optimize/<YYYYMMDD-HHmmss>/`，先建目录。
- 确保 `.claude/reports/.gitignore` 存在，内容为 `*` 与 `!.gitignore`；项目根 `.gitignore` 未排除 `.claude/reports/` 时补一行。
- 记录 `git status --porcelain` 到 `baseline.txt`，作为只读门比较基线。
- 开跑先预告决策点：审查范围、是否分批、报告路径、后续哪些改动要逐项拍板。
- `$ARGUMENTS` 当自由文本理解；缺项目根或插件目录时用 AskUserQuestion 问一次，仍缺返回 `BLOCKED(缺项目根)`。

## 二、范围锁定

- 识别输入形态：
  - 项目面：项目根含 `.claude/`，按 `.claude/skills`、`.claude/commands`、`.claude/agents`、`.claude/rules`、`.claude/settings.json`、`AGENTS.md`、`docs/` 盘点。
  - 插件面：目录含 `.claude-plugin/plugin.json`，按 `skills/`、`commands/`、`agents/`、`hooks/`、`references/`、`README.md` 盘点。
- 列 in/out 资产清单，每条带路径；共享资产（如跨流程 rules、公共 reference）逐条裁定是否入范围。
- 识别重编排链：三阶段以上、两个以上角色、三道以上门，或存在跨阶段产物依赖。命中即必须跑组件与编排面。
- 用 AskUserQuestion 确认范围；确认后写 `scope_lock: true`。范围外发现只进 `out_of_scope_candidates`，不生成 `audit-*` 文件。
- 产物：`scope.md`、`chain.json`。`chain.json` 至少含节点、边、契约、阶段、角色、门。

## 三、取证与机检

- 项目面派 `harness:scanner`，按六项交接：目标、输入、输出契约、完成判据、停止条件、允许范围。产物为 `scan.md`、`insight.json`、`docs-check.json`、`xref.json`。
- 插件面由主会话直接盘点；`architecture-scan.py` 与 `check.py` 仍可跑，scanner 的 `.claude/` 面不适用。
- 主会话生成 `machine.json`：

```bash
python3 <check.py 路径> <在范围目标> --json > <报告目录>/machine.json
```

- 主会话生成观测证据：`nexusops-observability report --project <项目根>` 写 `observation.md`；事件台账路径写进报告。
- 跑 `nexusops-insight harness --root <项目根> --format json`，先枚举真实规则 ID，再回填冗余与自动化面；不按记忆写规则名。
- 缺 CLI 或脚本时逐项标 `SKIP(未验: 原因)`，不伪造结果。

## 四、分面深审

每个在范围内的面派一个 owner，按六项交接：目标、输入路径、输出契约、完成判据、停止条件、允许改动范围。agent 只读，只写自己的报告文件。

| 面 | owner | 输入 | 输出 | 停止条件 |
| --- | --- | --- | --- | --- |
| 上下文/rules/hooks | `harness:context-auditor` | 项目根、`scan.md`、`insight.json`、`xref.json` | `audit-context.md` | 无资产 → `SKIP(该面不存在)` |
| 知识 | `harness:knowledge-auditor` | `docs-check.json`、`insight.json`、docs 清单 | `audit-knowledge.md` | 无 docs → `SKIP(无知识库)` |
| 组件与编排 | `harness:component-reviewer` | 组件清单、`scan.md`、机检结果 | `audit-component-<type>.md`、编排图 | 目标不存在 → `BLOCKED` |
| 表达与链接 | `writing-style:document-editor`（review） | 组件与文档清单、`repo-link-direction` 环清单 | `audit-expression.md` | 方法论未加载 → `BLOCKED` |
| 重复冗余 | 主会话 | 各面报告、`insight.json`、`xref.json`、在范围全文 | `audit-redundancy.md` | 缺证据 → `UNVERIFIED` |
| 自动化缺口 | 主会话 + `context-auditor` | hooks/settings/scripts/CI、rules 清单 | `audit-automation.md` | 无规则/无 hook → `SKIP` |
| 触发与生效 | `harness:trigger-reviewer` | descriptions、调用链、观测台账、过程产物 | `audit-trigger.md` | 无证据 → `UNVERIFIED` |
| 上下文成本 | `harness:scanner` | 资产清单、`insight.json` | `scan.md` 成本节 | 无 CLI → `SKIP(未验)` |

- 组件与编排面：项目/插件模式必须产出编排图（节点、边、契约、职责、孤儿、重复、循环派发、fan-out 汇合）。缺图或图无边契约，整体判 `FAIL(编排图未完成)`。
- 表达与链接面：派 `writing-style:document-editor`（预载 `writing-style:operational-writing`）用 `review` 模式；范围含组件正文、references、commands、agents、rules、docs、README、hook 消息与错误提示。机检 WARN 只作线索，语义按 `writing-style:operational-writing` 逐条取证；该 agent 不可用时主会话用 Skill 工具加载同一 skill 再审，仍拿不到标 `BLOCKED(方法论未加载)`。
- 知识面：结构、文头、链接、墓碑、保鲜以 `docs-check.json` 与 `docs drift` 为准；只补语义内容，不重判 CLI 已判项。生命周期动作只进候选，不在本命令直接做。
- 深度门：每个 in-scope 面必须有结论与 `file:line` 证据，或显式「该面不存在」/`BLOCKED`；静默跳过即 `FAIL(面未审)`。

### 冗余矩阵

对重编排链至少覆盖：阶段定义、调度、收尾、对账清单、门判据、retro 清单、单元粒度、证明协议、ID 规则、状态、阈值、description 复述。通用面另补：路径/落点、命令/CLI、输出 schema、状态码、写权限、完成判据、版本/发布。

| 事实族 | 正典候选 | 位置 1 | 位置 2 | relation | canonical_status | projection_declared | sync_status | 动作 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

- `relation`：duplicate / conflict / drift / projection / index / example / different-content。
- `canonical_status`：正典位置 / 无正典需新建 / 不确定。
- `projection_declared`：yes / no / N/A；未声明的跨域副本不得豁免。
- `sync_status`：in-sync / drifted / unknown。
- pointer 只给路径或名称；full-copy 语义完整、可独立执行；projection 仅在声明时成立；example 必须引用正典。
- 「未发现 / 未查(原因) / 该面不存在」三态分开。

### 自动化缺口

- 规则来源：`.claude/rules/*.md`、command 完成判据、skill 阻断项、流程阶段规则；每条给稳定 ID（文件 + 行 + 短名）。
- 先验证现有拦截是否生效：`git config core.hooksPath`、hooks.json 是否加载、CI 是否启用、`scripts/` 入口是否存在。
- 确定性三档：可直接脚本化 / 需解析结构化 / 语义不可机械化。只有可直接脚本化才建议 hook ERROR。
- 「该拦却没拦」用反例 fixture 取证：每条规则造一个违规样例，跑现有 hook/脚本/CI，不命中才记缺口。
- 建议 hook 写：事件与 matcher、测试用例、失败静默、回滚、初始级别、误报风险；语义判断不写成 hook。

### 触发与生效

不跑 `claude` 触发评测，也不调用 `scripts/skill-trigger-eval.py`。`trigger-reviewer` 按三层取证：

1. 词法门：description 只写触发；否定边界、归属路由、步骤字样、长度 1024。触发短语与关键词计数没有脚本时标 `UNVERIFIED`。
2. 调用链：skill 用 `skill-vocab-check.py` 与 `scan.py --section xref`；command/agent 用 `xref.py`；隐藏 skill 孤岛用 `repo-skill-wiring-orphan`。
3. 过程证据：观测台账、事件日志、`.claude/logs`、`.claude/reports`、handoff、交付产物；分母少于 20 会话标「样本不足」。

固定 `UNVERIFIED`：真实触发命中/漏触发、过度触发、跨平台预载、hook 运行时行为、skill 实际价值。

### 时效性

- 证据：退役契约登记、当前资产清单、`xref.json` 死引用、`repo-stale-policy` / `repo-component-reference-target` 输出、代码/配置反证。
- 只有满足其一才记时效问题：已登记退役；引用目标在当前清单不存在；现行代码/配置有直接反证并引用原文。否则标 `UNVERIFIED`。
- ADR、变更记录、迁移说明与演进状态段默认豁免。

### 上下文成本

- 采用 `carrier-placement/references/loading-domains.md` 六层：常驻、入口、激活、派发、事件、按需；与 `project-harness-architecture` 五层给映射。
- 成本优先 `/context` 或观测报告；无实测时 token 填 `null`，用行数/字节排序并标「估算」。
- 预算引用 `audit-dimensions.md`：AGENTS 100–200 行、rules ≤150 行、skill 正文 ≤500 行、command 约 150 行、description 1–1024 字符。

## 五、汇合与方案

- 按「资产路径 + 行号 + 维度」去重；同一事实只留一个 owner，其他面引用 `canonical_finding_id`。
- 矛盾标 `CONFLICT`，读原文裁决；裁决不了标 `UNVERIFIED`。
- 严重度由主会话定，面报告只作输入；组件面保留 scorecard，不取均值。
- 汇成 `fix_plan`，按组给：上下文、知识、组件、表达、冗余、自动化、触发、时效、成本。每条给文件、动作、收益、风险、验证命令、依赖与 `status`。
- 落 `summary.md` 与 `report.json`；schema 校验通过才进审批。

## 六、审批

- 用 AskUserQuestion 分批确认，单次不超过 4 题；删除、合并、改名、搬层、拆分、跨文件迁移、rules 语义修改、hook 行为修改逐项拍板。
- 用户说「只看方案」时停在审批门，不请求动刀授权。
- 每条决议写 `approval_log.md`：`item_id / decision(do|defer|reject) / note / timestamp`。

## 七、优化

- 只改已批准项；逐文件 Read 后 Edit，禁脚本批量替换。
- 结构、契约与内容取舍派 `component-authoring:designer`；纯文体与链接派 `writing-style:document-editor`（edit 模式）；主会话负责范围、确认与验收。
- 删除、合并、改名由主会话发起并逐项确认；不可逆删除先问人。
- 改完跑对应机检；记录 `git diff --name-only`，必须落在批准文件集内，超出即 `FAIL(改动了未批准文件)`。
- 失败用 `git restore` 回到阶段 0 基线；保留现场时先停手报告。
- 产物：`apply.md`，固定字段 `status / approved_ids / changed_files / checks / rollback`。

## 八、复评

- 必须新派 agent，不复用基线会话，不传自评与手术说明。
- 同一口径复跑：`check.py`、相关 CLI、相关面审查；对比等级、分项、返工项与结构指标。
- 返工上限两轮；超限停下问人，不无限追分。
- 产物：`recheck.md`，固定字段 `status / baseline_report / recheck_findings / residual / unverified`。

## 九、收尾

- 写报告前用 Skill 工具加载 `writing-style:user-facing-writing`，报告按它写。第一句给结论：优化了哪些、还剩哪些、哪些未验。
- 给报告路径与下一步精确命令：全量结构/上下文/memory/settings 优化走 `/harness:harness-optimize`。
- 只写报告目录与已批准改动，不改范围外资产，不改插件缓存。

## 报告 schema

落点：`.claude/reports/harness/component-optimize/<YYYYMMDD-HHmmss>/`

必产：`summary.md`、`report.json`、`scope.md`、`chain.json`、`baseline.txt`、`scan.md`、`insight.json`、`docs-check.json`、`xref.json`、`machine.json`、`observation.md`、`audit-context.md`、`audit-knowledge.md`、`audit-component-<type>.md`、`audit-expression.md`、`audit-redundancy.md`、`audit-automation.md`、`audit-trigger.md`、`approval_log.md`、`apply.md`、`recheck.md`。

`report.json` 顶层：

```text
audit_id / project_root / generated_at / mode / scope
scope.in_scope / scope.out_of_scope / scope.shared / scope.scope_lock / scope.chain
status: PASS | FAIL(原因) | BLOCKED(原因) | SKIP(原因)
inputs: scan / insight / docs_check / xref / machine / observation
summary: verdict / top_risks(≤5，带 file:line) / counts(P0-P3) / faces
findings: id / face / methodology / severity / asset / locations[] / symptom / evidence / impact / recommendation / confidence / status
faces:
  context / knowledge / component / expression / redundancy / automation / trigger / context_cost
fix_plan: group / items[{id, priority, action, files, benefit, risk, verification, depends_on, status}]
approval_log / unverified / next_steps
```

- `faces.redundancy.matrix` 含 relation、canonical_status、projection_declared、sync_status。
- `faces.trigger.statuses` 含 sample_size、coverage_caveats、unverified_reason。
- `context_cost.items` 含 token_source（measured/estimated/null）。
- `conflicts[]` 与 `merged_findings[]` 记录跨面去重。
- `fix_plan.items[].status` 为 pending / approved / applied / skipped。

## 门控与失败

- 状态词统一 `PASS`、`FAIL(原因)`、`BLOCKED(原因)`、`SKIP(原因)`；`REVISE` 映射为 `FAIL(需返工)`。
- 范围门、只读门、深度门、重编排门、审批门、落地门、复评门在阶段表与正文中逐条执行。
- 单面失败标未验，其余继续；全部失败停下报告缺什么。
- 同一面重派上限 1 次；手术返工上限 2 轮；超限停下问人。
- 停下问人的条件：范围变化、删除/合并/改名/搬层/拆分、rules 语义修改、hook 行为修改、报告目录不可写、需要执行生产 hook。
