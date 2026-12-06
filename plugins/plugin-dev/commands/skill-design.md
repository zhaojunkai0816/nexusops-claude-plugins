---
description: 从零设计并编写 Agent Skill 的手动入口：定位与设计澄清 → 按方法论写 SKILL.md 与 references → 三机检复验 → 下一步命令
argument-hint: <想写的 skill 场景或落点，如：写一个 Docker 部署 skill 或 plugins/java/skills/junit>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# skill 设计

从零设计并编写一个 Agent Skill：定位取证 → 设计决策与澄清 → 编写 → 三机检复验 → 下一步精确命令。方法论在 `plugin-dev:skill-design`，本命令只做编排。

开工：TodoWrite 建四阶段任务（定位 → 设计 → 编写 → 复验），进入置 in_progress、完成置 completed。向用户预告需要拍板的决策点（触发场景、设计模式、调用形态、references 范围）。

对象：$ARGUMENTS 按自由文本理解，是一段「要什么 skill」的描述或新 skill 的落点。存量 skill 的优化手术不在本命令 → `/plugin-dev:skill-optimize`。缺项用 AskUserQuestion 问一句：要写一个什么样的 skill。

## 阶段一 · 定位与取证

- Grep 项目里相近 skill 与既有约定，确认落点插件与目录名（kebab-case，目录名 = frontmatter name）。
- 确认调用形态：方法论/规范走模型自动加载，还是手动命令入口。
- 收录插件（有 upstream.json）：如实报告禁改，只做只读评审。
- 报一句判断（新写 skill 的落点与形态），不凭空推测。

## 阶段二 · 设计决策与澄清

加载 `plugin-dev:skill-design`，按其场景路由读一至五与七，拆分拿不准读九；要写 frontmatter 扩展字段读 `references/spec-and-loading.md`，多 agent 编排读 `references/patterns-and-orchestration.md` 下半。

只问用户拍板的项（AskUserQuestion，单次 ≤4 题）：

- 触发场景：用户会怎么说、什么时候该触发。
- 设计模式与调用形态：模型自动加载，还是命令手动入口。
- references 范围：哪些条件性内容进 references，哪些必读内容留正文。

能从项目现状取默认的先取证再取值，开工时报一句「我按 X 处理」。

## 阶段三 · 编写

- 产出 SKILL.md，必要时加 references。
  - description 祈使语气、正向触发前置、能力至多一句、不写工作流总结。
  - 正文祈使句，只写模型不知道的程序性知识。
  - 正文写完按 `plugin-dev:plugin-writing-style` 对照一轮，再用删句测试收尾。
  - 必读判定标准与模板留 SKILL.md 本体；条件性内容才进 references，并在决策点写触发与反触发。
- 每完成一处更新 TodoWrite。

## 阶段四 · 机检复验

三机检在本插件 `scripts/` 下。本仓开发用全路径；消费项目按插件安装目录解析：

```bash
python3 <plugin-dir>/scripts/prose-style-check.py <对象>
python3 <plugin-dir>/scripts/skill-dup-check.py <对象>
python3 <plugin-dir>/scripts/skill-vocab-check.py <对象>
```

- 有 ERROR 当场修到零；WARN 按「新写顺手收」处理。
- md 语法层：`nexusops-plugins md --check <对象>`（CLI ≥ 0.2.0），不可用则跳过并在报告标注。
- 运行时效果验证按 `claude plugin eval` 两臂消融，静态机检不替代 Δ。

## 收尾

报告第一句给结论（已写好 / 修后可过 / 还有 ERROR），随后给改动清单、机检前后数字与**下一步精确命令**（可直接粘贴 + 一行理由），如复评或发版命令。
