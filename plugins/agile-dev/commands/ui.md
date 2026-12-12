---
description: "当用户要「UI 设计、页面重设计、出线框与设计规格、设计系统接入」时使用。"
argument-hint: '<页面/组件/流程或设计目标，如：重设计结算页>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /agile-dev:ui

主会话当设计负责人。摸现状、定参考板、调度 `agile-dev:uiux-designer` 出规格，按需调 `agile-dev:uiux-reviewer` 评审。不写线框、令牌、组件规格和代码。

## 开工

先用 Skill 工具加载 `agile-dev:agile-delivery-flow`。

1. 用 TodoWrite 建阶段清单。
2. 向用户预告要拍板的点：是否跑 impeccable bootstrap、选哪张风格卡、参考板用哪几个产品、规格要不要确认、实现后视觉验收由谁做。
3. 收尾给下一步：规格确认后 `/agile-dev:director` 落码；用户要求直接落码时，落码后必须补实现后视觉验收。

## 流程总览

| 阶段 | 产物 | 完成标准 |
| --- | --- | --- |
| 摸现状 | 令牌、组件库、页面现状 | 令牌、组件库、目标页面都 Grep 过；缺需求就问 |
| Bootstrap | `PRODUCT.md`、`DESIGN.md`、`design-tokens.json` | 用户确认跑过；缺的如实标注 |
| 参考板 | `REFERENCE.md` | 2 到 3 个真实产品内界面，写到列表形态/密度/页头/表单/浮层 |
| 定范围与落点 | 范围、落点、真相落点 | 明确新建 / 重设计 / 单点改造；只出规格 |
| 派 designer | 设计规格 | 参考板、版式骨架决策表、母题、交互面、浮层、令牌、约束、状态契约齐 |
| 规格评审 | verdict | 只判规格；CONDITIONAL_PASS 不落码 |
| 实现后视觉验收 | verdict | 有 after 渲染截图；对照参考板；PASS 才能说完成 |
| 自查与输出 | 报告 | 自查门全过；路径、结论、待确认、下一步齐 |

## 适用范围

| 情况 | 动作 |
| --- | --- |
| 新页面、组件、流程设计，或既有界面重设计 | 走本链 |
| 要出可落地规格：线框、令牌、组件或浮层、响应式、状态、文案 | 走本链 |
| 需求还没定 | 转 `/agile-dev:design` |

- 设计对象或目标说不清，就问用户。
- 这里的「图」指设计稿或实现后渲染截图；现状截图只作基线，不作评审通过依据。
- impeccable bootstrap：开工问一次要不要先跑，推荐跑。用户不跑、引擎没就绪或技能不可用，才跳过，并如实标注。

## 摸现状

读上下文，摸现状：令牌、组件库、目标页面都 Grep 过；缺需求就问用户。

## Bootstrap

- 方法：读 `impeccable:impeccable`，按它的 init / document / critique / audit 执行。
- 用户不跑：回退到 Grep 既有令牌，标注没生成那三件。
- 缺 `PRODUCT.md`：跑 `init`，问 1 到 3 个产品问题，写 PRODUCT.md，不臆造。
- 缺 `DESIGN.md`，但有 UI：新项目或已有好基线才跑 `document` 提取视觉系统；重设计禁用 document，改用 critique / audit 与参考板。
- 全新项目，还没有 UI：`document` 不适用，跳过。
- 已有 `preset:`：先判适用面。营销面卡只沿用视觉值，版式按参考板与骨架决策；用户点名换风格才重选。
- 缺锚：选预设卡、风格族或方向法，令牌落点见「真相落点」。
- 插件没装或引擎不可用：跳过并如实标注，回退 Grep 既有令牌，交付说明里给补装命令。
- 重设计：跑 `critique` 或 `audit`，拿 P0 到 P3。
- bootstrap 由主会话执行。`uiux-designer` 没有 Bash 和 Write，不能越权。

完成标准：用户确认跑过；缺的如实标注。

## 参考板

重设计或新页面设计前，主会话收集 2 到 3 个真实产品内界面截图或 URL，写进 `.claude/delivery/<id>/design/REFERENCE.md`：

- 每个参考写名称、来源、参考点（列表形态/密度/页头/表单/浮层）。
- 参考必须是产品内界面，不用官网营销页。
- 没有参考板，不派 designer。

完成标准：参考板有 2 个以上产品内界面，参考点写到版式层。

## 定范围与落点

- 明确是新建、重设计还是单点改造。列出影响的页面、组件、流程。记录有没有设计稿或截图。
- 只出规格，不写代码。用户要求直接落码时，走「实现后视觉验收」分支，不能省。
- 落点按项目 `AGENTS.md` 的「文档落点」。没有约定时，默认在会话内交付；用户要求落盘，就写 `.claude/delivery/<id>/design/UI-DESIGN.md`。没有卡就先建轻量卡。
- 设计系统要产四件：版式骨架、令牌、状态契约、可执行约束清单。只产 prose 不算完成。

完成标准：明确新建 / 重设计 / 单点改造；只出规格。

### 真相落点

- 令牌：放项目根 `design-tokens.json`。`DESIGN.md` 不复制值。
- 版式骨架：决策与理由写 `DESIGN.md` 的「版式骨架」节；数值落 `design-tokens.json` 的 `layout` / `density` 组。
- 状态契约：放 `docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json`。草稿放 `.claude/delivery/<id>/design/ui-states.json`。
- 可执行约束：每条硬约束标成 `lintable`、`testable` 或 `review-only`。

## 派 designer

传这些输入：

- 设计对象、目标、范围。
- 参考板路径与参考点。
- 项目上下文：`PRODUCT.md`、`DESIGN.md`、`design-tokens.json`、既有 `ui-states.json`、组件库、品牌约束、页面现状。
- 重设计时，附 impeccable critique 或 audit 的 P0 到 P3。

验收五项：

- 参考板清单与版式骨架决策表，每行有参考依据。
- 视觉母题与理由。
- 交互面清单（含所有浮层、确认、Toast）与页面态、浮层态线框。
- 令牌与组件规格、可执行约束清单（每条有执行方式）。
- `ui-states.json`（13 项 coverage）、响应式、状态机、a11y 自查、交接说明、待确认点。

完整产出契约见 `agile-dev:uiux-designer`；设计工艺判据见 `ui:ui-design`。浮层和确认必须给规格。禁原生浏览器弹窗。

完成标准：参考板、骨架决策、母题、交互面、浮层、令牌、约束、状态契约齐。

## 规格评审

有设计稿或实现前截图时：

- 调 `agile-dev:uiux-reviewer` 的视觉模式，传设计稿或截图、参考板、设计规格、项目令牌。
- 要求版式拓扑硬检、五维评分、交互面覆盖审计、按 `ui:ui-design` 过 P0 八条、渲染 audit 证据、分级问题。
- 结论只算规格 verdict，写「规格 PASS」或「规格 CONDITIONAL_PASS」，不写实现 PASS。
- 规格 CONDITIONAL_PASS 或 FAIL：回 designer 修一轮；第二轮仍不过，列问题交用户。
- 用户要求跳过规格评审直接落码：记录在 `DECISIONS.md`，落码后补实现后视觉验收。
- 没有设计稿或实现前截图：说明「规格评审无图，已跳过」，不算规格通过。

完成标准：规格 verdict 已记；CONDITIONAL_PASS 不进入落码，除非用户显式接受并记录。

## 实现后视觉验收

本会话写了 UI 代码，或用户要求直接落码时，完成前必须做：

- 用 playwright-cli 或 chrome-devtools 截 after 图，断点至少 1440 / 1024 / 768 / 390。
- 调 `agile-dev:uiux-reviewer` 视觉模式，传 after 截图、参考板、规格、项目令牌。
- 要求版式拓扑硬检与 P0 八条；对照参考板判断密度与骨架。
- PASS 才能说完成；CONDITIONAL_PASS 或 FAIL 回 developer 修一轮。
- 截图工具不可用：记 `SKIP(未验: 工具不可用)`，不得说完成。

完成标准：有 after 渲染截图与 reviewer verdict；PASS 或明确记未验。

## 自查门

逐条过，任一不过就返工。

- 设计上下文已 bootstrap，或已如实标注跳过。
- 参考板有 2 个以上产品内界面，参考点写到版式层。
- designer 产出有版式骨架决策表，每行有参考依据。
- 风格锚定已分析：有 `preset:` 锚，或按方向法定向。令牌来自 `design-tokens.json`。
- 可执行约束清单每条有执行方式。没有「只有文档没有门」的硬约束。
- 令牌已落 `design-tokens.json`，`DESIGN.md` 没有令牌值副本。
- `ui-states.json` 的 13 项 coverage 逐项 covered 或 n-a 加理由。按 `ui:ui-states` 校验通过，位置正确。
- 规格评审 verdict 已记；CONDITIONAL_PASS 没有进入落码，除非用户显式接受并记录。
- 本会话写了 UI 代码时，实现后视觉验收已做，PASS 或明确记未验。
- 没臆造业务规则。站内文件用相对链接，禁绝对路径。

## 输出

- 先说结论，再给证据，再列跳过项和原因，最后列待拍板事项。
- 用户能看到的文字不出现内部代号。评审结论翻成结果语言。
- 给设计规格、评审结论、待确认点、置信度。待确认点逐条写：问题、为什么需要决策、建议含推荐、回退。
- 有交付卡时，把参考板、UI 设计稿和评审结论的路径补进 `INTENT.md` 或 `DESIGN.md`。verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`。
- 没有卡时，需要留档就建轻量交付卡，记 `DECISIONS.md`。
- 下一步：落码用 `/agile-dev:director` 或对应 developer。补需求用 `/agile-dev:design`。令牌或红线没接上，先跑项目更新入口。

完成标准：路径、结论、待确认、下一步齐。
