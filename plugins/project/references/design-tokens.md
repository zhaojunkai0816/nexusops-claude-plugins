---
name: design-tokens
description: 设计令牌单一真相标准：design-tokens.json 结构、校验与生成（CSS 主题变量 + TS 常量）、生成物漂移门、DESIGN.md 分工与存量迁移。
---

# 设计令牌单一真相

> 真相源 = 项目根 `design-tokens.json`。代码消费生成物；`DESIGN.md` 只写视觉母题 / 方向 / preset 理由，不复制令牌值。
> 为什么独立文件：Markdown 里的令牌没有机器消费者，改值和改代码是两次手抄，必然漂移；JSON 可校验、可生成、可 diff、可进 CI。

## 一、文件结构

```json
{
  "preset": "linear.app",
  "colors": {
    "primary": "#5e6ad2",
    "canvas": "#010102",
    "on-primary": "#ffffff",
    "primary-tint-8": "rgba(94,106,210,0.08)"
  },
  "typography": {
    "body-sm": {
      "fontFamily": "Geist Variable, ui-sans-serif, system-ui, sans-serif",
      "fontSize": "13px",
      "fontWeight": 400,
      "lineHeight": 1.5,
      "letterSpacing": "0"
    }
  },
  "rounded": { "md": "8px" },
  "spacing": { "md": "16px" },
  "components": {
    "button-primary": {
      "backgroundColor": "{colors.primary}",
      "textColor": "{colors.on-primary}",
      "typography": "{typography.body-sm}",
      "rounded": "{rounded.md}",
      "padding": "8px 14px"
    }
  }
}
```

- 顶层允许键：`$schema` / `name` / `description` / `preset` / `colors` / `typography` / `rounded` / `spacing` / `components`；未知键校验失败。
- 名称一律 kebab-case；`colors` 必填且非空。
- `typography` 每项至少 `fontFamily` + `fontSize`；`fontWeight` / `lineHeight` / `letterSpacing` 可选。
- `components` 值可用 `{colors.primary}` / `{typography.body-sm}` / `{rounded.md}` / `{spacing.md}` 引用；禁引用其他组件（防循环）。

## 二、校验与生成

脚本随 `project` 插件分发；初始化时**原样拷贝**到项目 `scripts/design-tokens.mjs`，项目自包含，CI 不依赖插件安装。

```bash
node scripts/design-tokens.mjs validate --tokens design-tokens.json
node scripts/design-tokens.mjs generate --tokens design-tokens.json --out src/styles/generated
node scripts/design-tokens.mjs check    --tokens design-tokens.json --out src/styles/generated
```

- `validate`：结构 / 命名 / 颜色值 / 组件引用校验。
- `generate`：写 `tokens.generated.css` + `tokens.generated.ts`。
- `check`：只比对不写盘，生成物与 JSON 不一致即 exit 1。
- 退出码：0 通过；1 校验失败或漂移；2 用法错误；3 读写失败。
- `--format tailwind`（默认）生成 Tailwind 4 `@theme`；`--format css` 生成 `:root` 自定义属性。

生成物带 `AUTO-GENERATED` 头，**禁手改**；重建只走 `generate`。

## 三、代码怎么用

- **CSS**：全局 CSS import 生成物；Tailwind 4 下用语义类（`bg-primary` / `text-ink` / `rounded-md` / `font-body` / `text-body`）。
- **TS**：`import { colors, designTokens } from '@/styles/generated/tokens.generated'`——用于 className 表达不了的场景（图表配置、canvas、第三方组件 props）。
- 组件 / 样式里**不写令牌裸值**；值只能来自生成物。

## 四、漂移门

- `package.json` 增加 `tokens:generate` / `tokens:check`；Gate1 必跑 `pnpm tokens:check`。
- 生成物入库（clone 后无需先跑生成）；pre-commit / CI 跑 `check`，漂移即拦。
- 改令牌唯一流程：改 JSON → `pnpm tokens:generate` → 跟进受影响组件 → JSON 与生成物一起提交。

## 五、与 DESIGN.md / 预设卡

- `DESIGN.md` 保留：视觉母题、方向、`preset:` 锚定理由、组件语义说明；**不写具体令牌值**。
- 预设卡（`ui-style-presets`）的令牌值由主会话一次性转写进 `design-tokens.json`，`preset` 字段记卡名；此后以 JSON 为准。
- 前端代码、评审、测试都读 JSON / 生成物，不读 DESIGN.md 的令牌表（已不存在）。

## 六、存量迁移

1. 把 DESIGN.md frontmatter 的 `colors` / `typography` / `rounded` / `spacing` / `components` 原样搬进根 `design-tokens.json`，`preset` 一并搬。
2. DESIGN.md 删除令牌值，保留叙述与 `preset:` 锚，链接 JSON。
3. 全局 CSS 手写令牌块替换为 `@import './generated/tokens.generated.css'`；项目自有别名映射（如 shadcn 变量）改为引用生成变量。
4. 跑 `generate`，逐页回归；删掉旧令牌字面值。
5. 加 `tokens:check` 到 Gate1 / pre-commit。
6. `scripts/design-tokens.mjs` 是机械件：`project:update` 时与插件现行版本逐字比对，不同默认覆盖。

## 七、多前端布局

- 单应用：根 `design-tokens.json` + `src/styles/generated/`。
- Monorepo：根 JSON 唯一；每个前端各自生成到自己的 `src/styles/generated/`，Gate1 各跑一次 `check`。
- 后端 / 文档需要色值时读 JSON，不另建副本。

## 红线

- 禁 DESIGN.md / 组件 / 样式里出现令牌裸值（值只在 JSON 与生成物里）。
- 禁手改 `AUTO-GENERATED` 文件；禁跳过 `check` 提交令牌变更。
- 禁另造第二份 token 文件；多前端共用根 JSON。
- 禁把设计令牌放进用户级 / 机器私有配置——它是项目资产，随仓库走。