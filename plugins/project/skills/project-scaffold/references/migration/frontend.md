# 迁移：前端（react / vue / vanilla）

基线见 [standards/](../standards/) 的 react / vue / vanilla 三份。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

## 设计系统与工程配置

- 设计系统（必补）：按 `ui:design-system` 的「存量迁移」落设计令牌与设计红线。
  - 设计令牌：根 `design-tokens.json` + 脚本 + 生成物 + tokens:check。
  - 设计红线：`eslint.design-rules.mjs` 接入 eslint。
  - 存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。
  - 规则命中即 Gate1 红。
- 配置唯一性：同目录同时存在 `.prettierrc` 与 `prettier.config.mjs` 时，`.prettierrc` 优先、Tailwind 插件静默失效。
  - 确认后删 `.prettierrc`，Gate1 加 `pnpm format:check`。

## 框架版本、Tailwind 4 与注释门

- Node 20 → 24：`engines.node >= 24`、CI/builder `node:24-alpine`、pnpm `12`。
- 构建 / 语言：Vite `8`（React 用 `@vitejs/plugin-react` 6，Vue 用 `@vitejs/plugin-vue` 6）。
  - TypeScript `6`、ESLint `10` + `@eslint/js` 10 + typescript-eslint `8.72`。
- React：React `19.3` + react-router `8`。
- Vue：Vue `3.5` + vue-router `5` + pinia `4` + element-plus `2.14`。
- Tailwind 3 → 4：加 `@tailwindcss/vite` 并在 vite 插件接入。
  - CSS 入口改 `@import "tailwindcss"` + `@theme inline`。
  - 删 `tailwind.config.js` / `postcss.config.js`。
  - `components.json` 的 `tailwind.config` 置空。
  - `tailwindcss-animate` 换 `tw-animate-css`。
- 注释门（必补）：缺 `eslint-plugin-jsdoc` 时按 [standards/](../standards/) 前端三份（react / vue / vanilla）补齐。
  - 依赖 `eslint-plugin-jsdoc` 65.4.4。
  - flat `flat/recommended-typescript`。
  - `require-jsdoc` / `require-param` / `require-returns` 规则。
  - 补齐后 `pnpm lint` 零错。
- 冒烟：`pnpm install` → `pnpm type-check` → `pnpm lint` → `pnpm test` 空跑 → `pnpm build`。
