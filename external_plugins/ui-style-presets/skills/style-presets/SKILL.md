---
name: style-presets
description: 品牌视觉值锚定与灌注：从 84 张品牌官网 DESIGN.md 预设卡（Linear/Vercel/Stripe/Notion/Supabase/Claude/Raycast 等）按点名或审美选卡，把颜色、字体层级、圆角与组件形态灌进项目根 DESIGN.md。当用户要「来一份 Linear 风/Vercel 风/Stripe 风/Notion 风/Supabase 风的界面」、点名某产品风格或审美、要选风格预设、要把风格卡灌进 DESIGN.md 时使用。卡来自品牌官网/营销面，只供视觉值；企业产品内版式与密度走 ui-ux-pro-max dense + impeccable Operate，不来自本库。
argument-hint: "[风格名，如 linear / vercel；不传按产品气质推荐]"
allowed-tools: Read, Glob, Grep, Write
user-invocable: false
paths:
  - "**/DESIGN.md"
---

# style-presets —— 品牌视觉值锚定与灌注

把品牌预设卡的颜色、字体层级、圆角与组件形态转写进项目 DESIGN.md，作为视觉值锚。卡只提供视觉值，不提供产品版式；版式与密度不在本 skill 范围。

预设卡在 `${CLAUDE_PLUGIN_ROOT}/presets/<预设名>.md`，文件名即预设名。卡结构与 DESIGN.md 官方规范同源：frontmatter 令牌加固定章节。在线预览目录在 [references/preset-catalog.md](references/preset-catalog.md)。

## 适用面判定（灌注前必做）

读卡末尾的 Known Gaps 与来源页，判定卡的来源：

- 来源含应用内列表、详情、设置等真实产品界面：视觉值与 Layout 都可参考。
- 来源是官网首页、定价页、联系页等营销面：只取 colors、typography、rounded、components 的视觉值；Layout 章节的节距、容器宽、卡片内边距不写进产品项目。
- 无法判定：按营销面处理，并让用户确认。

产品项目的版式与密度由项目设计链的骨架决策决定，不从营销卡继承。

本库全部 84 张卡来自品牌官网/营销面（含产品公司卡：in-app 面只部分捕捉、表单错误态缺失）。企业产品内 UI 的版式、密度、表格/表单/状态规格**不从本库继承**：

- 产品内 UI 核心走 `ui-ux-pro-max`（`--design-system --density 8` 生成产品类型、dense 间距、配色与 UX 准则）与 `impeccable`（Operate 密度原则 + critique），版式再按项目参考板定。
- 本 skill 只提供品牌色、字族、圆角、组件形态的视觉值；调用方要产品内版式时，先转上述两项能力，不用本库凑。

## 执行流程

### 1. 选卡

- 用户点名风格：按别名表命中；别名表没有的，`Glob presets/*.md` 按文件名模糊匹配；仍无命中，如实告知库里没有，可推荐相近卡但标明不是点名卡。
- 未点名：读 [references/preset-catalog.md](references/preset-catalog.md)，按产品气质推荐 2 到 3 张，逐张一句理由，交用户选。
- 没有气质匹配的卡：如实说，不硬凑。

别名表（用户会说 → 目录）：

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
| shadcn/ui 官方样式 | 不在卡库，走组件库样式 |

### 2. 读卡

全读命中的 `presets/<预设名>.md`。frontmatter 令牌是灌注主体；章节正文是应用语境与 Do's and Don'ts，灌注与评审时引用。

### 3. 灌注项目 DESIGN.md

把卡转写进项目根 DESIGN.md。主会话或调用方执行落盘，不是只给建议。

- frontmatter 令牌采用卡的语义键（colors/typography/rounded/components 照搬，键名不改不缩写），加一行锚定标记 `preset: <预设名>`，标明只锚视觉值。
- 展示级 hero 字号与布局间距不因卡里有就写进产品令牌；按项目实际页面类型取舍。
- 章节按固定顺序转写（Overview/Colors/Typography/Layout/Elevation & Depth/Shapes/Components/Do's and Don'ts）。营销面卡的 Layout 章节不转写，改为一句「产品版式与密度按项目设计链的骨架决策」。
- Responsive Behavior 并入 Layout 节；Iteration Guide 与 Known Gaps 不进 DESIGN.md，但要在灌注说明里写明卡的适用面与缺口。
- DESIGN.md 的 `preset:` 只锚视觉值；版式决策另写在版式节，不复制卡的 Layout 段落。
- 项目真实品牌资产优先：已有 logo、品牌色、字体且非 slop 时保留；冲突列差异交用户拍板，不静默二选一。
- 明暗模式：卡通常一套主模式；项目要双模式时按卡的中性 ramp 推导对侧，保持同一气质，不混搭另一张卡。
- 已有 DESIGN.md 不静默覆盖：先读现状，问 merge 还是 overwrite；已锚定别的卡时明确告知换锚。
- 灌注完成报一句：锚定哪张卡、保留哪些项目品牌资产、改了哪些令牌。

## 消费口径

- DESIGN.md 是视觉值真相源。令牌与组件视觉规格从它来，不凭空造。
- 卡只在灌注时读一次；DESIGN.md 的 `preset:` 标记满足回溯需求时，可回读原卡取组件状态细节。
- 视觉值按 DESIGN.md 与原卡 Do's and Don'ts 审；版式按项目骨架决策审，不用卡的 Layout 评分。
- quick 路径或未装本插件：DESIGN.md 已带全量令牌，照常生效。

## 停止与异常

- 卡来源无法判定且用户未确认：停，不灌 Layout。
- 项目已有 DESIGN.md 且用户未选择 merge / overwrite：停，不覆盖。
- 点名卡不存在：如实说，不拿相近卡冒充。
- 卡的 Known Gaps 写明产品内界面未覆盖：只灌视觉值，Layout 不灌。

## 自检

- [ ] 已判定卡的适用面，并在灌注说明里写明。
- [ ] 产品项目没有继承营销卡的 Layout、节距、容器宽或卡片内边距。
- [ ] `preset:` 标记只锚视觉值；版式决策没有写进卡章节副本。
- [ ] frontmatter 令牌键名未改未缩写；展示级 hero 字号未进产品令牌。
- [ ] 已有 DESIGN.md 已按用户选择 merge 或 overwrite。
- [ ] 上游 `presets/` 未被手改。

## 维护（上游同步）

```bash
python3 scripts/sync-external-plugins.py update ui-style-presets
python3 external_plugins/ui-style-presets/scripts/gen_catalog.py
python3 scripts/sync-external-plugins.py diff ui-style-presets && python3 scripts/sync-external-plugins.py check ui-style-presets
```

上游新增品牌会随 update 自动进 presets/，目录表和别名表要靠第二步刷新或人工补。
