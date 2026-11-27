---
name: ui-design
description: UI 设计工艺与设计规格方法：设计规格结构（视觉母题/交互面清单/线框/令牌与组件规格/浮层/响应式/状态机/文案/可访问性）、P0 anti-slop 七条、设计交接。当用户要「出 UI 设计规格、线框、交互设计、重设计页面、浮层/弹窗规格、响应式断点、UX 文案、设计交接」时使用。不要用于：设计令牌与设计红线（ui:design-system）、UI 状态契约（ui:ui-states）、a11y 深审（ui:a11y）、写前端代码（开发角色）。
user-invocable: false
---

# ui-design —— UI 设计工艺与设计规格

> 设计交付不是散文：每条硬约束要有执行方式（lintable / testable / review-only），令牌与状态契约要落到可执行资产。完整工艺清单与反例见 [references/design-craft.md](references/design-craft.md)。

## 一、设计规格结构（缺一不算完成）

1. **视觉母题**：一句话方向 + 与产品气质的关系（大胆构图 / 克制排版等），不写空泛形容词。
2. **交互面清单**：页面常驻面 + 全部瞬态浮层（Dialog / Sheet / Drawer / Popover / Toast / Tooltip / 右键菜单），每个浮层列打开方式、关闭路径、初始焦点/焦点归还。
3. **线框与布局**：低保真先定结构（栅格/层级/留白/视觉流），定稿后再细化高保真层级。
4. **令牌与组件规格**：令牌按 `design-tokens.json` 的 shape 交付（colors/typography/rounded/spacing/components），组件列状态与变体；令牌单一真相归 `ui:design-system`。
5. **响应式**：mobile / tablet / desktop 各自布局变化、元素隐去/折行/降级，不写「做适配」一句。
6. **状态机与边界态**：空/加载/错误/极限值/权限不足/防重复提交；按 feature 写满 `ui-states.json` 的 13 项 coverage（归 `ui:ui-states`）。
7. **UX 文案**：标签、提示、错误、空态、确认弹窗标题/正文/按钮（按钮写具体动作，不写「确定」）。
8. **可访问性**：对比度、焦点顺序、语义、键盘交互、浮层焦点陷阱；深审归 `ui:a11y`。
9. **设计交接**：给开发角色的落地说明——硬约束（令牌/结构/状态机/浮层规格/控件载体）与可等效实现项分开。

## 二、P0 anti-slop 七条（命中即不得交付）

1. 令牌外强调色（尤其默认靛蓝/紫）当主色。
2. 首屏双色「信任渐变」（紫→蓝、蓝→青、靛→粉）。
3. Emoji 当图标/头像/占位图/导航元素。
4. 标题字体与设计系统冲突。
5. 圆角卡片 + 彩色左边框叠加。
6. 编造指标（没有真实来源的「快 10 倍」「99.9% 可用」）。
7. 占位文案（`lorem ipsum`、`feature one/two/three`）。

## 三、浮层与瞬态交互

- 每个浮层和页面一样是设计对象：打开/关闭、Esc/遮罩/显式按钮三条关闭路径、嵌套层级、初始焦点与关闭后焦点归还。
- 破坏性操作二次确认；未保存离开拦截；防重复提交（提交中按钮 loading 且禁用）。
- 原生 `window.confirm/alert/prompt` 判高：不受令牌控制、与界面割裂。

## 四、边界

- 设计令牌 / 设计红线 → `ui:design-system`
- UI 状态契约 → `ui:ui-states`
- a11y 深审 → `ui:a11y`
- 审美方向 / 设计数据库 / 界面改造 → `frontend-design:frontend-design` / `ui-ux-pro-max:ui-ux-pro-max` / `impeccable:impeccable` / `ui-style-presets:style-presets`（按需加载，不复制内容）
- 视觉评审结论 → 视觉评审角色；写代码 → 前端开发角色