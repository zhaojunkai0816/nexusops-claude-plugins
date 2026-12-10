---
description: 从零设计并编写一个组件（skill、command、agent）的手动入口，隔离上下文编写与独立评审，适用于新建或大改组件
argument-hint: <要做的组件与场景，如：skill：Docker 部署；command：全量检查入口；agent：代码审查员>
allowed-tools: Read, Grep, Glob, Bash, Agent, TodoWrite, AskUserQuestion, Skill
---

# 组件设计

从零设计并编写一个组件，插件里的组件和项目 `.claude/` 下的自建组件都适用。本命令做澄清、编排与核对，编写交 `component-craft:designer`，评审交 `component-craft:reviewer`，两个角色都在独立上下文里工作。

## 开工

- 用 TodoWrite 建五阶段：澄清、简报、编写、评审、收尾。进入置 in_progress，完成置 completed。
- 向用户预告要拍板的决策点：组件类型、职责边界、工具面、references 范围。
- 对象按 `$ARGUMENTS` 自由文本理解，是一段组件描述或一个落点。
- 加载 `component-craft:component-design`，用它的判据出设计简报。

## 一、判定类型

- 按路径判：`SKILL.md` 是 skill，`commands/` 下是 command，`agents/` 下是 agent。没路径就按描述词判：说技能、方法论、规范按 skill；说命令、入口、斜杠按 command；说代理、角色按 agent。
- 判断不了就问一次 AskUserQuestion，给三个选项。类型不合适如实报告并给替代落点。

## 二、澄清

只问要用户拍板的项，AskUserQuestion 单次不超过 4 题，超了分批：

- 触发场景：用户会怎么说，什么时候该触发。
- 形态与边界：skill 的调用形态与拆分；command 是编排还是单步查询；agent 的职责边界与返回 `BLOCKED` 的条件。
- 工具面：command 的 allowed-tools；agent 的 tools、disallowedTools 与是否启用 memory。
- 输出与 references：agent 的输出契约；skill 的 references 范围；command 的交互三件套与收尾下一步。

能从项目现状取默认的先取证再取值，开工报一句「我按什么处理」。

## 三、设计简报

- 汇总成设计简报交 designer：类型、落点、场景与典型触发说法、职责边界、工具面、输出契约、允许改动的文件、必须保留的阈值与裁定与命令与路径。
- 简报里拿不准的项列为待确认，不替用户默认。

## 四、派 designer 编写

- 把设计简报交给 `component-craft:designer`，在独立上下文编写。
- 收取返回的 `status`、产物路径、机检数字、待确认项。designer 不打分。

## 五、评审

- 派 `component-craft:reviewer` 评产物，取回 `status`、等级、分项、返工项。
- 不把 designer 的说明转给 reviewer，避免锚定。
- 主会话复跑一次机检核对数字：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <目标>
```

变量不可用时用 Glob 定位 `**/component-craft/scripts/check.py`。

## 门控与失败

- 结论三态：`PASS`、`FAIL(原因)`、`SKIP(原因)`。触发实测默认不做，在报告里标 `SKIP(未验: 触发实测未做)`，用户要求时才做。
- reviewer 返回 `REVISE` 时，把返工项交回 designer 修改，改完再派 reviewer 评。最多两轮。
- 两轮后仍未通过，停下向用户报告剩余问题与需要拍板的事，不继续改文案追分。
- 机检有 ERROR 且 designer 修不完，停下报告，不交付。
- 用户要求扩大范围、改动相邻组件、做不可逆操作时，先问再动。

## 收尾

报告第一句给结论：已写好、可发版、小改即可，或仍有问题。随后给改动清单、评分与分项、未验证项，以及下一步精确命令，可直接粘贴并附一行理由。

## 边界

- 存量组件的评审与优化不在本命令 → `/component-craft:optimize`。
