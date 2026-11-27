---
description: 新建项目骨架（手动触发）。按项目骨架标准（project:project-scaffold）初始化：确认部件与技术栈 → 逐项确认版本基线 → 落骨架与必配基础组件 → 冒烟 → 质量度量检查 → 全局架构篇（料齐才产）→ 交接。只落骨架，不写业务代码。
argument-hint: '<项目名或一段说明，如：新建一个 Java + React 电商项目>'
allowed-tools: Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /project:new —— 按项目骨架标准新建项目

用 Skill 工具加载 `project:project-scaffold`（MANDATORY——不凭记忆），执行「一、新建」全流程。不裁剪 AskUserQuestion 确认步骤（禁瞎猜栈、禁默认暗落版本）。

- 项目根默认当前工作目录；用户给了名称或路径按用户的。
- 已有构建文件或源码目录 → 先问是否仍按新建重建（默认否）；否则转 `/project:update` 对账。
- 收尾给下一步精确命令：`/ainmm:initialize`（AI 上下文）、`/agile-dev:director`（需求交付）。