---
name: style-presets
description: 产品级风格预设卡选卡与灌注方法论：从 84 张品牌 DESIGN.md 预设卡（Linear/Vercel/Stripe/Notion/Supabase/Claude/Raycast 等）按点名或产品气质选卡，把卡的令牌（语义色 hex/字体层级/间距/圆角/组件规格）灌进项目根 DESIGN.md 作为唯一视觉真相源。当用户要「来一份 Linear 风/Vercel 风/Stripe 风/Notion 风/Supabase 风的界面」、点名某产品风格或审美、要选风格预设、要把风格卡灌进 DESIGN.md、UI 设计需要确定视觉锚或风格锚定时使用。不要用于：审美方向方法论与大胆构图（归 frontend-design:frontend-design）、设计系统知识/配色字体库查询（归 ui-ux-pro-max:ui-ux-pro-max）、界面改造与机械检测（归 impeccable:impeccable）、shadcn/ui 官方样式（归 ui-ux-pro-max:ui-styling）、UI 设计规格产出（归 agile-dev:uiux-designer）。
argument-hint: "[点名风格名，如 linear / vercel；或不传按产品气质推荐]"
allowed-tools: Read, Glob, Grep, Write
user-invocable: false
paths:
  - "**/DESIGN.md"
---

# style-presets —— 产品级风格预设卡选卡与灌注

你面前的问题是：UI 产出落到模板默认值，因为 agent 拿不到「Linear 风」「Vercel 风」这种产品级审美的**具体数值**（语义色 hex、字体层级、间距阶、圆角、组件状态规格）。本 skill 用预设卡库补这个锚：**每张卡是一个真实产品审美的完整令牌集**，灌注进项目 DESIGN.md 后，设计/编码/评审三方都对着同一份数值工作。

预设卡在 `${CLAUDE_PLUGIN_ROOT}/presets/<预设名>.md`（84 张，文件名即预设名，如 `linear.app`、`vercel`）。卡结构与 impeccable 遵循的 DESIGN.md 官方规范同源：frontmatter 机器可读令牌（colors/typography 全量 hex 与层级）+ 固定章节（Overview/Colors/Typography/Layout/Elevation & Depth/Shapes/Components/Do's and Don'ts + 卡自身的扩展节）。每张卡的在线预览（明暗对照/组件目录）链接在 [references/preset-catalog.md](references/preset-catalog.md) 目录表里。

## 流程

### 1. 选卡

- **用户点名风格** → 用下方别名表命中预设名；别名表没有的，直接 `Glob presets/*.md` 按文件名模糊匹配（如 `*stripe*`）；仍无命中 → 如实告知库里没有该品牌，不要拿气质相近的卡冒充点名卡，可推荐相近卡但明说「不是你点名的那个」。
- **未点名但需要视觉锚**（新项目 bootstrap、重设计换方向）→ 读 [references/preset-catalog.md](references/preset-catalog.md)（84 行目录表，每行一段气质摘要），按产品气质/用户/场景推荐 **2–3 张**，逐张给一句推荐理由，交用户选；有 AskUserQuestion 可用时用它问。
- **库里没有气质匹配的卡** → 如实说，退 `frontend-design:frontend-design` 的方向法（大胆美学方向），不硬凑。

常用别名表（别名 → `presets/` 下的预设名）：

| 用户会说 | 目录 |
| --- | --- |
| linear | `linear.app` |
| vercel / geist | `vercel` |
| stripe | `stripe` |
| notion | `notion` |
| supabase | `supabase` |
| claude / anthropic | `claude` |
| cursor | `cursor` |
| raycast | `raycast` |
| slack | `slack` |
| sentry | `sentry` |
| cal.com / calendly 风 | `cal` |
| resend / 邮件 API 风 | `resend` |
| spacex / tesla / apple / nike | 同名目录 |
| shadcn/ui 官方样式 | 不在卡库——走 `ui-ux-pro-max:ui-styling` |

### 2. 读卡

全读命中的 `presets/<预设名>.md`：frontmatter 令牌是**灌注主体**，章节正文是令牌的应用语境与 Do's and Don'ts（评审时也会用到）。

### 3. 灌注项目 DESIGN.md

把卡转写进**项目根 DESIGN.md**（impeccable 的设计系统载体，官方规范：frontmatter 令牌 + 固定章节）。这是主会话/调用方执行的落盘动作，不是只给建议。

规则：

- **frontmatter 令牌直接采用卡的语义键**（colors/typography 全量照搬，键名不改不缩写），并加一行锚定标记 `preset: <预设名>`——后续所有消费者凭它知道风格锚定了哪张卡。
- **章节按官方固定顺序**（Overview/Colors/Typography/Layout/Elevation & Depth/Shapes/Components/Do's and Don'ts）转写；卡的 Responsive Behavior 内容并入 Layout 节；卡的 Iteration Guide / Known Gaps 是卡自身的说明，**不进**项目 DESIGN.md。
- **项目真实品牌资产优先**：项目已有真实 logo、既有品牌色、既有字体且非 slop——保留它们，卡的对应令牌让位（品牌色做 accent、卡的中性 ramp 做底）；两者冲突时列出差异交用户拍板，不静默二选一。
- **明暗模式**：卡通常自带一套主模式；项目要双模式时按卡的中性 ramp 推导对侧，保持同一气质（不要另一张卡混搭）。
- **已有 DESIGN.md 不静默覆盖**：先读现状，问用户 merge（保留既有品牌段，令牌换成新卡）还是 overwrite；已锚定过另一张卡的，明确告知是换锚。
- 灌注完成时向用户报一句：锚定了哪张卡、保留了哪些项目品牌资产、改了哪些令牌。

### 4. 消费口径（灌注后 DESIGN.md 是唯一真相源）

卡只在灌注时读一次。之后：

- **设计**（agile-dev:uiux-designer）：令牌/组件规格从 DESIGN.md 来，不凭空造；视觉母题在卡的约束内做主张。
- **编码**（react/vue-developer UI 批次）：对照 DESIGN.md 令牌落地样式；DESIGN.md 里的 `preset:` 标记满足回溯需求时，可回读原卡取组件状态细节。
- **评审**（agile-dev:uiux-reviewer 视觉模式）：还原度按 DESIGN.md 令牌 + 原卡的 Do's and Don'ts 审。

quick 路径/未装本插件的项目：DESIGN.md 已带全量令牌，照常生效，不依赖 presets/。

## 边界

- 卡是**令牌与原则的锚**，不是像素级抄袭对象：产出「这个产品自己的界面」，不复制该品牌的 logo/文案/营销页结构。
- 预设卡内容为上游公开 CSS 提取的衍生分析，供内部风格参照；产出物不对外宣称与该品牌有任何关联。
- `presets/` 是上游收录数据，**禁手改**（改了下次 update 会被冲掉）；发现卡内容有误 → 到上游仓库修，再走同步。

## 维护（上游同步）

```bash
python3 scripts/upstream.py update ui-style-presets                          # 整目录替换 presets/ + 回填 sha
python3 plugins/ui-style-presets/scripts/gen_catalog.py                      # 刷新选卡目录表（update 后必跑）
python3 scripts/upstream.py diff ui-style-presets && python3 scripts/upstream.py check ui-style-presets
```

上游新增品牌会随 update 自动进 presets/，但目录表和别名表要靠上面第二步刷新/人工补。
