---
description: "对项目的 AI 协作 harness 做优化：盘点上下文资产、逐面质量审查，产分级优化方案，确认后落地；挂载插件只标改进候选。当用户要优化项目的 skill、command、agent、rules、AGENTS.md、memory、docs，或盘点挂载插件、做 harness 整体体检时使用"
argument-hint: "<优化范围，如：只优化 skills；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, TodoWrite, AskUserQuestion
---

# /ainmm:harness-optimize —— 项目 harness 优化

> Windows 提示：文中 `python3` 命令按 `python3 → python → py` 择一执行；解释器先用 `command -v` + `--version` 探测，跳过 WindowsApps 商店 stub。

项目 harness 的优化入口。harness 指项目里一切影响 AI 协作的资产：常驻上下文（AGENTS.md / rules / memory）、按需组件（skills / commands / agents）、知识文档、hooks 与设置、MCP 与观测集成；项目自己的 skill / command / agent 是其中一部分。本命令把全部资产盘一遍、审一遍，给分级优化方案，用户确认后落地。效果判定只用成本、使用证据与静态审查，不跑两臂对照。

方法论加载 `ainmm:project-harness`（MANDATORY）：审查口径、门禁与组件规范以该 skill 为准，本命令只做执行编排。

建议先跑 `/ainmm:harness-update` 清掉机械漂移，再跑本命令评质量。

进度跟踪：开工先用 TodoWrite 按各阶段建任务清单，进入置 in_progress，完成置 completed。

交互约定：开跑先预告人工决策点（优化范围、哪些建议要落地）；重操作先报量级（要读的文件量与报告规模）；收尾必给「下一步精确命令」（可直接粘贴 + 一行理由）。

报告目录：开工先建 `.claude/reports/ainmm/harness-optimize/<YYYYMMDD-HHmmss>/`；同时确保 `.claude/reports/.gitignore` 存在（内容 `*` 与 `!.gitignore`），项目根 `.gitignore` 未排除 `.claude/reports/` 时补一行。子代理只写该目录，项目文件由主会话落地。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- 范围：用户点名面就只做该面（如「只优化 skills」「只看 rules」）；没说按全量。
- 只看报告：用户说「只看报告 / 先不改」时只出方案不落地；没说按默认（出方案后确认落地）。
- 汇总既有结果：用户说「看上次结果」时只读 `.claude/reports/ainmm/harness-optimize/` 最近一次报告，直接进入输出，不重跑阶段。
- 范围说不清 → AskUserQuestion 问一次（单次最多 4 题，超了分多次问）。

## 不做（转交）

- 纯机械漂移（索引缺失、链接失效、路径过时）→ `/ainmm:harness-update`。
- 知识库生命周期治理 → `/ainmm:knowledge-curate`。
- 单篇知识文档建设与整理 → `/ainmm:knowledge-organize`。
- 知识库六维体检 → `/ainmm:knowledge-audit`。

## 前置检查（缺失如实报，不静默降级）

1. 项目存在 harness 资产（发现式，以项目现状为准）：AGENTS.md / CLAUDE.md / `.claude/rules` / `.claude/skills` / `.claude/commands` / `.claude/agents` / `docs/` / `.claude/settings.json` 任一存在。全无 → 如实报「无 harness 可优化」，建议 `/ainmm:project-new`。
2. 探测 `nexusops-insight` 与 `nexusops-knowledge`；缺失时对应确定性检查标「CLI 未装」，静态审查照做。
3. 探测全局观测台账 `~/.nexusops/observation/events.log`；没有 → 使用维度标「无数据」。
4. 报规模预期：要扫的资产文件数、文档数与报告规模；用户可缩小范围。

## 门控与失败

- 阶段一返回 `BLOCKED`：停下报告缺什么，不进入后续阶段。
- 单个审查员返回 `BLOCKED`：该方向标「未验」，主会话用其余报告出方案，不硬凑。
- 三个审查员都 `BLOCKED`：停下报告缺什么，不出方案。
- 同一阶段重派上限 1 次；仍失败就停下问用户，不无限重试。
- 停下问人的条件：删除、合并、rules 语义修改、范围变化、报告目录不可写。

## 阶段一 · 盘点（派 harness-scanner）

- 派 `ainmm:harness-scanner`，给项目根、范围与报告目录。它产资产清单：常驻面（AGENTS.md / CLAUDE.md / rules / MEMORY.md 与 `.claude/memory`）/ 条件面 / 按需面（skills、commands、agents）/ 文档面 / 集成面，附字节、行数、description 长度、挂载插件与观测使用证据。
- 同时把确定性检查落盘：`nexusops-insight harness --format json` 写 `insight.json`，`nexusops-knowledge docs check -f json` 写 `docs-check.json`；CLI 缺失时标「CLI 未装」并用 `wc` 补成本。
- 报告落 `<报告目录>/scan.md`，两份 JSON 与报告同目录。
- 完成判据：存在的面全部入清单，成本榜、使用证据与两份 JSON 有出处。

## 阶段二 · 分方向审查（派三个审查员）

- 派 `ainmm:harness-context-auditor`：审常驻上下文与配置面：AGENTS.md / CLAUDE.md / rules / memory / hooks / settings 的重复、陈旧、路径噪音、墓碑句与链接可达。给项目根、范围、报告目录、`scan.md` 与 `insight.json` 路径。
- 派 `ainmm:harness-knowledge-auditor`：审知识面：docs 的结构、入链可达、孤儿文档、死链、文头三键、墓碑句、保鲜与需求 / spec 重复。给项目根、范围、报告目录、`scan.md`、`docs-check.json` 与 `insight.json` 路径。
- 派 `ainmm:harness-component-auditor`：审项目组件面：`.claude/skills` / `.claude/commands` / `.claude/agents` 的静态质量、职责边界、引用接线与重复，标出与挂载插件能力重叠的候选。给项目根、范围、报告目录、`scan.md` 与 `insight.json` 路径。
- 三个审查员先读确定性 JSON 的 findings，再用 `file:line` 证据复核；JSON 缺失时纯人工审并标「无确定性底稿」。
- 单个方向资产多时按 scope 分批派同一个 agent（如组件面按 skills / commands / agents 分三批），报告加批次后缀，主会话按方向合并。
- 报告落 `audit-context.md` / `audit-knowledge.md` / `audit-component.md`。默认串行避免并发子代理触发限流；需要缩短时长时可并行。
- 完成判据：每个方向都有「查过 / 命中」结论与 `file:line` 证据；scope 外的方向写「不在本次范围」，不报假阳性。

## 阶段三 · 汇合方案（主会话执行）

- 主会话读 `scan.md`、`audit-context.md`、`audit-knowledge.md`、`audit-component.md`，汇合成分级优化方案：保留 / 修 / 精简 / 合并 / 下线 / 新增。每条给资产路径、证据、预期收益、风险与精确改动点。
- 某个方向 `BLOCKED` 时，用其余报告出方案，缺的方向标「未验」，不硬凑。
- 方案落 `plan.md`。
- 完成判据：每条建议有证据与动作；证据不足的项标「证据不足」，不硬凑结论。

## 阶段四 · 确认与落地（主会话执行）

- 先给用户人话摘要：哪些保留、哪些要改、哪些建议下线，最该先做什么。
- AskUserQuestion 逐项确认（单次 ≤4 题，超了分批）；删除、合并与 rules 语义修改逐项拍板。
- 用户确认后主会话按方案落地：逐文件 Read 后 Edit，一次只改一类，禁脚本批量替换；改完重跑对应检查。
- 不改源码；不删第三方 docs；不改插件缓存，插件侧问题只记改进候选。
- 完成判据：确认项全部落地，或明确记录未做原因。

## 输出

报告第一句给结论（方案已出 / 已落地 N 项 / 还有待确认），随后给：

- 资产盘点与成本摘要。
- 分级方案与落地结果。
- 未确认项与风险。
- **下一步精确命令**（可直接粘贴 + 一行理由）：机械漂移走 `/ainmm:harness-update`，复评走 `/ainmm:harness-optimize`，插件侧改进候选交对应插件仓。

## 红线

- 不手算指标：成本与使用次数只出自 CLI 与台账；CLI 缺失用 `wc` 时标明口径。
- 处置提议-确认：语义修改、删除、合并与 rules 变更逐项拍板，不自动改。
- 不伪造：扫描失败、CLI 缺失、无数据如实标注；样本不足不下结论。
- 子代理只读项目文件：scanner / context-auditor / knowledge-auditor / component-auditor 只写报告；方案汇合与项目落地由主会话执行。
- 报告落 `.claude/reports/ainmm/harness-optimize/<YYYYMMDD-HHmmss>/`；开工前按报告目录节确保 `.gitignore` 就位。
- 用户可见文本说人话：第一句结论，内部指标名只留在证据表。
