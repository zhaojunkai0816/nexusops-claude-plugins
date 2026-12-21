---
description: 按团队组件规范与写作风格把存量组件（skill、command、agent、hook、rules）整篇重写为可直接使用的版本，适用于规范对齐、组件改版与文体重写
argument-hint: <组件文件或插件内目录，如：plugins/java/commands/review.md；.claude/skills/my-skill>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, Agent, TodoWrite, AskUserQuestion, Skill
---

# 组件整篇重写

对指定组件整篇重写：先读原文与规范列出必须保留的事实，再按该类型的设计 skill 与 `writing-style:operational-writing` 一次改完，机检零 ERROR 才交付。从零设计新组件走 `/component-authoring:design`。

## 开工

- 用 TodoWrite 建四阶段：取证、重写、机检、收尾；动了结构、契约或触发语义时在机检后加一次独立评审。进入置 in_progress，完成置 completed。
- 向用户预告要拍板的决策点：重写范围（单文件还是整个目录）、是否允许拆并 reference 与新增文件、是否连带相邻组件、是否派独立评审。
- `$ARGUMENTS` 当自由文本理解，给文件、插件内目录或一段组件描述都行。缺对象或对象不存在时用 AskUserQuestion 问一次，仍缺就停，不猜着改。

## 判定类型与范围

- 按路径判：`SKILL.md` 是 skill，`commands/` 下是 command，`agents/` 下是 agent，`hooks/hooks.json` 是 hook，`.claude/rules/` 下是 rules。判不出时问一次。
- 对象是目录或插件名时先列组件，再问重写哪些；多个组件按组件分组，默认串行，开工报组件数与预估量级。
- 按类型加载对应的设计 skill：skill 用 `component-authoring:skill-design`，command 用 `component-authoring:command-design`，agent 用 `component-authoring:agent-design`，hook 用 `component-authoring:hook-design`，rules 用 `component-authoring:rules-design`；再用 Skill 工具加载 `writing-style:operational-writing`。加载不到返回 `BLOCKED(方法论未加载)`，不凭记忆重写。
- 完成判据：每个目标组件有类型、设计 skill 与允许改动的文件清单。

## 取证与保留清单

重写前把原文读全，抽出重写不能丢的事实，列成清单，每条带原文行号：

| 类型 | 抽什么 |
| --- | --- |
| 阈值与判据 | 数字阈值、分级标准、门控条件、返工上限 |
| 命令与路径 | 可执行命令、参数、文件路径、reference 路径、CLI 子命令 |
| 契约 | 状态码、接口字段、输出契约、角色边界、交接项 |
| 触发与归属 | frontmatter 的触发语义、`argument-hint` 场景、引用与归属关系 |

- 同时读该组件引用的 reference 与相邻组件，记下重写后仍要可达的引用；重写不能造出新环。
- 清单覆盖不到原文里的命令、路径、阈值或契约，不进入重写。
- 完成判据：清单每条有原文行号与重写后落点，重写时逐条核对。

## 重写

- 按设计 skill 的骨架整篇重写，不做逐句润色：先定标题层级与阶段划分，再写正文，最后过 frontmatter 与该类型设计 skill 的自检节。
- 表达按 `writing-style:operational-writing` 写。
- 逐文件 Read 后 Write 或 Edit，一次改一个组件，禁脚本批量替换。
- 默认文件结构不变：拆 reference、合并文件、新增或删除文件、换载体都算结构改动，逐个在开工时确认。新增 reference 必须在正文有加载触发点。
- 保留清单里的阈值、裁定、命令、路径、契约逐条还在；拿不准的保留原样并列为待确认，不因为精简误删。
- 允许改动的范围是目标组件文件与它自己的 references；相邻组件、README、marketplace、版本号不在本次改动内，需要连带时先问。
- 完成判据：保留清单逐条在重写稿里定位得到，正文按设计 skill 的骨架成形。

## 机检与自检

- 跑总机检，零 ERROR 才算过：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <目标>
```

变量不可用时用 Glob 定位 `**/component-authoring/scripts/check.py`。WARN 如实记录，能顺手收的收掉。
- 逐条过该类型设计 skill 的「自检」节，结论落成核对表；任一条不过就返工。
- 完成判据：ERROR 为零，自检核对表全过，未验项都有原因。

## 独立评审

- 重写动了结构、契约或触发语义时派 `harness:component-reviewer` 评一次：输入给目标路径与原文，输出取 `status`、等级、阻断项与返工项，只读不改文件；harness 未安装时标 `SKIP(未验: harness 未安装)`，提示安装，不伪造结论。
- 纯文体与措辞重写不派评审，报告里标 `SKIP(未验: 独立评审未做)`。
- 评审返回 `REVISE` 时按返工项改一轮再复跑机检；仍不过就停下报告，不继续改文案追分。

## 门控与失败

- 结论三态：`PASS`、`FAIL(原因)`、`SKIP(原因)`。
- 机检修不干净时最多返工两轮；两轮后仍有 ERROR，停下报告剩余错误，不交付。
- 重写丢失保留清单里的事实，判 `FAIL(丢失事实)`，补回后重跑机检。
- 原文本身的语义、阈值或裁定有错时，不静默改口径，标为待确认交用户拍板。
- 用户要求扩大范围、连带相邻组件或删除文件时，先问再动。

## 收尾

- 报告第一句给结论：已重写、修后可交付，或仍有问题。随后给改动清单、保留清单核对结果、机检 ERROR 与 WARN 数字、评审结论或未做原因、待确认项，以及下一步精确命令，可直接粘贴并附一行理由。
- 写报告前用 Skill 工具加载 `writing-style:user-facing-writing`，收尾报告按它写；加载不到时按结论先行写并标未加载。
- 提交与发版按仓库流程走，不在本命令内联执行。
