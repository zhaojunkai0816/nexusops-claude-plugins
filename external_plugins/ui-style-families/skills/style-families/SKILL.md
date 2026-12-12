---
name: style-families
description: 风格族选族与视觉令牌灌注：从 7 套风格族设计系统（agentic/application/artistic/bento/bold/brutalism/glassmorphism）按产品气质或点名风格选族，把颜色、字体族、基础间距阶与圆角灌进项目根 design-tokens.json。当用户要「brutalist 风/玻璃拟态/bento/风格族」、按产品气质选风格、或把风格族灌进项目设计系统时使用。
argument-hint: '[族名，如 brutalism / glassmorphism；不传按产品气质推荐]'
allowed-tools: Read, Glob, Grep, Write, Bash
user-invocable: false
---

# 风格族选族与令牌灌注

从 7 套类别级设计系统里选族，把颜色、字体族、基础间距阶与圆角灌进项目根 design-tokens.json。只负责视觉令牌，不决定产品版式；同一项目只保留一个视觉锚。

族资源在 `${CLAUDE_PLUGIN_ROOT}/presets/<族名>/`：`agentic` / `application` / `artistic` / `bento` / `bold` / `brutalism` / `glassmorphism`。

- 每个族包含 `manifest.json`（名称/类别/描述）、`USAGE.md`（读序与 Do/Avoid）、`design-tokens.json`（结构化令牌）、`tokens.css`（实际值）、`components.manifest.json` 与组件预览。
- 目录表在 [references/family-catalog.md](references/family-catalog.md)。
- 上游包不保证含 `DESIGN.md`，以 manifest 与 USAGE 为准。

## 一、选族

- 用户点名族：直接匹配 `presets/<族名>/`；拼写不符先模糊匹配，仍无命中如实说库里没有这个族，可推荐相近族但标明不是点名项。
- 未点名：读目录表，按产品类型、用户、场景推荐 2 到 3 个族，每族一句理由，交用户选。
- 没有合适族：如实说，不硬套；由调用方决定是否改用方向法。

## 二、读族与项目现状

全读命中的族包，按 `USAGE.md` 的读序：`manifest.json` → `USAGE.md`（Do / Avoid）→ `design-tokens.json` → `tokens.css` → 需要时 `components.manifest.json` / `components.html`。并读项目根：

- `design-tokens.json`：令牌真相；不存在则先建议补齐设计系统，不凭空造文件。
- `DESIGN.md`：视觉母题、方向、既有 `preset:` 锚。
- 实际组件库与现有品牌资产：真实品牌色、字体、logo 优先。

## 三、映射令牌

把族的值写进项目根 `design-tokens.json`，`DESIGN.md` 只加族锚与叙述，不复制令牌值。按 `tokens.css` 的族令牌名映射：

- 颜色：`--accent` → `colors.primary`；`--accent-on` → `colors.on-primary`；`--bg` → `colors.canvas`；`--surface` → `colors.surface`；`--fg` → `colors.ink`；`--muted` → `colors.muted`；`--border` → `colors.border`；`--success` / `--warn` / `--danger` → 同名语义键。族没给的派生色不要发明。
- 字体：`--font-body` / `--font-display` / `--font-mono` 映射到 `typography.*.fontFamily`；字号取 `--text-*`，行高取 `--leading-*`，字距取 `--tracking-*`。建议只建 4 到 6 个层级（body-sm / body / heading / display），其余保持项目既有阶。
- 间距：`--space-*` 映射到 `spacing` 的基础阶（xs / sm / md / lg / xl / 2xl 或按项目既有命名），值照抄；这组值只作基础间距，不替代产品密度方案。列表行高、页头高、控件高按项目骨架决策定。
- 圆角：`--radius-*` 映射到 `rounded`。
- 锚定：`design-tokens.json` 的 `preset` 写成族名；`DESIGN.md` 加一行 `风格族：<族名>（open-design）`。
- 写完跑 `node scripts/design-tokens.mjs validate --tokens design-tokens.json`（项目已拷该脚本时）；失败先修再交。

## 四、冲突与边界

- 族卡是只读资源，不是项目 DESIGN.md：族包整包不复制进项目；本 skill 只写 `design-tokens.json` 与一行族锚。上游包若带 `DESIGN.md`，同样只读、不整卡拷贝。
- 不混族：一套设计只用一个族；要组合方向时交用户明确拍板，不静默拼两套。
- 项目真实品牌资产优先：族色与既有品牌色冲突时列差异交用户选，不静默覆盖。
- 不覆盖既有 DESIGN.md：先读现状，问 merge 还是换锚；已锚定别的族或卡时明确告知是换锚。
- 族是风格参考，不是品牌背书：不声称与任何品牌有关联，不使用品牌 logo 或素材。
- 不决定产品版式：族的间距阶只作基础间距，不替代密度档位；操作面骨架不在本 skill 范围。
- 只做选族与令牌灌注；组件规格、线框、状态机、品牌卡与审美方向不在本 skill 范围。

## 五、停止与异常

- 没有合适族且用户未拍板：停，不硬套相近族。
- 项目 `design-tokens.json` 不存在且用户不补齐：停，不凭空造文件。
- 已有视觉锚且用户未确认换锚：停，不覆盖。
- 令牌校验失败：先修，不交付半成品。

## 六、自检

- [ ] 选族有理由，点名族与推荐族分开标注。
- [ ] 只写了 `design-tokens.json` 与族锚，没有整包复制族资源。
- [ ] 间距只映射基础阶，没有把族的间距当产品密度方案。
- [ ] 未混族；既有视觉锚已按用户选择 merge 或换锚。
- [ ] 令牌校验通过，或已如实标注未跑原因。
- [ ] 上游 `presets/` 未被手改。

## 七、交付说明

报告：选了哪个族与理由｜写入了哪些令牌（来自族文件 / 沿用项目 / 未给而跳过）｜`design-tokens.json` 校验结果｜与既有品牌资产的冲突｜未做项与原因。