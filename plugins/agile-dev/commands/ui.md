---
description: "UI 设计入口：从页面/组件/流程目标产出可落地设计规格（线框、令牌、组件/浮层、状态、文案、a11y），有设计稿时可做独立评审。当用户要「UI 设计、页面重设计、出线框与设计规格、设计系统接入」时使用。"
argument-hint: '<页面/组件/流程或设计目标，如：重设计结算页>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /agile-dev:ui

主会话当设计负责人。你负责摸现状、定范围、调度 `agile-dev:uiux-designer` 出规格，按需调 `agile-dev:uiux-reviewer` 评审。你不写线框、令牌、组件规格和代码。

## 开工先做

先用 Skill 工具加载 `agile-dev:agile-delivery-flow`。

1. 用 TodoWrite 建阶段清单。
2. 向用户预告要拍板的点：是否跑 impeccable bootstrap、选哪张风格卡、规格要不要确认、有图时评审返工一轮。
3. 收尾给下一步：`/agile-dev:director` 落码。

## 什么情况走这条链

| 情况 | 动作 |
| --- | --- |
| 新页面、组件、流程设计，或既有界面重设计 | 走本链 |
| 要出可落地规格：线框、令牌、组件或浮层、响应式、状态、文案 | 走本链 |
| 需求还没定 | 转 `/agile-dev:design` |

- 设计对象或目标说不清，就问用户。
- 有设计稿或截图，走 `uiux-reviewer` 独立评审。没有图就跳过评审，并在报告里说明。
- impeccable bootstrap：开工问一次要不要先跑，推荐跑。用户不跑、引擎没就绪或技能不可用，才跳过，并如实标注。

## 步骤

1. 读上下文，摸现状。 完成标准：令牌、组件库、目标页面都 Grep 过；缺需求就问用户。
2. Bootstrap 设计上下文。 产物是 `PRODUCT.md`、`DESIGN.md`、`design-tokens.json`。完成标准：用户确认跑过；缺的如实标注。读 `impeccable:impeccable`。
3. 定范围与落点。 完成标准：明确是新建、重设计还是单点改造；只出规格。
4. 派 designer。 产物是设计规格。完成标准：母题、交互面、浮层、令牌、约束、状态契约齐。读 `agile-dev:uiux-designer`。
5. 可选 reviewer。 产物是 verdict。完成标准：有图才审；FAIL 修一轮再交。读 `agile-dev:uiux-reviewer`。
6. 汇总。 产物是报告。完成标准：路径、结论、待确认、下一步齐。

## Bootstrap

- 用户不跑：回退到 Grep 既有令牌，标注没生成那三件。
- 跑 context：加载 `impeccable:impeccable`，拿到 `PRODUCT.md` 和 `DESIGN.md` 的路径。
- 缺 `PRODUCT.md`：跑 `init`，问 1 到 3 个产品问题，写 PRODUCT.md，不臆造。
- 缺 `DESIGN.md`，但有 UI：跑 `document` 提取视觉系统，令牌落点见「真相落点」。
- 全新项目，还没有 UI：`document` 不适用，跳过。
- 已有 `preset:`：沿用。用户点名换风格才重选。
- 缺锚：选预设卡、风格族或方向法，令牌落点见「真相落点」。
- 插件没装：跳过并如实标注，回退到 Grep 既有令牌。交付说明里给补装命令。
- 重设计：跑 `critique` 或 `audit`，拿 P0 到 P3。
- 引擎不可用：跳过，回退 Grep，交付时标注。

bootstrap 由主会话执行。`agile-dev:uiux-designer` 没有 Bash 和 Write，不能越权。

## 真相落点

- 令牌：放项目根 `design-tokens.json`。`DESIGN.md` 不复制值。
- 状态契约：放 `docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json`。草稿放 `.claude/delivery/<id>/design/ui-states.json`。
- 可执行约束：每条硬约束标成 `lintable`、`testable` 或 `review-only`。

## 定范围与落点

- 明确是新建、重设计还是单点改造。列出影响的页面、组件、流程。记录有没有设计稿或截图。
- 只出规格，不写代码。
- 落点按项目 `AGENTS.md` 的「文档落点」。
- 没有约定时，默认在会话内交付。用户要求落盘，就写 `.claude/delivery/<id>/design/UI-DESIGN.md`。没有卡就先建轻量卡。
- 设计系统要产三件：令牌、状态契约、可执行约束清单。落点见「真相落点」表。只产 prose 不算完成。

## 派 designer

传这些输入：

- 设计对象、目标、范围。
- 项目上下文：`PRODUCT.md`、`DESIGN.md`、`design-tokens.json`、既有 `ui-states.json`、组件库、品牌约束、页面现状。
- 重设计时，附 impeccable critique 或 audit 的 P0 到 P3。

要求这些产出：

- 视觉母题和理由。
- 交互面清单，含所有浮层、确认、Toast。
- 线框和布局：页面态加浮层态。
- 令牌和组件规格。
- 可执行约束清单：每条硬约束有执行方式。lintable 的给规则意图。
- UI 状态契约：状态、条件、期望、锚点、流转，加 13 项 coverage。
- 响应式、状态机、边界态、UX 文案、a11y 自查、交接说明、待确认点。

约束：设计停在规格层，不写代码。浮层和确认必须给规格。禁原生浏览器弹窗。

## 可选评审

有设计稿或截图时：

- 调 `agile-dev:uiux-reviewer` 的视觉模式，传设计稿或截图、设计规格、项目令牌。
- 要求五维评分、交互面覆盖审计、按 `ui:ui-design` 过 P0 七条、渲染 audit 证据、分级问题。
- PASS 就通过。CONDITIONAL_PASS 或 FAIL，回 designer 修一轮。第二轮仍不过，列问题交用户。
- 有图但评审工具不可用，记 `SKIP(未验: 原因)`，不算通过。
- 没有图，说明「视觉评审需要图，已跳过」。

## 自查门

逐条过，任一不过就返工。

- 设计上下文已 bootstrap，或已如实标注跳过。
- 风格锚定已分析：有 `preset:` 锚，或按方向法定向。令牌来自 `design-tokens.json`。
- designer 产出有视觉母题、交互面清单、浮层和确认规格。
- 可执行约束清单每条有执行方式。没有「只有文档没有门」的硬约束。
- 令牌已落 `design-tokens.json`，`DESIGN.md` 没有令牌值副本。
- `ui-states.json` 的 13 项 coverage 逐项 covered 或 n-a 加理由。按 `ui:ui-states` 校验通过，位置正确。
- 有图时 reviewer 已实际识图。P0 零命中，或已处置并附证据路径。
- 没写代码，没臆造业务规则。站内文件用相对链接，禁绝对路径。

## 输出

- 先说结论，再给证据，再列跳过项和原因，最后列待拍板事项。
- 用户能看到的文字不出现内部代号。评审结论翻成结果语言。
- 给设计规格、评审结论、待确认点、置信度。待确认点逐条写：问题、为什么需要决策、建议含推荐、回退。
- 有交付工作空间时，把 UI 设计稿和评审结论的路径补进 `INTENT.md` 或 `DESIGN.md`。verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`。
- 没有卡时，需要留档就建轻量交付卡，记 `DECISIONS.md`。
- 下一步：落码用 `/agile-dev:director` 或对应 developer。补需求用 `/agile-dev:design`。令牌或红线没接上，先跑项目更新入口。
