---
description: "当用户要「项目级 UI 专项审计、整套界面质量检查、无障碍专项检查、真实页面走查」时使用。一次性专项，区别于 Feature 级常规评审。"
argument-hint: '<审计范围或页面，如：全部后台页面 / 只查无障碍>'
allowed-tools: Skill, Read, Grep, Glob, Bash, Write, Agent, TodoWrite, AskUserQuestion
---

# /agile-dev:ui-audit

主会话当审计组织者：确定范围与证据，调度 `ui:ui-review`、`ui:a11y` 与浏览器工具做项目级 UI 专项审计，产出问题清单与结论。只审不改；修复另走 `/agile-dev:ui` 或 `/agile-dev:quick`。

## 开工

用 TodoWrite 建阶段清单。向用户预告审计范围（页面/路由/断点/亮暗/是否含无障碍与真实交互）与只读约定。

## 流程

| 阶段 | 做什么 | 完成标准 |
| --- | --- | --- |
| 定范围 | 列出要审的页面、路由、断点、主题与是否含完整业务流程 | 用户确认范围 |
| 收集证据 | 用 `playwright-cli` 或 `chrome-devtools` 截真实页面（1440/1024/768/390、亮暗两套）；必要时 `webapp-testing` 走完整流程 | 截图路径、未跑项与原因齐 |
| 视觉与交互评审 | 加载 `ui:ui-review`，按项目参考板/`DESIGN.md`/`design-tokens.json` 与契约逐页评审 | 问题分级、证据与修复建议齐 |
| 无障碍评审 | 需要时加载 `ui:a11y` 做 WCAG、键盘与读屏走查 | 缺陷分级与条款号齐 |
| 性能取证 | 需要时调 `performance` 或浏览器性能取证 | 指标与阈值明确 |
| 汇总 | 合并同类问题、标优先级与涉及页面 | 得出项目级结论与下一批修复建议 |

## 边界

- 只审不改：不直接修改页面与设计资产；修复建议列清文件、组件与改法。
- 常规 Feature 评审由 `/agile-dev:ui` 的 `uiux-reviewer` 负责，本命令只做用户主动发起的项目级审计。
- 外部工具不可用时记 `SKIP(未验: 工具不可用)`，不得把静态检查当实测通过。

## 输出

- 结论先行：项目级 UI 健康结论 + 高危问题数。
- 分级问题清单：位置、问题、证据路径、影响、修复建议。
- 未验项与原因。
- 报告落 `.claude/reports/ui/<YYYYMMDD>-ui-audit.md`；下一步修复用 `/agile-dev:ui` 或 `/agile-dev:quick`。
