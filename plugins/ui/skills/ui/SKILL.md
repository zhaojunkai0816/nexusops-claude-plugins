---
name: ui
description: "UI 专业能力统一入口：识别 UI 任务并路由到设计、设计系统、状态契约、独立评审与无障碍能力。当用户要做「UI 设计、页面重设计、设计系统初始化、设计令牌、UI 状态契约、UI 视觉评审、无障碍审查、组件库 UI 接入」或直接委托 UI 任务时使用。"
user-invocable: true
---

# ui —— UI 专业能力入口

按任务识别需要哪些 UI 专业能力，只加载当前需要的 skill，组织执行顺序并汇总结果。不管理 Story、Feature、交付卡或阶段门；外部 agent 已知要用哪个专业 skill 时可直接调用，不必经过本入口。

## 能力路由

| 用户任务 | 必需能力 | 条件能力 |
| --- | --- | --- |
| 新页面设计 | `ui-design` | `design-system`、`ui-states` |
| 页面重设计 | `ui-design` | `design-system`、`ui-states`、`frontend-design` |
| 设计系统初始化 / Token 调整 | `design-system` | `ui-design` |
| 交互状态建模 | `ui-states` | `ui-design` |
| UI 视觉评审 | `ui-review` | `a11y` |
| 无障碍专项评审 | `a11y` | `ui-review` |
| 已有页面局部优化 | `ui-design` | `ui-review` |
| 组件库 API / 接入 | 对应组件库能力 | `design-system` |

完整能力清单与外部收录能力见 [capability-catalog](references/capability-catalog.md)；协作顺序、冲突优先级与交接规则见 [collaboration-rules](references/collaboration-rules.md)。

## 流程

1. 识别任务类型、范围与是否需要出规格还是只做评审。
2. 读项目现状：`DESIGN.md`、`design-tokens.json`、既有 `ui-states.json`、组件库与页面现状；缺失不影响开工，由对应能力判断是否初始化。
3. 按路由表加载专业能力，按协作规则组织顺序与交接；不一次性加载全部能力。
4. 汇总结果，说明未完成项、未验项与下一步。

## 边界

- 专业方法与评审判据在五个专业 skill 里，本入口不重写设计、状态、评审或 a11y 方法。
- 不管理项目工作项、交付状态与阶段门；这些归调用方流程。
- 外部能力只作按需增强，不复制其正文，不让外部能力成为所有任务的强制前置。
- 令牌唯一真相是项目根 `design-tokens.json`，`DESIGN.md` 不存令牌值。
