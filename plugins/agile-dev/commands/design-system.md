---
description: "当用户要「设计系统初始化、建设、重构、优化与治理」时使用。一次性专项，不走日常页面设计流程。"
argument-hint: '<建设或治理目标，如：从零建设 / 重构 Token / 统一组件规范>'
allowed-tools: Skill, Read, Write, Edit, Grep, Glob, Bash, Agent, TodoWrite, AskUserQuestion
---

# /agile-dev:design-system

主会话当专项负责人：识别项目现状与建设目标，调度 `ui:design-system` 等专业能力完成设计系统建设、重构或治理，最后用 `ui:ui-review` 验收。本入口只做专项编排与落盘，不抄设计系统专业方法。

## 开工

先用 Skill 工具加载 `agile-dev:agile-delivery-flow`。用 TodoWrite 建阶段清单。

向用户预告要拍板的点：目标是从零建设 / 重构 / 优化 / 审计、是否沿用已有品牌资产、是否替换现有 Token、验收范围；重操作前给预估面。

## 流程

| 阶段 | 做什么 | 完成标准 |
| --- | --- | --- |
| 摸现状 | 读 `PRODUCT.md`、`DESIGN.md`、`design-tokens.json`、组件库、现有 eslint 与页面现状 | 已有资产与缺口如实列出 |
| 定范围 | 明确建设 / 重构 / 优化 / 治理范围与不动的部分 | 用户确认范围与取舍 |
| 识别输入 | 按需调 `impeccable:impeccable` 的 `init` / `document` / `extract`、`ui-style-presets:style-presets`、`ui-ux-pro-max`、组件库 skill | 提取结果只作输入，不直接覆盖项目标准 |
| 设计系统落地 | 加载 `ui:design-system`，按它的令牌、生成物、设计红线与迁移方法执行 | 令牌唯一真相落 `design-tokens.json`；`DESIGN.md` 不复制值 |
| 工程接线 | 落 `scripts/design-tokens.mjs`、`tokens:generate` / `tokens:check`、`eslint.design-rules.mjs` 或 `@shadcn/lint` | 机检命令可跑通 |
| 验收 | 调 `ui:ui-review` 评审产物；跑 tokens check 与设计红线 lint | 结论与未跑项如实记录 |

## 边界

- 不修改页面业务代码；页面实现与逐页迁移走正常开发流程。
- `impeccable` 的 `document` 生成内容不得直接覆盖 NexusOps 约定：视觉值统一落 `design-tokens.json`，`DESIGN.md` 只留母题、方向、`preset:` 锚与版式决策。
- 外部能力未安装时按 `ui:design-system` 的降级路径继续并如实标注，不阻断。
- 复用项目已有组件库与品牌规范，不另起一套。

## 输出

- 先说结论，再列改动文件与验证结果，最后给待确认项与下一步（如 `/agile-dev:ui` 开始页面设计、`/agile-dev:ui-audit` 做项目审计）。
- 报告落 `.claude/reports/ui/<YYYYMMDD>-design-system.md`（或项目约定的报告目录）。
