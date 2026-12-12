---
description: "审查并重构项目 AI 协作资产的组织结构（手动触发）：资产盘点、加载层地图、重复与缺口检测、目标架构与迁移清单，确认后落地。"
argument-hint: "<审查范围，如：只审 rules 与 skills；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, Skill, TodoWrite, AskUserQuestion
---

# /harness:architecture —— AI 协作资产架构

诊断项目里 skill、command、agent、hook、rules、脚本与 docs 的组织结构、加载层与重复，产出目标架构与迁移清单。默认只诊断，用户明说「落地」才动文件。

## 一、开工

- 用 TodoWrite 建六阶段：盘点、加载层地图、检测、诊断、目标架构、确认与落地。进入置 in_progress，完成置 completed。
- 预告决策点：审查范围、哪些处置要落地、删除与合并与改名逐项拍板。
- 理解 `$ARGUMENTS`：点名面就只做该面；说「只看方案」只诊断不落地；范围说不清用 AskUserQuestion 问一次，单次最多 4 题。
- 报告目录：`.claude/reports/harness/architecture/<YYYYMMDD-HHmmss>/`，确保 `.claude/reports/.gitignore` 存在。
- 加载 `harness:project-harness`，按它的资产架构章节、五层模型与八维判据做。

## 二、阶段一 · 盘点

- 跑确定性扫描，先拿资产清单与结构候选：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-harness/scripts/architecture-scan.py" --root <项目根> --format json
```

- 脚本缺失时用 Glob 定位 `**/project-harness/scripts/architecture-scan.py`；仍缺失则标「未验」，用 Glob 与 wc 人工盘点。
- 资产多时派 `harness:scanner` 补扫常驻面、挂载插件、settings、hooks 与 MCP；主会话只核对清单与 JSON 路径。
- 完成判据：每个面有数量或「该面不存在」；每个资产有路径、类型、层、行数与 description 长度。

## 三、阶段二 · 加载层地图

主会话直接做，不派 agent：

- 给每个资产定主层与加载触发。
- 给每个反复出现的事实定正典载体，建「事实、正典、指针、消费者」表。
- 标出跨层副本、双向引用、无加载触发的 reference、无消费者的脚本。
- 完整加载机制读 `harness:project-harness` 所在插件的 `references/loading-model.md`。

完成判据：每个资产有层；每个事实有唯一 owner；跨层副本全部列出。

## 四、阶段三 · 检测

- 跑 `nexusops-insight harness --root <项目根> --format json`，拿逐字重复、近重复、概念簇、跨 skill 重复、孤儿、路径噪音。
- 跑 `python3 plugins/component-authoring/scripts/check.py <目标>` 查组件格式与引用；CLI 缺失标「未验」。
- 跑 `nexusops-knowledge docs check` 查文档结构与死链。
- 按重复、冲突、缺失、自动化缺口四类归档；每条带 `file:line` 或命令输出。

完成判据：确定性检查跑过；每条发现带证据；机检事实优先；未验标清。

## 五、阶段四 · 诊断

按域 fan-out，每个域独立上下文，主会话只收结论：

| 域 | 执行者 | 读什么 |
| --- | --- | --- |
| 常驻层 | `harness:context-auditor` | AGENTS、CLAUDE、rules、memory、hooks、settings |
| 组件层 | `harness:reviewer` | skills、commands、agents、hooks、rules |
| 知识层 | `harness:knowledge-auditor` | docs 与 references |
| 脚本层 | 主会话直接读 | scripts、hook 脚本、调用方 |

每个域的 brief 写清：域、资产清单、要回答的维度、返回 schema、报告路径。返回必须含 `path:line`、维度、严重度、加载层、问题、证据、建议动作、置信度。

主会话合并：

1. 按 `资产路径 + 行号 + 维度` 去重，保留证据最强的一条。
2. 矛盾标 `CONFLICT`，读原文裁决；裁决不了标 `UNVERIFIED`。
3. 跨域重复按「事实到正典层」收敛，一个事实只留一个 owner。
4. 严重度由主会话定，域报告只作输入。
5. 诊断表按结构阻断项、加载层重复、自动化缺口、内容与格式建议排序。

完成判据：八维都有结论或「不在范围」；阻断项有最小修法；跨域重复收敛到唯一正典。

## 六、阶段五 · 目标架构与迁移

- 读 `references/architecture/redesign-playbook.md`，按默认规则给每个资产处置：保留、合并、拆分、搬层、改名、删除、新建。
- 写 `target-architecture.md`：层表、owner 矩阵、资产处置表、入口表。
- 写 `migration-plan.md`：阶段、动作、源、目标、依赖、验证命令、回滚、风险。
- 每个现有资产必须有处置；每个新资产必须有路径、层、owner、触发与验证命令。
- 迁移按 expand-contract：先加新正典与指针，再迁内容，再验证，最后删旧。

完成判据：处置表完整；迁移不依赖已删除资产；高风险动作单列。

## 七、阶段六 · 确认与落地

- 先给人话摘要：结构是否健康、最该先改什么、影响面与风险。
- AskUserQuestion 分批确认，单次最多 4 题；删除、合并、改名、拆分、搬移与 rules 语义修改逐项拍板。
- 用户确认后按迁移清单落地；每阶段复跑对应检查；未确认项保持原样并列入收尾。
- 范围扩大、连带相邻组件或不可逆操作时，先问再动。

完成判据：确认项全部落地或记录未做原因；复验结果进报告。

## 八、门控与失败

- 结论三态：`PASS`、`FAIL(原因)`、`SKIP(原因)`。
- 阶段一失败：停下报告缺什么，不进入后续阶段。
- 单个域审查员失败：该域标「未验」，用其余报告出方案，不硬凑。
- 所有域失败：停下报告缺什么，不出方案。
- 同一阶段重派上限 1 次；仍失败就停下问用户。
- 默认只诊断；未确认不写项目文件。

## 九、收尾

- 报告第一句给结论：结构健康、需要重构、或仍有未验项。
- 给诊断摘要、目标架构、迁移清单、未确认项与风险。
- 下一步精确命令可直接粘贴并附一行理由。

## 十、红线

- 结构盘点未完成不出结论；只挑措辞的诊断退回补盘点。
- 删除、合并、改名、拆分、搬移逐项确认，不自动执行。
- 机检数字只出自脚本；CLI 缺失标「未验」，不编造。
- 项目资产可改，挂载插件只记改进候选，不改插件缓存。
- 不把其他入口的职责写进本命令正文；入口分工在插件 README。
