# ui —— UI 专业能力插件

UI 专业能力插件：统一入口 `ui` + 五个专业能力 skill（设计工艺与规格、设计系统与令牌、UI 状态契约、独立视觉评审、无障碍审查）。可独立使用，也可被 `agile-dev`、`better-project` 等流程插件按需调用；流程角色与阶段门在调用方。

## skill

| Skill | 管什么 |
| --- | --- |
| `ui` | 公开统一入口：识别 UI 任务、读项目现状、按需路由专业能力并汇总结果 |
| `ui-design`（hidden） | 设计工艺与设计规格方法：母题、版式骨架、交互面清单、浮层/响应式/状态机/UX 文案、设计交接 |
| `design-system`（hidden） | 根 `design-tokens.json` 单一真相 + 生成物漂移门（`design-tokens.mjs`）+ 设计红线 eslint + 设计资产现状识别与迁移 |
| `ui-states`（hidden） | UI 状态契约：`ui-states.json` 格式、13 项 coverage、schema、示例、校验器；路径由调用方指定 |
| `ui-review`（hidden） | 独立 UI 评审：视觉、交互、还原度、状态覆盖与渲染取证；只审不改 |
| `a11y`（hidden） | WCAG 2.2 A/AA 审查清单 + 读屏走查 + 缺陷三级分级 + 常见组件改法 |

质量评审判据（P0 anti-slop、操作面专项、版式拓扑硬检、P1/P2）在 `skills/ui-review/references/design-criteria.md`，归 `ui-review` 独有，不跨 skill 共享。

## 使用方式

- **独立使用**：`/ui:ui <任务>`，例如「初始化当前项目的设计系统」「重设计订单列表页并出规格」「评审这个页面的视觉质量」。
- **被编排调用**：`agile-dev` 的 `uiux-designer` / `uiux-reviewer` 角色直接调用 `ui:ui-design`、`ui:ui-review`、`ui:ui-states` 等专业 skill；调用方不改变专业执行标准，UI 能力不要求调用方的工作项或交付卡。
- **其他调用方**：`better-project` 前端脚手架调用 `ui:design-system`；其他专项工作流可直接消费对应专业能力。

## 边界

- **设计令牌真相**：项目根 `design-tokens.json` 是唯一值真相；`DESIGN.md` 只留视觉母题、方向、`preset:` 锚与版式决策，不复制令牌值。
- **UI 状态契约**：路径由调用方指定，独立使用默认项目根 `ui-states.json`；`feature` / `stories` / `source` / `ac` 是可选集成字段。
- **外部增强能力**：审美方向 / 设计数据库 / 界面改造 / 风格预设走 `frontend-design` / `ui-ux-pro-max` / `impeccable` / `ui-style-presets`（收录插件，按需调用，不复制内容）；组件库能力走 `shadcn` / `antd`；渲染与浏览器取证走 `chrome-devtools-mcp` / `playwright-cli`。详见 `skills/ui/references/capability-catalog.md`。
- **产品需求**：`product-design`；`ui-states` 只把需求落成 UI 状态契约，不写 PRD。
- **前端测试与性能**：`web`（Vitest/Testing Library、Lighthouse/bundle）。

## 依赖

本插件不依赖其他插件即可独立使用。`agile-dev` 在 UI 交付链中依赖本插件；缺 `ui` 时 UI story 停在门禁前，提示补装，不静默跳过。

## 结构

```
ui/
├── .claude-plugin/plugin.json
├── skills/
│   ├── ui/                     # 公开入口 + capability-catalog / collaboration-rules
│   ├── ui-design/
│   ├── design-system/
│   │   ├── references/design-tokens.md / design-lint.md
│   │   └── scripts/design-tokens.mjs
│   ├── ui-states/
│   │   ├── references/ui-states.md
│   │   ├── schemas/ui-states.schema.json
│   │   ├── examples/ui-states.example.json
│   │   └── scripts/ui-states.mjs
│   ├── ui-review/
│   │   └── references/design-criteria.md
│   └── a11y/
│       └── references/wcag-aa-checklist.md / screen-reader-walkthrough.md
└── tests/
    ├── design-tokens.test.mjs
    └── ui-states.test.mjs
```
