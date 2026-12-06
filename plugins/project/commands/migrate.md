---
description: 存量项目工程标准对账与迁移（手动入口）：按 project-scaffold 的 references 标准扫项目现状，缺项补齐、版本漂移迁移、注释门与 lint 圈范围补齐、质量度量 CLI 检查，冒烟复验出对账报告。当用户要「存量项目对表标准、补齐配置、配置体检、版本落后要不要升、工具链迁移（black 换 ruff 等）、老项目上车对骨架、质量门补齐」时使用。
argument-hint: <对账范围，如：全部部件 / 仅后端 Python / 仅前端>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
disable-model-invocation: true
---

# /project:migrate —— 存量项目工程标准对账与迁移

把存量项目对齐团队工程标准的手动入口。流程、判定与交互纪律全在 `project:project-scaffold`：加载该 skill，按其「二、对账」执行；涉及版本 / 工具链迁移按「五、版本基线迁移矩阵」，本命令不复述流程。

- 开跑用 TodoWrite 按 skill「二、对账」的步骤建任务清单。
  - 步骤：确认范围 → 扫现状 → 逐项对表 → 确认后补齐 → 冒烟复验 → 质量度量 CLI → lint 圈范围 → 报告。
  - 进入某阶段置 in_progress，完成即置 completed。
- `$ARGUMENTS` 当对账范围理解（如「仅后端 Python」「全部部件」），缺省 = 全部部件，开工报一句。
- skill 内的交互纪律照 skill 执行：缺项 / 版本漂移确认后动。
  - 形态 / 换栈偏移只识别不实施，指路 architect 或 `/agile-dev:director`。
  - 收尾出对账报告（分类计数 + 补齐清单 + 冒烟证据 + 保留偏离含理由与复评期限）。
