---
description: "项目 harness 总审计（手动触发）：多 agent 编排，审上下文、知识、组件、表达与链接、结构五面，只读出报告与分级修复方案。"
argument-hint: "<审查范围，如：全量 / 只审组件 / 只审结构 / 只审 docs；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, Write, Agent, Skill, TodoWrite, AskUserQuestion
---

# /harness:harness-review —— 项目 harness 总审计

本命令是 harness 的总审计入口，只读，不改项目文件。它编排多个只读审查员，汇总成一份报告与分级修复方案；落地交 `/harness:harness-optimize`。

## 一、开工

- 加载 `harness:project-harness-component` 与 `harness:project-harness-architecture`（MANDATORY），分别取组件标准与结构判据。
- 用 TodoWrite 建五阶段：分诊、盘点、分面审计、汇合、收尾。进入置 in_progress，完成置 completed。
- 报告目录缺省 `.claude/reports/harness/review/<YYYYMMDD-HHmmss>/`，先建目录：

```bash
mkdir -p .claude/reports/harness/review/<时间戳>
```

- 确保 `.claude/reports/.gitignore` 存在（内容 `*` 与 `!.gitignore`）；项目根 `.gitignore` 未排除 `.claude/reports/` 时补一行。
- 开跑先预告决策点：审查范围、是否分批、报告路径。
- `$ARGUMENTS` 当自由文本理解；点名面就只做该面。

## 二、输入分诊

| 模式 | 判据 | 审计面 |
| --- | --- | --- |
| 全量 | 默认 | 上下文、知识、组件、结构 |
| 单面 | 说「只审上下文」「只审知识」「只审组件」「只审结构」 | 对应一面 |
| 单类型 | 说「只审 skills」「只审 commands」「只审 agents」「只审 hooks」 | 组件面的一类 |

- 项目根必给。没给就用 AskUserQuestion 问一次；仍缺返回 `BLOCKED(缺项目根)`。
- 结构面不含 docs。docs 的质量与组织归知识面，结构面只看组件、rules、脚本与 hook 的组织和加载层。
- 只审范围内资产。相邻面只作为接口参照，不展开评审。

## 三、阶段一 · 盘点

- 派 `harness:scanner`，按六项交接：
  - 目标：资产清单与确定性 JSON。
  - 输入：项目根、审查范围、报告目录。
  - 输出契约：`scan.md`、`insight.json`、`docs-check.json`、`xref.json`，每份带路径与生成命令。
  - 完成判据：各文件存在，且存在面都有数量或「该面不存在」。
  - 停止条件：项目根不存在、报告目录不可写、CLI 缺失。
  - 允许范围：只读项目文件，只写报告目录。
- 主会话跑结构扫描：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/architecture-scan.py" --root <项目根> --format json
```

- 脚本缺失时 Glob 定位 `**/harness/scripts/architecture-scan.py`；仍缺失则标「未验」，用 Glob 与 wc 人工盘点。
- 组件机检用 Glob 定位 `**/component-authoring/scripts/check.py`，找到就对目标跑；找不到标「未验」。
- 完成判据：范围内的面都有清单或「该面不存在」；各份 JSON 有路径；盘点结果落 `<报告目录>/scan.md`。

## 四、阶段二 · 分面审计

每个在范围内的面派对应只读审查员，按表中的技能预载执行；预载不可用时用 Skill 工具加载，仍拿不到就标 `BLOCKED(方法论未加载)`。

| 面 | 执行者 | 预载 / 加载技能 | 必给输入 | 报告 |
| --- | --- | --- | --- | --- |
| 上下文 | `harness:context-auditor` | 本 agent 流程；需要时加载 `harness:project-harness` 的载体分层 | 项目根、范围、`scan.md`、`insight.json`、`xref.json` | `audit-context.md` |
| 知识 | `harness:knowledge-auditor` | `harness:project-knowledge` + `writing-style:operational-writing` | 项目根、范围、`scan.md`、`docs-check.json`、`insight.json` | `audit-knowledge.md` |
| 组件 | `harness:component-reviewer` | `harness:project-harness-component` + `writing-style:operational-writing` | 项目根、范围或类型、`scan.md`、`insight.json`、机检结果 | `audit-component.md` |
| 表达与链接 | `writing-style:document-editor`（`review` 模式） | `writing-style:operational-writing` | 项目根、范围、组件与文档清单、`repo-link-direction` 输出 | `audit-expression.md` |
| 结构 | 主会话 | `harness:project-harness-architecture` | `architecture-scan` 结果 | `audit-structure.md` |

- 组件面单件按类型加载设计 skill 的自查门；项目 / 插件模式必须给编排图（节点、边、契约、职责、孤儿、重复、循环派发、fan-out 汇合）。
- 组件面审组件级表达与链接，知识面审 docs 级表达与链接；表达与链接面单独派 `writing-style:document-editor` 做深审，输入必须带 `repo-link-direction` 的环清单。机检 WARN 只作线索，不作结论。
- 派每个审查员都给六项：目标、输入路径、输出契约、完成判据、停止条件、允许读取范围。
- 返回契约：首行结论、`status`、报告路径、`top_findings`、未验证项；声称 `PASS` 但明细含失败项的，退回重报一次。
- 组件面资产多时按 skills、commands、agents、hooks 分批，报告加批次后缀；主会话按批次合并。
- 结构面由主会话读 `architecture-scan` 结果与 `project-harness-architecture` 的五层模型、八维判据，按重复、冲突、缺失、自动化缺口四类归档；每条带 `file:line` 或命令输出。
- 默认串行派发，避免并发触发限流；需要缩短时长时可并行，但同一面内保持批次顺序。
- 完成判据：每个在范围内的面都有「查过 / 命中」结论与 `file:line` 证据；范围外的面写「不在本次范围」。

## 五、阶段三 · 汇合

- 按「资产路径 + 行号 + 维度」去重，保留证据最强的一条。
- 矛盾标 `CONFLICT`，读原文裁决；裁决不了标 `UNVERIFIED`。
- 严重度由主会话定，面报告只作输入。组件面保留 scorecard 与等级。
- 汇成分级修复方案，按四组给：结构、上下文/rules、docs、组件。每条给资产路径、证据、动作、预期收益、风险与验证命令。
- 报告落 `<报告目录>/summary.md`，各面报告同目录。`summary.md` 固定字段：

```text
status: PASS | FAIL(原因) | SKIP(原因)
faces: 上下文 PASS · 知识 SKIP(未验: reason) · 组件 PASS · 结构 PASS
findings_count: 阻断 n / 非阻断 n
top_findings: 最多五条，每条带 file:line
fix_plan: 按结构、上下文/rules、docs、组件四组列
unverified: 没做的行为验证与未验面
```

- 完成判据：四组都有结论或「无发现」；阻断项有最小修法；证据不足的项标「证据不足」。

## 六、门控与失败

- 每个面按三态收口：`PASS`、`FAIL(原因)`、`SKIP(原因)`。
- `FAIL` 退回该面重报一次；`BLOCKED` 补输入或缩范围；`SKIP` 标未验，不冒充 `PASS`。
- 单面失败或未验：该面标「未验」，用其余面出报告，不硬凑。
- 全部面失败：停下报告缺什么，不出结论。
- 同一面重派上限 1 次，仍失败就停下问用户。
- 停下问人的条件：范围变化、报告目录不可写、需要执行生产 hook、结论与用户预期冲突。
- 机检脚本缺失标 `SKIP(未验: 机检脚本缺失)`，不出假等级。

## 七、收尾

- 第一句给结论：结构健康、需要整改、或仍有未验项；点出最高风险。
- 给报告路径与下一步精确命令：落地修复走 `/harness:harness-optimize`；机械漂移走 `/harness:harness-update`；知识库整理走 `/harness:knowledge`。
- 只写调用方指定路径的报告，不改项目文件，不改被评组件，不改插件缓存。
- 用户可见文本说人话，内部指标名只留在证据表。
