---
description: "对项目 harness 做优化（手动触发）：读 component-optimize 报告或快速审计，确认后改结构、上下文、rules、docs 与组件，逐批复验。"
argument-hint: "<优化范围或报告路径，如：只优化结构 / 只优化组件；可省略，默认读最近一次 component-optimize 报告>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, Skill, TodoWrite, AskUserQuestion
---

# /harness:harness-optimize —— 项目 harness 优化

一条命令完成优化：有 component-optimize 报告就直接用报告，没有就做快速审计；确认后落地，逐批复验。不把审计与落地拆成两个入口。

## 开工

- 加载 `harness:project-harness-component` 与 `harness:project-harness-architecture`（MANDATORY），取组件标准与结构迁移规则。
- 用 TodoWrite 建六阶段：取数、分组、确认、落地、复验、收尾。进入置 in_progress，完成置 completed。
- 开跑先预告决策点：优化范围、哪些建议要落地、逐项拍板项（删除、合并、改名、rules 语义修改、新增或修改门禁）、重操作量级。
- `$ARGUMENTS` 当自由文本理解：给了报告路径就用它；点名组就只优化该组；说「只看方案」停在确认门。

## 取数

- 项目根必给。没给就用 AskUserQuestion 问一次；仍缺返回 `BLOCKED(缺项目根)`。
- 报告来源按顺序取：
  1. 用户给的报告路径。
  2. 用 Glob 找 `.claude/reports/harness/component-optimize/*/summary.md`，按修改时间取最新一份。
  3. 都没有时做快速审计，不自行跳过取数：
     - 派 `harness:scanner`，按六项交接：目标=资产清单与 JSON；输入=项目根、范围、报告目录；输出=`scan.md`、`insight.json`、`docs-check.json`、`xref.json`；完成判据=文件存在且面有数量；停止=项目根不存在或目录不可写；范围=只读项目、只写报告目录。
     - 按范围派 `harness:context-auditor`、`harness:knowledge-auditor`、`harness:component-reviewer`，每个都给目标、输入路径、输出契约、完成判据、停止条件、允许读取范围。
     - 结构面由主会话跑：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/architecture-scan.py" --root <项目根> --format json
```

     - 主会话汇成 `<报告目录>/plan.md`，标「快速审计，未跑全量 review」。
- 有 component-optimize 报告时读它的 `fix_plan`；默认处理结构、上下文/rules、docs 与 memory/settings 组，组件、知识、表达、冗余、自动化、触发与时效组按 `fix_plan.items[].status` 跳过已执行项。
- 只做报告或快速审计里有的项；范围外的问题记入收尾，不顺手改。
- 完成判据：四组都有 findings 或「无发现」，每条带路径与证据。

## 分组与确认

| 组 | 先确认什么 | 谁执行 |
| --- | --- | --- |
| 结构 | 搬层、合并、拆分、改名、删除 | 主会话，按 expand-contract |
| 上下文/rules | 语义修改、覆盖范围 | 主会话 |
| docs | 改写范围、删除候选 | `harness:knowledge-author` 起草 |
| 组件 | 返工项、是否新建 | `component-authoring:designer` |
| 表达与链接 | 加粗、符号、破折号、表格、列表、链接方向 | `writing-style:document-editor`（`edit` 模式）+ 主会话判 owner |

- component-optimize 已标记 `applied` 的组件、知识、表达、冗余、自动化、触发与时效项不再重复执行；只处理它未覆盖或未完成的项。

- 组件组返工清单必须含链接方向与表达语义；纯文体项派 `writing-style:document-editor`（预载 `writing-style:operational-writing`），链接环由主会话判 owner 后再落改。
- 结构组先加新正典与指针，再迁内容，再验证，最后删旧。
- 上下文/rules 组只改报告里的最小修法；项目版规则是运行时真相源，不整体替换。
- docs 组批量整理走 `/harness:knowledge` 的 organize 或 curate 模式；单篇改写由 `harness:knowledge-author` 起草。
- 组件组由 `component-authoring:designer` 按返工项修改；两轮不过停下问人。
- 用 AskUserQuestion 分批确认，单次最多 4 题；删除、合并、改名、rules 语义修改、新增或修改门禁逐项拍板。
- 用户说「只看方案」时停在确认门，不请求动刀授权。
- 完成判据：每组有「做 / 不做 / 待确认」结论。

## 落地

- 一次只改一类。逐文件 Read 后 Edit，禁脚本批量替换。
- 结构组按 `project-harness-architecture` 的 expand-contract 顺序执行；每步保留旧资产直到新资产验证通过。
- 上下文/rules 组按最小修法改；改完复跑 `scan.py --section rules` 与 `--section config`。
- docs 组由 `harness:knowledge-author` 起草，主会话确认后落盘；不改第三方 docs。
- 组件组派 `component-authoring:designer` 修改，改完派 `harness:component-reviewer` 复评；两轮不过停下。
- 派每个 agent 都给六项：目标、输入路径、输出契约、完成判据、停止条件、允许改动范围。返回按状态码分流，大产物落文件，主会话只收路径与摘要。
- 不改源码、不改插件缓存。挂载插件只记改进候选，不碰插件目录。
- 脚本落点按用途定死：常驻门禁脚本（被 verify、hook 或 CI 反复调用）进 `scripts/`；一次性测量、扫描与优化过程脚本进 `<报告目录>`（`.claude/reports/harness/<日期>/`，整根 gitignore），不入库、不挂门禁。
- 完成判据：确认项全部落地，或明确记录未做原因。

## 复验

- 每批改完跑对应检查：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scan.py" --root <项目根> --format json
nexusops-knowledge docs check
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/architecture-scan.py" --root <项目根> --format json
```

- 组件机检用 Glob 定位 `**/component-authoring/scripts/check.py`，找到就对目标跑；找不到标「未验」。
- 组件组复评由 `harness:component-reviewer` 做；结构组复跑 `architecture-scan`。
- 检查失败返工上限两轮；超限停下问用户，不无限重试。
- 新增或修改门禁后过三问：拦的是哪个真实故障、历史发生过几次、为什么评审拦不住。任一答不上来，就撤出 `scripts/` 与 verify 链路，降级为报告项。
- 复验结果写 `<报告目录>/apply.md`，固定字段：

```text
status: PASS | FAIL(原因) | SKIP(原因)
applied: 已落地项，每条带路径
skipped: 未做项与原因
residual: 仍有问题
unverified: 没做的复验
```

- 完成判据：已落地项有复验结果；未做项有原因。

## 门控与失败

- 三态：`PASS`、`FAIL(原因)`、`SKIP(原因)`。`SKIP` 细分替代补验、未验、不适用。
- 单个执行者失败：该组标「未验」，其余继续；全部失败才停。
- 同一阶段重派上限 1 次；仍失败就停下问用户。
- 停下问人的条件：删除、合并、改名、rules 语义修改、新增或修改门禁、范围变化、报告目录不可写。
- 扫描失败、CLI 缺失、无数据如实标注，不编造结论。

## 收尾

- 第一句给结论：方案已出、已落地 N 项、或仍有待确认；点出最高风险。
- 给 `apply.md` 与残余 findings；下一步再跑 `/harness:component-optimize` 复评。
- 机械漂移走 `/harness:harness-update`；知识库生命周期治理走 `/harness:knowledge`。
- 用户可见文本说人话，内部指标名只留在证据表。
