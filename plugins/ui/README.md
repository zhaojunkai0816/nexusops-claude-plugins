# ui —— UI 设计方法论与资产

UI 设计方法论与资产插件：设计工艺/规格 + 设计系统 + UI 状态契约 + a11y 审查。交付链角色（`uiux-designer` / `uiux-reviewer`）与编排门控在 agile-dev 插件，本插件只提供能力与方法论。

## skill

| Skill | 管什么 |
| --- | --- |
| `ui-design`（hidden） | 设计工艺与设计规格方法：规格结构、P0 anti-slop 七条、交互面清单、浮层/响应式/状态机/UX 文案、设计交接 |
| `design-system`（hidden） | 根 `design-tokens.json` 单一真相 + 生成物漂移门（`design-tokens.mjs`）+ 设计红线 eslint（组件库/令牌外色值/原生弹窗/整页跳转/图标来源） |
| `ui-states`（hidden） | per-feature UI 状态契约：`ui-states.json` 格式、13 项 coverage、schema、示例、校验器 |
| `a11y`（hidden） | WCAG 2.2 A/AA 审查清单 + 读屏走查 + 缺陷三级分级 + 常见组件改法 |

## 边界

- **角色、编排、门控与生命周期**：`agile-dev`（`/agile-dev:ui` 入口；`uiux-designer` / `uiux-reviewer` 角色；测试设计门、逐 story 实现与评审）。
- **产品需求**：`product-design` / 产品角色；`ui-states` 只把需求落成 UI 状态契约，不写 PRD。
- **前端测试与性能**：`web`（Vitest/Testing Library、Lighthouse/bundle）。
- **审美方向 / 设计数据库 / 界面改造**：`frontend-design` / `ui-ux-pro-max` / `impeccable` / `ui-style-*`（收录插件，按需加载，内容不在本插件复制）。
- **渲染与浏览器取证**：`chrome-devtools-mcp` / `playwright-cli`。

## 依赖

UI 设计与评审角色由 `agile-dev` 提供；使用 UI/交互交付链时，项目必须同时启用 `ui`。缺 `ui` 时 UI story 停在门禁前，提示补装，不静默跳过。

## 结构

```
ui/
├── .claude-plugin/plugin.json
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
