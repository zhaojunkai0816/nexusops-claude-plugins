---
name: a11y-audit-method
description: 可访问性审查执行方法：WCAG 2.2 A/AA 全量审查清单（按 POUR 四原则组织，每条带 good/bad 对照）+ 读屏走查（VoiceOver/NVDA 命令与走查脚本）+ 缺陷分级（critical/serious/moderate）+ 常见组件改法（模态焦点陷阱/live region/标签页/表单错误）。当要对照 WCAG 审查页面或组件、修复 a11y 缺陷、做读屏走查、验证 ARIA 实现时使用。agile-dev:accessibility-specialist 深审时跨插件加载的执行清单。不要用于：视觉设计工艺、代码工程质量审查、性能优化。
user-invocable: false
---

# a11y-audit-method —— WCAG 审查执行清单

本 skill 是 a11y 审查的**可执行检查清单**（独立可用；agile-dev:accessibility-specialist 深审时也按它执行）：先按 POUR 四原则逐条核 WCAG 2.2 A/AA，再做读屏关键路径走查，最后按严重度分级出缺陷。完整逐条清单见 references——**审查时必须打开对照，不凭记忆**。

## 一、审查流程

1. **自动检查打底**：chrome-devtools MCP 的 a11y 审查/lighthouse 由**主会话代跑**（覆盖约 30-50% 问题），结果随 prompt 投喂给你——agent 工具集不含 MCP 工具，自己调不到；主会话未投喂则跳过本步，直接从人工核开始（初筛覆盖损失如实注明）。
2. **POUR 逐条人工核**：打开 [wcag-aa-checklist.md](references/wcag-aa-checklist.md)，按 Perceivable → Operable → Understandable → Robust 顺序逐条核，每条记录 过/不过/不适用。
3. **键盘走查**：纯键盘过一遍主路径（Tab/Shift+Tab/Enter/Space/Esc/方向键）——焦点可达、顺序合理、指示可见、模态陷阱、无死角。
4. **读屏走查**：按 [screen-reader-walkthrough.md](references/screen-reader-walkthrough.md) 的脚本走关键路径（本机有什么读屏用什么，macOS 用 VoiceOver）——页面加载播报、地标/标题导航、表单标签与错误、动态更新播报。
5. **分级出报告**：按下面分级给每条缺陷定级，附 WCAG 条款号 + good/bad 对照改法。

## 二、缺陷分级

- **Critical（block）**：功能性图片无替代文本 / 交互元素键盘不可达 / 表单无 label / 键盘陷阱 / 自动播放媒体无控制——读屏或键盘用户**完全不可用**。
- **Serious（request_changes）**：对比度不足 / 无 skip link / 自定义组件不可访问 / 页面无标题 / 焦点指示不可见——特定群体**严重受阻**。
- **Moderate（suggestion）**：缺 lang 属性 / 链接文本不明 / 缺地标 / 标题层级跳级——体验差但有绕过路径。

## 三、核心原则速查（POUR）

| 原则 | 问的问题 | 代表条款 |
| --- | --- | --- |
| Perceivable 可感知 | 内容能被感知吗？ | 1.1.1 非文本替代 / 1.3.1 信息与关系 / 1.4.3 对比度 |
| Operable 可操作 | 界面能被操作吗？ | 2.1.1 键盘 / 2.4.7 焦点可见 / 2.4.1 绕过区块 |
| Understandable 可理解 | 内容能被理解吗？ | 3.3.1 错误标识 / 3.3.2 标签或说明 / 3.2.3 一致导航 |
| Robust 健壮 | 辅助技术可用吗？ | 4.1.2 名称/角色/值 / 4.1.3 状态消息 |

## 四、审查纪律

- **语义 HTML 优先**：原生标签能解决的绝不上 ARIA（no ARIA better than bad ARIA）；每个自定义 role 都要问「为什么不用原生元素」。
- **自动检查 ≠ 通过**：自动工具抓不全焦点顺序、读屏体验、语义合理性——键盘+读屏走查是必做项。
- **不只走 happy path**：错误态、加载态、空态、模态、动态更新都要过——读屏问题一半在动态内容。
- **改法可执行**：每条缺陷给到「改哪个元素、用什么标签/属性/结构」的粒度，优先复用项目既有 a11y 封装（Grep 过的 focus trap / aria 组件）。

## 五、常见组件改法索引

详见 [screen-reader-walkthrough.md](references/screen-reader-walkthrough.md) 「常见组件模式」：模态（role=dialog + 焦点陷阱 + 关闭还焦）、live region（role=status polite / role=alert assertive）、标签页（tablist/tab/tabpanel + 方向键导航）、图标按钮（aria-label + svg aria-hidden）。
