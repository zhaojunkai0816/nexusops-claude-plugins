---
name: design-system
description: "前端设计系统标准：根 design-tokens.json 单一真相 + 生成物漂移门 + 设计红线 eslint。当用户要「设计令牌、design tokens、主题变量、令牌漂移、设计红线、eslint 设计规则、DESIGN.md 与代码不一致、前端设计系统接入」时使用。"
user-invocable: false
---

# design-system —— 前端设计系统标准

> 真相源 = 项目根 `design-tokens.json`。代码消费生成物；`DESIGN.md` 只写视觉母题 / 方向 / preset 理由，不复制令牌值。

> 本 skill 只管「令牌与红线怎么落地」。
>
> - 审美方向与风格选型：`frontend-design:frontend-design` / `ui-ux-pro-max:ui-ux-pro-max` / `ui-style-presets:style-presets`
> - 设计规格与视觉评审：不归本 skill
> - 项目初始化/对账：项目流程加载本 skill 的前端部件流程

## 一、设计令牌落地（四步）

1. 建根 `design-tokens.json`，值来自 DESIGN.md / 预设卡。
   - 顶层键：preset / colors / typography / rounded / spacing / components 等。
   - 完整结构与示例见 [references/design-tokens.md](references/design-tokens.md)。
2. 拷脚本：`${CLAUDE_PLUGIN_ROOT}/skills/design-system/scripts/design-tokens.mjs` → 项目 `scripts/design-tokens.mjs`。
   - 项目自包含，CI 不依赖插件安装。
   - `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位。
   - Glob 模式：`**/ui/skills/design-system/scripts/design-tokens.mjs`。
3. 加 npm scripts：
   ```json
   "tokens:generate": "node scripts/design-tokens.mjs generate --tokens design-tokens.json --out src/styles/generated",
   "tokens:check": "node scripts/design-tokens.mjs check --tokens design-tokens.json --out src/styles/generated"
   ```
4. 生成并接 CSS：`pnpm tokens:generate` 产出 CSS 主题变量 + TS 常量，全局 CSS 手写令牌块换成 import。
   - Gate1 跑 `pnpm tokens:check`，漂移即 exit 1。

## 二、设计红线（可机器判定的进 eslint）

设计约束分三类：可 lint / 可测试 / 只能评审。可 lint 的必须落成项目 `eslint.design-rules.mjs` 的 error，只写文档等于没有门。

约束分类表、React flat config / Vue 模板适配片段、门禁接线见 [references/design-lint.md](references/design-lint.md)。

## 三、存量迁移

- 无根 `design-tokens.json` 而 DESIGN.md 有令牌 frontmatter：
  - 令牌值进 JSON，搬法见 [references/design-tokens.md](references/design-tokens.md)。
  - DESIGN.md 只留叙述 / `preset:` 锚。
- 脚本：拷 `scripts/design-tokens.mjs` 到项目 `scripts/`。
  - 已存在则与插件现行版本逐字比对，不同默认覆盖（纯机械件）。
- 生成物：生成 `src/styles/generated/`，全局 CSS 手写令牌块换 import。
  - `package.json` 加 `tokens:generate` / `tokens:check`。
- 设计红线：项目无 `eslint.design-rules.mjs` 时按 [design-lint](references/design-lint.md) 落规则。
  - 规则接入 `eslint.config.js`。
  - 存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。
- prettier 唯一性：同目录同时存在 `.prettierrc` 与 `prettier.config.mjs`。
  - `.prettierrc` 优先，Tailwind 插件静默失效。
  - 确认后删 `.prettierrc`。
- 存量迁移逐页回归，不一次全量替换。

## 四、Checklist

- [ ] 根 `design-tokens.json` 存在。
- [ ] `node scripts/design-tokens.mjs validate --tokens design-tokens.json` 校验通过。
- [ ] `scripts/design-tokens.mjs` 已拷，`pnpm tokens:check` 零漂移。
- [ ] `src/styles/generated/` 已生成，全局 CSS 用 import 不用手写令牌块。
- [ ] `eslint.design-rules.mjs` 已接入 `eslint.config.js`，设计红线零命中（或存量已登记「改到即迁」）。
- [ ] `DESIGN.md` 无令牌值副本，只有视觉母题 / 方向 / preset 锚。
