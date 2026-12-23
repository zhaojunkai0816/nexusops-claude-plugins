# ADR：UI 专业能力与敏捷交付流程的职责边界

- 日期：2026-12-23
- 状态：已采纳
- 范围：`plugins/ui`、`plugins/agile-dev`、`plugins/better-project` 的 UI 相关边界

## 背景

`plugins/ui` 只有四个隐藏 skill、没有用户入口；`ui-design`、`uiux-designer`、`uiux-reviewer` 三处各存一份设计/评审判据；`ui-states` 把 Agile Dev 的 `features/<epic>/<feature>/` 路径与 `feature` / `source` 必填写进 schema；`better-project` 脚手架硬依赖 `ui:design-system` 却未在 manifest 声明 `ui`。

## 决策

| 决策项 | 裁定 |
| --- | --- |
| UI 专业能力 Owner | `ui` 插件：设计工艺、设计系统/令牌、状态契约、独立评审、a11y |
| UI 流程 Owner | `agile-dev`：`/agile-dev:ui`、`uiux-designer` / `uiux-reviewer` 角色、阶段门与交付记录 |
| 依赖方向 | `agile-dev → ui`、`better-project → ui`；`ui` 不依赖任何流程插件 |
| UI skill 集合 | 公开入口 `ui` + 隐藏专业 skill `ui-design`、`design-system`、`ui-states`、`ui-review`、`a11y`；不建 `ui-foundation` / `ui-workflow` / `ui-skill-selection` |
| 评审判据 | P0 anti-slop、操作面专项、版式拓扑硬检、P1/P2 唯一一份在 `plugins/ui/skills/ui-review/references/design-criteria.md`，归 `ui-review` 独有，不跨 skill 共享 |
| 令牌真相 | 项目根 `design-tokens.json` 是唯一值真相；`DESIGN.md` 只留母题/方向/`preset:` 锚/版式决策；预设卡与参考板只作值来源 |
| 状态契约 | 路径由调用方指定，独立使用默认项目根 `ui-states.json`；`feature` / `stories` / `source` / `ac` 为可选集成字段，向 Agile Dev 流程保留 |
| 外部能力 | 收录插件按需调用不复制；`impeccable` 与 `ui-ux-pro-max` 不得成为 UI 任务强制前置；`ui-style-presets` 只作值来源，写入经 `design-system` |
| Agile Dev 角色 | 保留 `uiux-designer` / `uiux-reviewer` / `/agile-dev:ui`，只保留流程职责与委派，专业方法交 `ui` 插件 |
| Agent 数量合并 | 本轮不做 17→10 合并，另案评估 |

## 后果

- `ui` 可独立使用或被任意流程调用；调用方不改变专业执行标准。
- `agile-dev` 的 UI 角色文件只保留输入输出、调用与门控映射，不再持有判据副本。
- 判据调整只改 `plugins/ui/skills/ui-review/references/design-criteria.md` 一处。
