# ui —— UI 设计能力

UI 设计与评审能力插件：角色 + 设计工艺 + 设计系统 + UI 状态契约 + a11y 审查。编排与门控由交付编排插件负责，本插件只提供能力与方法论。

## 角色

- `@ui:uiux-designer` —— UI/交互设计：交互流程、线框布局、设计系统、状态机/边界态、文案、可访问性；产出设计规格与 `ui-states` 内容。
- `@ui:uiux-reviewer` —— 独立视觉评审（识图 + 还原度 + 交互面覆盖）与 a11y 深审（WCAG 2.2 A/AA + 键盘/读屏）；只给结论，不改设计不改码。

## skill

| Skill | 管什么 |
| --- | --- |
| `ui-design`（hidden） | 设计工艺与设计规格方法：规格结构、P0 anti-slop 七条、交互面清单、浮层/响应式/状态机/UX 文案、设计交接 |
| `design-system`（hidden） | 根 `design-tokens.json` 单一真相 + 生成物漂移门（`design-tokens.mjs`）+ 设计红线 eslint（组件库/令牌外色值/原生弹窗/整页跳转/图标来源） |
| `ui-states`（hidden） | per-feature UI 状态契约：`ui-states.json` 格式、13 项 coverage、schema、示例、校验器 |
| `a11y`（hidden） | WCAG 2.2 A/AA 审查清单 + 读屏走查 + 缺陷三级分级 + 常见组件改法 |

## 边界

- **编排、门控与生命周期**：交付编排插件（UI 设计入口、测试设计门、逐 story 实现与评审）。
- **产品需求**：`product-design` / 产品角色；`ui-states` 只把需求落成 UI 状态契约，不写 PRD。
- **前端测试与性能**：`web`（Vitest/Testing Library、Lighthouse/bundle）。
- **审美方向 / 设计数据库 / 界面改造**：`frontend-design` / `ui-ux-pro-max` / `impeccable` / `ui-style-*`（收录插件，按需加载，内容不在本插件复制）。
- **渲染与浏览器取证**：`chrome-devtools-mcp` / `playwright-cli`。

## 依赖

使用 UI/交互交付链时，项目必须同时启用 `ui`；缺 `ui` 时 UI story 停在门禁前，提示补装，不静默跳过。

## 结构

```
ui/
├── .claude-plugin/plugin.json
├── agents/
│   ├── uiux-designer.md
│   └── uiux-reviewer.md
├── skills/
│   ├── ui-design/
│   │   ├── SKILL.md
│   │   └── references/design-craft.md
│   ├── design-system/
│   │   ├── SKILL.md
│   │   ├── references/design-tokens.md / design-lint.md
│   │   └── scripts/design-tokens.mjs
│   ├── ui-states/
│   │   ├── SKILL.md
│   │   ├── references/ui-states.md
│   │   ├── schemas/ui-states.schema.json
│   │   ├── examples/ui-states.example.json
│   │   └── scripts/ui-states.mjs
│   └── a11y/
│       ├── SKILL.md
│       └── references/wcag-aa-checklist.md / screen-reader-walkthrough.md
└── tests/
    ├── design-tokens.test.mjs
    └── ui-states.test.mjs
```