---
description: 存量项目对表补齐（手动触发）。按项目骨架标准（project:project-scaffold）对账：扫现状 → 三分类处置（缺→补 / 漂→问 / 按需→跳）→ 确认后补齐 → 冒烟复验 → 质量度量检查 → lint 圈范围对账（条件步）→ 报告（含回退）。
argument-hint: '<对账范围或说明，如：检查后端和前端配置是否对齐团队标准>'
allowed-tools: Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /project:update —— 按项目骨架标准对账补齐

用 Skill 工具加载 `project:project-scaffold`（MANDATORY——不凭记忆），执行「二、对账」全流程。

- 不盲覆盖项目自有配置；版本漂移按迁移矩阵确认后执行，换栈迁移只识别指路。
- 收尾给对账报告与下一步精确命令（发版纪律用 `/project:version-management`）。