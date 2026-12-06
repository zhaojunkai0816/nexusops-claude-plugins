---
description: "UI 设计入口：从页面/组件/流程目标产出可落地设计规格（线框、令牌、组件/浮层、状态、文案、a11y），有设计稿时可做独立评审。当用户要「UI 设计、页面重设计、出线框与设计规格、设计系统接入」时使用。"
argument-hint: '<页面/组件/流程或设计目标，如：重设计结算页>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
disable-model-invocation: true
---

# /agile-dev:ui

主会话当设计负责人：摸现状、定范围、调度 `agile-dev:uiux-designer` 出规格，按需调 `agile-dev:uiux-reviewer` 评审。不写线框、令牌、组件规格与代码。

开工：

- TodoWrite 建阶段清单。进入 in_progress、完成 completed。
- 开跑预告决策点：是否跑 impeccable bootstrap、风格卡选择、规格确认、有图时评审返工一轮。
- 收尾给下一步精确命令：`/agile-dev:director` 落码。

## 适用判据

| 场景 | 动作 |
| --- | --- |
| 新页面 / 组件 / 流程设计，或既有界面重设计 | 走本链 |
| 要出可落地规格：线框、令牌、组件 / 浮层、响应式、状态、文案 | 走本链 |

需求未定 → `/agile-dev:design`。

## 输入

- 设计对象与目标：页面、组件、流程或设计目标。说不清 → AskUserQuestion。
- 有设计稿 / 截图 → 走 `uiux-reviewer` 独立评审。
- 无图 → 跳过评审并说明。
- impeccable bootstrap：开工问一次是否先跑，推荐跑。不跑、引擎未就绪或技能不可用才跳过，并如实标注。

## 步骤表

| # | 动作 | 产物 | 完成判据 | 按需读 |
| --- | --- | --- | --- | --- |
| 1 | 读上下文与摸现状 | 现状清单 | 令牌、组件库、目标页面已 Grep；缺需求问用户 | — |
| 2 | Bootstrap 设计上下文 | `PRODUCT.md`、`DESIGN.md`、`design-tokens.json` | 用户确认跑；缺则如实标注 | `impeccable:impeccable` |
| 3 | 定范围与落点 | 范围、交付路径 | 新建 / 重设计 / 单点明确；只出规格 | — |
| 4 | 派 designer | 设计规格 | 母题、交互面、浮层、令牌、约束、状态契约齐 | `agile-dev:uiux-designer` |
| 5 | 可选 reviewer | verdict | 有图才审；FAIL 修一轮再交 | `agile-dev:uiux-reviewer` |
| 6 | 汇总 | 报告 | 路径、结论、待确认、下一步齐 | — |

## Bootstrap

| 条件 | 动作 |
| --- | --- |
| 用户不跑 | 回退 Grep 既有令牌，标注未生成三件 |
| 跑 context | 加载 `impeccable:impeccable`，拿 `PRODUCT.md` / `DESIGN.md` 路径 |
| 缺 `PRODUCT.md` | 跑 `init`，问 1-3 个产品问题，写 PRODUCT.md，不臆造 |
| 缺 `DESIGN.md` 且有 UI | 跑 `document` 提取视觉系统，令牌落点见真相落点表 |
| 全新无 UI | `document` 不适用，跳过 |
| 有 `preset:` | 沿用，用户点名换风格才重选 |
| 缺锚 | 选预设卡、风格族或方向法，令牌落点见真相落点表 |
| 插件未装 | 跳过并如实标注，回退 Grep 既有令牌；交付说明列补装命令 |
| 重设计 | 跑 `critique` / `audit` 取 P0-P3 |
| 引擎不可用 | 跳过，回退 Grep，交付标注 |

bootstrap 由主会话执行。`agile-dev:uiux-designer` 无 Bash / Write，不越权。

## 真相落点

| 资产 | 位置 |
| --- | --- |
| 令牌 | 项目根 `design-tokens.json`；`DESIGN.md` 不复制值 |
| 状态契约 | `docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json`；草稿在 `.claude/delivery/<id>/design/ui-states.json` |
| 可执行约束 | 硬约束逐条标 `lintable` / `testable` / `review-only` |

## 定范围与落点

- 明确新建、重设计或单点改造；列出影响页面、组件、流程；记录有无设计稿 / 截图。
- 只出规格，不写代码。
- 落点按项目 `AGENTS.md`「文档落点」。
- 无约定默认会话内交付；用户要求落盘写 `.claude/delivery/<id>/design/UI-DESIGN.md`，无卡先建轻量卡。
- 设计系统产物三件：令牌、状态契约、可执行约束清单。落点见「真相落点」表。只产 prose 不算完成。

## 派 designer

传：

- 设计对象、目标、范围。
- 项目上下文：`PRODUCT.md`、`DESIGN.md`、`design-tokens.json`、既有 `ui-states.json`、组件库 / 品牌约束 / 页面现状。
- 重设计时：impeccable critique / audit 的 P0-P3。

期望产出：

- 视觉母题与理由。
- 交互面清单，含所有浮层、确认、Toast。
- 线框与布局：页面态 + 浮层态。
- 令牌与组件规格。
- 可执行约束清单：每条硬约束有执行方式，lintable 给规则意图。
- UI 状态契约：状态、条件、期望、锚点、流转 + 13 项 coverage。
- 响应式、状态机、边界态、UX 文案、a11y 自查、交接说明、待确认点。

约束：设计停在规格层，不写代码；浮层与确认必须给规格；禁原生浏览器弹窗。

## 可选评审

有设计稿 / 截图时：

- 调 `agile-dev:uiux-reviewer` 视觉模式，传设计稿 / 截图、设计规格、项目令牌。
- 要求五维评分、交互面覆盖审计、按 `ui:ui-design` 过 P0 七条、渲染 audit 证据（有可访问页面时）、分级问题。
- FAIL / CONDITIONAL_PASS 问题回 designer 修一轮；第二轮不过列问题交用户。
- 无图 → 说明「视觉评审需要图，已跳过」。

## 自查门

- 设计上下文已 bootstrap，或已如实标注跳过。
- 风格锚定已分析：有 `preset:` 锚或按方向法定向，令牌来自 `design-tokens.json`。
- designer 产出含视觉母题、交互面清单、浮层与确认规格。
- 可执行约束清单每条有执行方式，不存在「只有文档没有门」的硬约束。
- 令牌已落 `design-tokens.json`，`DESIGN.md` 无令牌值副本。
- `ui-states.json` 13 项 coverage 逐项 covered 或 n-a + 理由，按 `ui:ui-states` 校验通过，位置正确。
- 有图时 reviewer 已实际识图，P0 零命中或已处置并附证据路径。
- 没写代码、没臆造业务规则。
- 引用项目内文件用 markdown 相对链接，禁绝对路径。

## 输出

- 对用户先说结论，再给证据，再列跳过项与原因，最后列待拍板事项。
- 用户可见文本不出现 Gate 编号、规则 ID、脚本名、环境变量、内部枚举。评审结论翻成结果语言。
- 给设计规格、评审结论、待确认点与置信度。
- 待确认点逐条：问题、为什么需要决策、建议含推荐、回退。
- 有交付工作空间：UI 设计稿与评审结论路径补进 `INTENT.md` 或 `DESIGN.md`。
  - verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`。
- 无卡：评审结论与整改项需要留档时建轻量交付卡记 `DECISIONS.md`，随交付汇总告知；不写 `.claude/specs/`。
- 下一步：
  - 落码用 `/agile-dev:director` 或对应 developer。
  - 补需求用 `/agile-dev:design`。
  - 设计令牌或红线未接先跑 `/ainmm:ainmm-update`。
