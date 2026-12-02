---
name: style-families
description: 风格族选族与令牌灌注方法论：从 7 套风格族设计系统（agentic/application/artistic/bento/bold/brutalism/glassmorphism）按产品气质或点名风格选族，把颜色、字体族、间距等令牌灌进项目根 design-tokens.json，DESIGN.md 只留族锚与叙述。当用户要「brutalist 风/玻璃拟态/bento/风格族」、按产品气质选风格、或把风格族灌进项目设计系统时使用。不要用于：品牌风格卡（归 ui-style-presets:style-presets）、审美方向方法论（归 frontend-design:frontend-design）、设计知识库查询（归 ui-ux-pro-max:ui-ux-pro-max）、UI 设计规格产出（归 agile-dev 插件 UI 链）。
argument-hint: '[族名，如 brutalism / glassmorphism；不传按产品气质推荐]'
allowed-tools: Read, Glob, Grep, Write, Bash
user-invocable: false
---

# 风格族选族与令牌灌注

风格族回答的是「这产品该属于哪一类视觉语言」，不是「像哪个品牌」。品牌卡归 `ui-style-presets:style-presets`；本 skill 用 7 套类别级设计系统补上「品牌卡之外的方向锚」。

族资源在 `${CLAUDE_PLUGIN_ROOT}/presets/<族名>/`：`agentic` / `application` / `artistic` / `bento` / `bold` / `brutalism` / `glassmorphism`。

- 每个族包含 `manifest.json`（名称/类别/描述）、`USAGE.md`（读序与 Do/Avoid）、`design-tokens.json`（结构化令牌）、`tokens.css`（实际值）、`components.manifest.json` 与组件预览。
- 目录表在 [references/family-catalog.md](references/family-catalog.md)。
- 上游包不保证含 `DESIGN.md`，以 manifest 与 USAGE 为准。

## 一、选族

- **用户点名族** → 直接匹配 `presets/<族名>/`；拼写不符先模糊匹配，仍无命中如实说「库里没有这个族」，可推荐相近族但标明不是点名项。
- **未点名** → 读目录表，按产品类型、用户、场景推荐 **2–3 个族**，每族一句理由，交用户选；可用 AskUserQuestion 时用它问。
- **没有合适族** → 如实说，退 `frontend-design:frontend-design` 的方向法；不要硬套。

## 二、读族与项目现状

全读命中的族包，按 `USAGE.md` 的读序：`manifest.json`（名称/类别/描述）→ `USAGE.md`（Do / Avoid）→ `design-tokens.json`（结构化令牌）→ `tokens.css`（实际值）→ 需要时 `components.manifest.json` / `components.html`。并读项目根：

- `design-tokens.json`：令牌真相；不存在则先建议跑 `project:update` 补设计系统，不凭空造文件。
- `DESIGN.md`：视觉母题、方向、既有 `preset:` 锚。
- 实际组件库与现有品牌资产：真实品牌色、字体、logo 优先。

## 三、映射令牌

把族的值写进项目根 `design-tokens.json`，`DESIGN.md` 只加族锚与叙述，不复制令牌值。按 `tokens.css` 的族令牌名映射：

- **颜色**：`--accent` → `colors.primary`；`--accent-on` → `colors.on-primary`；`--bg` → `colors.canvas`；`--surface` → `colors.surface`；`--fg` → `colors.ink`；`--muted` → `colors.muted`；`--border` → `colors.border`；`--success` / `--warn` / `--danger` → 同名语义键。族没给的派生色不要发明。
- **字体**：`--font-body` / `--font-display` / `--font-mono` 映射到 `typography.*.fontFamily`；字号取 `--text-*`，行高取 `--leading-*`，字距取 `--tracking-*`。建议只建 4–6 个层级（body-sm / body / heading / display），其余保持项目既有阶。
- **间距**：`--space-*` 映射到 `spacing`（xs / sm / md / lg / xl / 2xl 或按项目既有命名），值照抄。
- **圆角**：`--radius-*` 映射到 `rounded`。
- **锚定**：`design-tokens.json` 的 `preset` 写成族名；`DESIGN.md` 加一行 `风格族：<族名>（open-design）`。
- 写完跑 `node scripts/design-tokens.mjs validate --tokens design-tokens.json`（项目已拷该脚本时）；失败先修再交。

## 四、冲突与边界

- **族卡是只读资源，不是项目 DESIGN.md**：族包整包不复制进项目；项目根 `DESIGN.md` 归 `impeccable:impeccable`，本 skill 只写 `design-tokens.json` 与一行族锚。上游包若带 `DESIGN.md`，同样只读、不整卡拷贝。
- **不混族**：一套设计只用一个族；要组合方向时交用户明确拍板，不静默拼两套。
- **项目真实品牌资产优先**：族色与既有品牌色冲突时列差异交用户选，不静默覆盖。
- **不覆盖既有 DESIGN.md**：先读现状，问 merge 还是换锚；已锚定别的族/卡时明确告知是换锚。
- **族是风格参考，不是品牌背书**：不声称与任何品牌有关联；不使用品牌 logo/素材。
- **只做选族与令牌灌注**：组件规格、线框、状态机归 `agile-dev:ui`；品牌卡归 `ui-style-presets:style-presets`；审美方向归 `frontend-design:frontend-design`。

## 五、交付说明

报告：选了哪个族与理由｜写入了哪些令牌（来自族文件 / 沿用项目 / 未给而跳过）｜`design-tokens.json` 校验结果｜与既有品牌资产的冲突｜未做项与原因。
