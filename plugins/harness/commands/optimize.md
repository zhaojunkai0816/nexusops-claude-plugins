---
description: "对项目的 AI 协作 harness 做优化：盘点上下文资产、逐面质量审查，产分级优化方案，确认后落地；挂载插件只标改进候选。当用户要优化项目的 skill、command、agent、rules、AGENTS.md、memory、docs，或盘点挂载插件、做 harness 整体体检时使用"
argument-hint: "<优化范围，如：只优化 skills；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, Skill, TodoWrite, AskUserQuestion
---

# /harness:optimize —— 项目 harness 优化

> Windows 提示：文中 `python3` 命令按 `python3 → python → py` 择一执行；解释器先用 `command -v` + `--version` 探测，跳过 WindowsApps 商店 stub。

## 一、开工

- 审查口径、门禁与组件规范以 `harness:project-harness` 为准（MANDATORY），本命令只做执行编排；开工先加载它。
- 用 TodoWrite 按阶段建清单：preflight → scan → audit → synthesize → confirm → apply，进入置 in_progress、完成置 completed。
- 开跑先预告决策点：优化范围、哪些建议要落地、删除与合并及 rules 语义修改逐项拍板；重操作先报量级（要读的文件量与报告规模）。
- 理解 `$ARGUMENTS`：点名面就只做该面（如「只优化 skills」），没说按全量；说「只看报告 / 先不改」只出方案不落地；说「看上次结果」读 `.claude/reports/harness/optimize/` 最近一次报告直接出结论，不重跑阶段；范围说不清用 AskUserQuestion 问一次（单次最多 4 题，超了分批）。
- 报告目录：先建 `.claude/reports/harness/optimize/<YYYYMMDD-HHmmss>/`；确保 `.claude/reports/.gitignore` 存在（内容 `*` 与 `!.gitignore`），项目根 `.gitignore` 未排除 `.claude/reports/` 时补一行。子代理只写该目录，项目文件由主会话落地。
- 建议先跑 `/harness:update` 清掉机械漂移，再跑本命令评质量。
- 效果判定只用成本、使用证据与静态审查，不跑两臂对照。
- 只处理质量优化：纯机械漂移走 `/harness:update`，知识库整理、体检与生命周期分别走 `/harness:knowledge-organize`、`/harness:knowledge-audit`、`/harness:knowledge-curate`。

## 二、前置检查（缺失如实报，不静默降级）

- 发现式确认 harness 存在：AGENTS.md、CLAUDE.md、`.claude/rules`、`.claude/skills`、`.claude/commands`、`.claude/agents`、`docs/`、`.claude/settings.json` 任一即可。全无则回报「无 harness 可优化」，建议 `/harness:new-project`。
- 探测 `nexusops-insight` 与 `nexusops-knowledge`；缺失时对应确定性检查标「CLI 未装」，静态审查照做。
- 探测全局观测台账 `~/.nexusops/observation/events.log`，没有则使用维度标「无数据」。
- 报规模预期：要扫的资产文件数与文档数、报告规模，用户可缩小范围。

## 三、门控与失败

每个阶段收口按三态处理：通过则进入下一阶段，失败走返工，未验如实标注。

- 阶段一失败：停下报告缺什么，不进入后续阶段。
- 单个审查员失败或未验：该方向标「未验」，主会话用其余报告出方案，不硬凑。
- 三个审查员都失败：停下报告缺什么，不出方案。
- 同一阶段重派上限 1 次，仍失败就停下问用户，不无限重试。
- 停下问人的条件：删除、合并、rules 语义修改、范围变化、报告目录不可写。

## 四、阶段一 · 盘点（派 `harness:scanner`）

- 派 `harness:scanner`，给项目根、范围与报告目录。它产资产清单：常驻面（AGENTS.md、CLAUDE.md、rules、MEMORY.md 与 `.claude/memory`）、条件面、按需面（skills、commands、agents）、文档面、集成面，附字节、行数、description 长度、挂载插件与观测使用证据。
- 确定性检查由 scanner 跑并落盘：`nexusops-insight harness --format json` 写 `insight.json`，`nexusops-knowledge docs check -f json` 写 `docs-check.json`，`project-harness/scripts/scan.py --section xref --format json` 写 `xref.json`；主会话只核对各份 JSON 在不在，不重跑。CLI 缺失时标「CLI 未装」，用 `wc` 补成本。
- 报告落 `<报告目录>/scan.md`，各份 JSON 与报告同目录。
- 完成判据：存在的面全部入清单，成本榜、使用证据与各份 JSON 有出处。

## 五、阶段二 · 分方向审查（派三个审查员）

- 派 `harness:context-auditor` 审常驻上下文与配置面：AGENTS.md、CLAUDE.md、rules、memory、hooks 与 settings 的重复、陈旧、路径噪音、墓碑句、链接可达与引用结构。给项目根、范围、报告目录、`scan.md`、`insight.json` 与 `xref.json` 路径。
- 派 `harness:knowledge-auditor` 审知识面：docs 的结构、入链可达、孤儿文档、死链、文头三键、墓碑句、保鲜与需求及 spec 重复。给项目根、范围、报告目录、`scan.md`、`docs-check.json` 与 `insight.json` 路径。
- 派 `harness:reviewer` 审项目组件面：给项目根、范围（`.claude/skills`、`.claude/commands`、`.claude/agents`、`.claude/rules`、hooks）、报告路径 `<报告目录>/audit-component.md`，以及 `scan.md` 与 `insight.json` 作底稿。它逐件评审并跨组件核对，标出与挂载插件能力重叠的候选。未装 component-authoring 时机检项标未验，其余照常。
- harness 审查员先读确定性 JSON 的 findings，再用 `file:line` 证据复核；JSON 缺失时纯人工审并标「无确定性底稿」。组件面由 `harness:reviewer` 出等级、分项与返工项。
- 某方向资产多时按 scope 分批派同一个 agent（如组件面按 skills、commands、agents 分三批），报告加批次后缀，主会话按方向合并。默认串行避免并发子代理触发限流，需要缩短时长时可并行。
- 报告落 `audit-context.md`、`audit-knowledge.md`、`audit-component.md`。
- 完成判据：每个方向都有「查过 / 命中」结论与 `file:line` 证据；scope 外的方向写「不在本次范围」，不报假阳性。

## 六、阶段三 · 汇合方案（主会话）

- 读 `scan.md`、`audit-context.md`、`audit-knowledge.md`、`audit-component.md`，汇合成分级优化方案：保留、修、精简、合并、下线、新增。每条给资产路径、证据、预期收益、风险与精确改动点。
- 某方向未验时用其余报告出方案，缺的方向标「未验」，不硬凑。
- 方案落 `plan.md`。
- 完成判据：每条建议有证据与动作；证据不足的项标「证据不足」，不硬凑结论。

## 七、阶段四 · 确认与落地（主会话）

- 先给用户人话摘要：哪些保留、哪些要改、哪些建议下线，最该先做什么。
- AskUserQuestion 逐项确认（单次最多 4 题，超了分批），删除、合并与 rules 语义修改逐项拍板。
- 确认后按方案落地：逐文件 Read 后 Edit，一次只改一类，禁脚本批量替换；改完重跑对应检查。
- 不改源码、不删第三方 docs、不改插件缓存，插件侧问题只记改进候选。
- 完成判据：确认项全部落地，或明确记录未做原因。

## 八、收尾

- 报告第一句给结论（方案已出 / 已落地 N 项 / 还有待确认），随后给资产盘点与成本摘要、分级方案与落地结果、未确认项与风险。
- 下一步精确命令（可直接粘贴 + 一行理由）：机械漂移走 `/harness:update`，复评走 `/harness:optimize`，插件侧改进候选交对应插件仓。
- 红线：成本与使用次数只出自 CLI 与台账，CLI 缺失用 `wc` 时标明口径；语义修改、删除、合并与 rules 变更逐项拍板，不自动改；扫描失败、CLI 缺失、无数据如实标注，样本不足不下结论；子代理只读项目文件、只写报告，方案汇合与项目落地由主会话执行。
- 用户可见文本说人话：第一句结论，内部指标名只留在证据表。
