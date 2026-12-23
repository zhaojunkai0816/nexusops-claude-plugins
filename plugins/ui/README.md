# ui —— UI 专业能力包

UI 专业能力插件：四个独立专业能力 skill（日常 UI 设计标准、设计系统治理、独立 UI 评审、无障碍）。不依赖其他插件即可使用，也可被其他插件或流程按需加载；不提供面向用户的 command 或路由入口。

## skill

| Skill | 管什么 |
| --- | --- |
| `ui-design`（hidden） | 日常 UI 设计标准：母题、版式骨架、交互面清单、浮层/响应式/状态设计/UX 文案、设计交接 |
| `design-system`（hidden） | 设计系统初始化、重构与治理：根 `design-tokens.json` 单一真相 + 生成物漂移门（`design-tokens.mjs`）+ 设计红线 eslint + 存量迁移 |
| `ui-review`（hidden） | 独立 UI 评审：视觉、交互、还原度、状态覆盖与渲染取证、分级判定；只审不改；质量判据在 `references/design-criteria.md` |
| `a11y`（hidden） | WCAG 2.2 A/AA 审查清单 + 读屏走查 + 缺陷三级分级 + 常见组件改法 |

## 职责边界

- **日常 UI 设计**：`ui-design`，使用项目已有设计系统与组件库；不做设计系统初始化/重构。
- **设计系统建设与治理**：`design-system`；由调用方按其专项流程触发，不作为日常页面设计的必经步骤。
- **质量评审与判定**：`ui-review`；独立判断设计与实现是否通过。
- **无障碍专项**：`a11y`。
- **状态契约**：属于调用方交付流程，本插件不定义其 schema、存储与校验。
- **令牌真相**：项目根 `design-tokens.json` 是唯一值真相；`DESIGN.md` 只留视觉母题、方向、`preset:` 锚与版式决策，不复制令牌值。

## 依赖

本插件不依赖其他插件即可独立使用。

## 结构

```
ui/
├── .claude-plugin/plugin.json
├── skills/
│   ├── ui-design/
│   ├── design-system/
│   │   ├── references/design-tokens.md / design-lint.md
│   │   └── scripts/design-tokens.mjs
│   ├── ui-review/
│   │   └── references/design-criteria.md
│   └── a11y/
│       └── references/wcag-aa-checklist.md / screen-reader-walkthrough.md
└── tests/
    └── design-tokens.test.mjs
```
