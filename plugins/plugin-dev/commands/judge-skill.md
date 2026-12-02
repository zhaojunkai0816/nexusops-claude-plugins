---
description: 给 skill 或插件做双轨验收打分：三机检基线 + skill-judge 单评 + 验收数字汇总，产等级与下一步命令
argument-hint: <skill 目录、SKILL.md 或插件名，如：plugins/java 或 plugins/java/skills/junit>
allowed-tools: ["Read", "Grep", "Glob", "Bash", "TodoWrite", "Skill", "Agent"]
---

# skill 双轨验收打分

对指定 skill（或插件下全部 skill）跑内容 + 格式双轨验收：三机检基线 → skill-judge 单评 → 验收数字汇总 → 下一步精确命令。评分与验收数字在 `plugin-dev:skill-judge`，手术清单在 `plugin-dev:skill-design` 的 `references/refine-playbook.md`，本命令只做编排。

**开工**：TodoWrite 建三阶段任务（机检 → 评分 → 汇总），进入置 in_progress、完成置 completed。

**对象**：$ARGUMENTS 按自由文本理解（skill 目录 / SKILL.md / 插件名皆可）。缺项用 AskUserQuestion 问一句：给哪个 skill 或插件打分。对象是收录插件（有 upstream.json）时如实报告「收录插件禁改、无法手术」，只读评测可以跑。

## 阶段一 · 格式轨（先跑，拿基线数字）

三机检在本插件 `scripts/` 下。本仓开发直接用 `plugins/plugin-dev/scripts/` 全路径；消费项目按插件安装目录解析：

```bash
python3 <plugin-dir>/scripts/prose-style-check.py <对象>
python3 <plugin-dir>/scripts/skill-dup-check.py <对象>
python3 <plugin-dir>/scripts/skill-vocab-check.py <对象>
```

- 记录每项 ERROR / WARN 数为基线。
- md 语法层：`nexusops-plugins md --check <对象>`（CLI ≥ 0.2.0）；CLI 不可用则跳过此步并在报告标注。
- 确定对象包含哪些 SKILL.md（单 skill 或插件全量），作为阶段二的评审清单。

## 阶段二 · 内容轨（skill-judge 单评）

按 `plugin-dev:skill-judge` 的单评流程逐 skill 评分：硬门五查 → 八维锚点 → 等级与改进清单，打分必须引用原文行号证据。

- 单 skill 或 ≤3 个：主会话直接评。
- 插件级批量（多于 3 个）：派子代理并行评审，1 个代理认领 1-2 个 skill（含全部 references），主会话汇总并校准口径。
- 评分开工前向用户报预估量（skill 数 × 单评耗时），不搞突然袭击。

## 阶段三 · 汇总验收（数字对表）

按 `plugin-dev:skill-judge` 的「机检闭环与验收」节逐侧判定，报告第一句给结论（能上线 / 修后可过 / 不过）：

| 侧 | 过线标准 |
| --- | --- |
| 内容 | 硬门过、加权等级 ≥ B、E 占比 > 70% |
| 格式 | 三机检零 ERROR（表格单格 WARN 允许）、`nexusops-plugins md --check` 零待修 |

报告随后给：

- 每 skill 的等级与最重的一条改进（人话，不裸报枚举）。
- 机检数字对照基线的变化。
- **收尾下一步精确命令**（可直接粘贴 + 一行理由）：
  - 有不过项 → 按 `plugin-dev:skill-design` 的 `references/refine-playbook.md` 改后复评（重跑本命令）。
  - 全过 → 发版或收录的下一步命令。
