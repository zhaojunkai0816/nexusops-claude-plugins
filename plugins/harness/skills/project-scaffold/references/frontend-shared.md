# 前端标准共享段（React / Vue / 纯静态）

> harness:project-scaffold 前端 standards 的共享部分：带 OpenAPI 后端的契约接线与 prettier 格式基线。栈差异见 [react/standard.md](react/standard.md) / [vue/standard.md](vue/standard.md) / [vanilla/standard.md](vanilla/standard.md)。

## 契约生成接线

带 OpenAPI 后端的全栈项目必配；纯前端跳过。

- 仓库根 `openapi.json` 快照是前后端契约唯一交付真相（快照导出与门接线查 [java/standard.md](java/standard.md)）；本包只接消费端。
- devDependencies 加 `openapi-typescript`（^7），scripts 加两条（scripts 工作目录在包根，快照在仓库根，包更深时相对路径跟着调）：

```json
"openapi:gen": "openapi-typescript ../openapi.json -o src/api/schema.gen.ts",
"openapi:check": "mkdir -p node_modules/.cache && openapi-typescript ../openapi.json -o node_modules/.cache/schema.check.ts && diff src/api/schema.gen.ts node_modules/.cache/schema.check.ts"
```

- 生成物落顶层共享层 `src/api/schema.gen.ts`（入库，diff 可评审）；项目检查薄入口（Gate2）加契约过期门步骤跑 `openapi:check`。
- 消费纪律（域 `api.ts` type alias 自生成物、禁手写接口镜像、禁逐字段 mapper）查对应栈 `coding-style` 的「就近 API」节。

## 格式基线

照抄即用，全仓唯一一份，子目录不另立：

```js
// prettier.config.mjs
/** @type {import('prettier').Config} */
export default {
  // 单行宽度：80 下换行过碎，100 兼顾可读性与 diff 噪声
  printWidth: 100,
  // 缩进 2 空格，JS/TS 生态一致
  tabWidth: 2,
  // 行尾不写分号，全仓统一，避免两种风格混用
  semi: false,
  // 字符串单引号
  singleQuote: true,
  // 多行结构尾逗号，增删末项只动一行
  trailingComma: 'all',
  // 单参数箭头函数也带括号，后续加参数 / 类型标注不改结构
  arrowParens: 'always',
  // 统一 LF，跨平台协作不产生整文件 diff
  endOfLine: 'lf',
  // Tailwind 类名按官方插件统一排序
  plugins: ['prettier-plugin-tailwindcss'],
};
```

## 设计系统接线

前端部件必做。先确认 `ui:design-system` 可用；不可用就停下，提示用户在项目 `.claude/settings.json` 启用 `ui` 插件后重跑，不静默跳过。加载 `ui:design-system`，按其「一、接入设计令牌（四步）」落根 `design-tokens.json` 与拷贝脚本，生成 `src/styles/generated/`，令牌值来自 DESIGN.md 或预设卡，DESIGN.md 不复制值；再按其「设计红线」落 `eslint.design-rules.mjs` 并接入 `eslint.config.js`。全程只落骨架与必配基础组件，不写业务代码。

## 版本迁移

基线见 [react/standard.md](react/standard.md) / [vue/standard.md](vue/standard.md) / [vanilla/standard.md](vanilla/standard.md)。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

### 设计系统与工程配置

- 设计系统（必补）：按 `ui:design-system` 的「存量迁移」落设计令牌与设计红线。
  - 设计令牌：根 `design-tokens.json` + 脚本 + 生成物 + tokens:check。
  - 设计红线：`eslint.design-rules.mjs` 接入 eslint。
  - 存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。
  - 规则命中即 Gate2 红。
- 配置唯一性：同目录同时存在 `.prettierrc` 与 `prettier.config.mjs` 时，`.prettierrc` 优先、Tailwind 插件静默失效。
  - 确认后删 `.prettierrc`，Gate2 加 `pnpm format:check`。

### 框架版本、Tailwind 4 与注释门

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
- 注释门（必补）：缺 `eslint-plugin-jsdoc` 时按前端三份 standard 补齐。
  - 依赖 `eslint-plugin-jsdoc` 65.4.4。
  - flat `flat/recommended-typescript`。
  - `require-jsdoc` / `require-param` / `require-returns` 规则。
  - 补齐后 `pnpm lint` 零错。
- 冒烟：`pnpm install` → `pnpm type-check` → `pnpm lint` → `pnpm test` 空跑 → `pnpm build`。

## 前端专属红线

- 设计约束只写文档不落机器可查载体：设计令牌值只在根 `design-tokens.json` 与生成物里，生成物禁手改，禁只写在 DESIGN.md 或手写进 CSS；存量项目对账时必须迁到根 `design-tokens.json`。可机器判定的设计约束必须进项目 `eslint.design-rules.mjs`，Gate2 强制。
- 注释门必开：`eslint-plugin-jsdoc` 65.4.4，`require-jsdoc` / `require-param` / `require-returns`；违规即 Gate2 红，不放宽整族。
