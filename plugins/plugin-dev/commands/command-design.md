---
description: 从零设计并编写 command 手动入口：形态判据 → 设计澄清 → 写 frontmatter 与正文 → 机检与走查 → 下一步命令
argument-hint: <要什么命令入口，如：一个触发全量检查的手动入口>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# command 设计

从零设计并编写一个 command 手动入口：定位取证 → 设计决策与澄清 → 编写 → 机检与走查 → 下一步精确命令。方法论在 `plugin-dev:command-design`，本命令只做编排。

开工：TodoWrite 建四阶段任务（定位 → 设计 → 编写 → 复验），进入置 in_progress、完成置 completed。向用户预告需要拍板的决策点（触发场景、编排还是查询、工具面、交互三件套范围）。

对象：$ARGUMENTS 按自由文本理解，是一段「要什么入口」的描述或新 command 的落点。存量 command 的优化手术不在本命令 → `/plugin-dev:command-optimize`。缺项用 AskUserQuestion 问一句：要写一个承担什么动作的手动入口。

## 阶段一 · 定位与取证

- Grep 项目里相近 command 与既有约定，确认落点插件与命令名（kebab-case，文件名即命令名）。
- 按 `plugin-dev:command-design` 第一节判断形态。内容需要模型自动加载时如实报告，给 skill 落点，不硬写 command。
- 查插件内既有入口：能扩展就不新开平行入口。
- 收录插件（有 upstream.json）：如实报告禁改，只做只读评审。
- 报一句判断（新写 command 的落点、编排还是查询），不凭空推测。

## 阶段二 · 设计决策与澄清

加载 `plugin-dev:command-design`，读一至五节。只问用户拍板的项（AskUserQuestion，单次 ≤4 题）：

- 触发场景：用户在什么时候会敲这个命令，典型说法有哪些。
- 入口类型：多阶段编排（带门控与进度跟踪）还是单步查询。
- 交互三件套：决策点有哪些、要不要量级预估、收尾接哪个下一步。
- 工具面：需要哪些工具，编排类带不带 Agent / Skill。

能从项目现状取默认的先取证再取值，开工时报一句「我按 X 处理」。

## 阶段三 · 编写

产出 `commands/<name>.md`。

frontmatter：

- `description` 一句话能力 + 场景词，不写否定边界与流程总结。
- `argument-hint` 人话示例，禁开关语法。
- `allowed-tools` 最小权限；编排类带 TodoWrite。

正文：

- 编排类按固定骨架：开工块、适用判据、步骤表、门控、收尾契约；查询类从简。
- 每步带完成判据；门控三态与返工上限写死。
- 重定向句只有「不做（转交）」，不写跨入口矩阵。
- 参考文件放插件根 `references/`，不进 `commands/` 子目录。
- 正文写完按 `plugin-dev:plugin-writing-style` 对照一轮，再用删句测试收尾。

每完成一处更新 TodoWrite。

## 阶段四 · 机检与走查

机检脚本在本插件 `scripts/` 下。本仓开发用全路径；消费项目按插件安装目录解析：

```bash
python3 <plugin-dir>/scripts/command-check.py <command.md>
```

- 有 ERROR 当场修到零；WARN 按「新写顺手收」处理。
- md 语法层：`nexusops-plugins md --check <对象>`（CLI ≥ 0.2.0），不可用则跳过并在报告标注。
- 走查三步：description 自明、按 `plugin-dev:command-design` 六节清单自审、一次真实 `/` 触发走通交互三件套与收尾契约。
- 插件发版前跑 `claude plugin validate <插件目录>`。

## 收尾

报告第一句给结论（已写好 / 修后可过 / 还有 ERROR），随后给改动清单、机检前后数字与**下一步精确命令**（可直接粘贴 + 一行理由），如复评或发版命令。
