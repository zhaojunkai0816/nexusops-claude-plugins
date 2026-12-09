---
description: 从零设计并编写插件组件（skill、command、agent）的手动入口：判组件类型 → 定位取证 → 设计澄清 → 编写 → 机检与走查 → 下一步命令
argument-hint: <要做的组件与场景，如：skill：Docker 部署；command：全量检查入口；agent：代码审查员>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# 插件组件设计

从零设计并编写一个插件组件：判定组件类型 → 定位取证 → 设计澄清 → 编写 → 机检与走查 → 下一步精确命令。方法论在对应的 plugin-dev skill，本命令只做编排。

## 开工

- 用 TodoWrite 建四阶段任务：定位、设计、编写、复验。进入置 in_progress，完成置 completed。
- 向用户预告需要拍板的决策点：组件类型（不确定时）、触发场景、职责边界、工具面、references 范围。
- 对象按 `$ARGUMENTS` 自由文本理解，是一段「要做什么组件」的描述或落点。存量组件优化不在本命令 → `/plugin-dev:optimize`。
- 收录插件（有 `upstream.json`）如实报告禁改，只做只读评审。

## 一、判定组件类型

先看落点路径：`skills/*/SKILL.md` 是 skill，`commands/*.md` 是 command，`agents/*.md` 是 agent。

没有路径时看描述词：说「技能、方法论、规范」按 skill；说「命令、入口、斜杠」按 command；说「代理、角色、子代理」按 agent。

判断不了就问一次 AskUserQuestion，给三个选项：skill、command、agent。

类型不合适时如实报告并给替代落点。内容需要模型自动加载时用 skill；纯手动入口用 command；需要独立上下文执行时用 agent。

## 二、定位与取证

- 用 Grep 找项目里相近组件与既有约定，确认落点插件和名称。名称用 kebab-case；skill 目录名等于 frontmatter name，command 文件名即命令名，agent 文件名等于 frontmatter name。
- 查插件内既有入口：能扩展就不新开平行入口。
- 报一句判断：落点、类型、职责边界。不凭空推测。

## 三、设计澄清

加载对应方法论 skill：

- skill 加载 `plugin-dev:skill-design`，按场景读一至五与七；拆分读九；frontmatter 扩展读 `references/spec-and-loading.md`；多 agent 编排读 `references/patterns-and-orchestration.md` 下半。
- command 加载 `plugin-dev:command-design`，读一至五节。
- agent 加载 `plugin-dev:agent-design`，读一至五节。

只问用户拍板的项，AskUserQuestion 单次 ≤4 题：

- 触发场景：用户会怎么说、什么时候该触发。
- 形态与边界：skill 的调用形态与拆分；command 是编排还是单步查询；agent 的职责边界与返回 `BLOCKED` 的条件。
- 工具面：command 的 allowed-tools；agent 的 tools 与 disallowedTools、是否启用 memory。
- 输出与 references：agent 的输出契约；skill 的 references 范围；command 的交互三件套与收尾下一步。

能从项目现状取默认的先取证再取值，开工时报一句「我按 X 处理」。

## 四、编写

### skill

产出 `skills/<name>/SKILL.md`，必要时加 `references/`。

- description 祈使语气、正向触发前置、能力至多一句、不写工作流总结。
- 正文祈使句，只写模型不知道的程序性知识；必读判据和模板留正文，条件性内容才进 references，并在决策点写触发与反触发。
- 正文写完按 `plugin-dev:plugin-writing-style` 对照一轮，再用删句测试收尾。

### command

产出 `commands/<name>.md`。

- frontmatter：description 写能力与场景词；argument-hint 写人话示例；allowed-tools 给最小权限，编排类带 TodoWrite。
- 正文：编排类写开工块、适用判据、步骤表、门控、收尾契约；查询类从简。每步带完成判据，门控写三态与返工上限。
- 重定向只写「不做（转交）」，不写跨入口矩阵。参考文件放插件根 `references/`，不进 `commands/` 子目录。
- 正文写完按 `plugin-dev:plugin-writing-style` 对照一轮。

### agent

产出 `agents/<name>.md`。

- frontmatter：name 用 kebab-case 并与文件名一致；description 写 2 至 4 个典型场景，不总结流程、不写否定边界；tools 按最小权限；model 缺省 `inherit`；需要跨会话积累时设 memory。
- system prompt：写身份与职责、输入、流程、输出契约、边界与失败。第二人称祈使句，只写模型不知道的程序性知识；项目专属信息让 agent 运行时 Grep 或 Read；大块产物落盘，返回路径与摘要。
- system prompt 写完按 `plugin-dev:plugin-writing-style` 对照一轮。

每完成一处更新 TodoWrite。

## 五、机检与走查

脚本在本插件 `scripts/` 下。本仓开发用全路径；消费项目按插件安装目录解析。

按组件类型跑：

```bash
python3 <plugin-dir>/scripts/prose-style-check.py <对象>
python3 <plugin-dir>/scripts/skill-dup-check.py <对象>
python3 <plugin-dir>/scripts/skill-vocab-check.py <对象>
python3 <plugin-dir>/scripts/command-check.py <对象>
python3 <plugin-dir>/scripts/agent-check.py <对象>
```

- skill：跑三机检，有 ERROR 当场修到零。md 语法层跑 `nexusops-plugins md --check <对象>`，不可用则跳过并标注。需要运行时效果时按 `claude plugin eval` 两臂消融。
- command：跑 command-check。再走查三步：description 自明；按 `plugin-dev:command-design` 第六节清单自审；一次真实 `/` 触发走通交互三件套与收尾契约。
- agent：跑 agent-check。再做试派：2 至 3 种典型说法确认命中，1 种不相干说法确认不命中；给一个真实任务核对流程、输出契约与边界。
- 插件发版前跑 `claude plugin validate <插件目录>`。

## 收尾

报告第一句给结论：已写好、修后可过或还有 ERROR。随后给改动清单、机检前后数字和下一步精确命令，可直接粘贴并附一行理由。
