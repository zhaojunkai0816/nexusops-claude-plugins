---
description: 从零设计并编写子代理的手动入口：形态判据 → 设计澄清 → 写 frontmatter 与 system prompt → 机检与试派 → 下一步命令
argument-hint: <agent 名称或职责描述，如：代码审查员>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# agent 设计

从零设计并编写一个子代理：定位取证 → 设计决策与澄清 → 编写 → 机检与试派 → 下一步精确命令。方法论在 `plugin-dev:agent-design`，本命令只做编排。

开工：TodoWrite 建四阶段任务（定位 → 设计 → 编写 → 复验），进入置 in_progress、完成置 completed。向用户预告需要拍板的决策点（触发场景、角色边界、工具面、输出契约）。

对象：$ARGUMENTS 按自由文本理解，是一段「要什么 agent」的描述或新 agent 的落点。存量 agent 的优化手术不在本命令 → `/plugin-dev:agent-optimize`。缺项用 AskUserQuestion 问一句：要写一个承担什么职责的 agent。

## 阶段一 · 定位与取证

- Grep 项目里相近 agent、skill 与既有约定，确认落点插件与目录名（kebab-case，文件名 = frontmatter name）。
- 按 `plugin-dev:agent-design` 第一节判断形态。任务更适合 command 或 skill 时如实报告，给替代落点，不硬写 agent。
- 确认职责边界：只承担一类职责，超出就拆角色或拆 skill。
- 收录插件（有 upstream.json）：如实报告禁改，只做只读评审。
- 报一句判断（新写 agent 的落点、形态与职责），不凭空推测。

## 阶段二 · 设计决策与澄清

加载 `plugin-dev:agent-design`，读一至五节。只问用户拍板的项（AskUserQuestion，单次 ≤4 题）：

- 触发场景：主会话在什么时候该派出这个 agent，典型说法有哪些。
- 角色边界：负责什么、不负责什么、什么时候返回 `BLOCKED`。
- 工具面：只读还是可写，需要哪些工具，是否启用 memory。
- 输出契约：返回哪些字段、状态码怎么定、大块产物落哪里。

能从项目现状取默认的先取证再取值，开工时报一句「我按 X 处理」。

## 阶段三 · 编写

产出 `agents/<name>.md`。

frontmatter：

- `name` kebab-case、3 至 50 字符、与文件名一致。
- `description` 触发前置，写 2 至 4 个典型场景，不总结流程，不写否定边界与归属路由。
- `tools` / `disallowedTools` 按最小权限给。只读约束落工具层，不靠提示词。
- `model` 缺省 `inherit`。只有能力或延迟确有差异才指定。
- 需要跨会话积累时按作用域设 `memory`，默认 `project`。
- 不用 `permissionMode`、`hooks`、`mcpServers`、`initialPrompt`，插件子代理会忽略。

system prompt：

- 写身份与职责、输入、流程、输出契约、边界与失败。
- 第二人称祈使句，只写模型不知道的程序性知识。
- 项目专属信息不写死，让 agent 运行时 Grep 或 Read。
- 方法论引用完整 `插件名:skill名`。
- 大块产物落盘，返回路径与摘要。
- system prompt 写完按 `plugin-dev:plugin-writing-style` 对照一轮，再用删句测试收尾。

每完成一处更新 TodoWrite。

## 阶段四 · 机检与试派

机检脚本在本插件 `scripts/` 下。本仓开发用全路径；消费项目按插件安装目录解析：

```bash
python3 <plugin-dir>/scripts/agent-check.py <agent.md>
```

- 有 ERROR 当场修到零；WARN 按「新写顺手收」处理。
- 试派：2 至 3 种典型说法确认命中，1 种不相干说法确认不命中。
- 给一个真实任务，核对流程、输出契约与边界情形。
- 插件发版前跑 `claude plugin validate <插件目录>`。

## 收尾

报告第一句给结论（已写好 / 修后可过 / 还有 ERROR），随后给改动清单、机检前后数字与**下一步精确命令**（可直接粘贴 + 一行理由），如复评或发版命令。
