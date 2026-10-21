---
name: vue
description: Vue 前端项目初始化标准：Node 20 + pnpm + Vite + Vue 3 + TypeScript 5 + element-plus + Tailwind CSS 技术栈、工程配置清单（eslint flat/prettier/tsconfig/vite/按需自动导入）、vitest 测试基建、scripts 约定。
---

# Vue 前端初始化标准

> project:new 的前端部件 reference（Vue 形态；React 形态见 [react.md](react.md)）。只定**栈与配置清单**；组件写法/组合式 API/feature 组织查 `vue:vue-coding-method`。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Node | **≥ 20** | engines 声明钉住 |
| 包管理 | **pnpm** | lockfile 进 git |
| 构建 | **Vite** + `@vitejs/plugin-vue` | |
| Vue | **3.5.x** | 组合式 API 基线 |
| 路由 | **vue-router 4** | |
| 状态 | **pinia 3** | Vue 3 官方配套 |
| UI 库 | **element-plus** + `@element-plus/icons-vue` | 默认组件库；日期依赖自带 dayjs |
| 样式 | **Tailwind CSS 4** + `@tailwindcss/vite` | 原子样式；v4 零配置（CSS 入口 `@import "tailwindcss"`） |
| TypeScript | **5.x** | `vue-tsc --noEmit` 类型检查 |
| Lint/格式 | **eslint**（flat）+ `eslint-plugin-vue` + typescript-eslint + **prettier** | 格式归 prettier，eslint 用 eslint-config-prettier 让路 |
| 测试 | **vitest** + `@vue/test-utils` + jsdom | |

## 二、package.json 骨架要点

- `"type": "module"`、`"private": true`、`engines.node >= 20`。
- scripts 八枚（缺一不可）：

```json
{
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview",
  "type-check": "vue-tsc --noEmit",
  "lint": "eslint .",
  "lint:fix": "eslint . --fix",
  "format": "prettier --write .",
  "test": "vitest run"
}
```

- devDependencies 关键件：`@eslint/js` + `eslint-plugin-vue` + `typescript-eslint` + `globals` + `eslint-config-prettier` + `prettier` + `@types/node` + 测试三件（`vitest` / `@vue/test-utils` / `jsdom`）。

## 三、工程配置清单

- `vite.config.ts`：vue 插件 + **tailwindcss 插件**（`@tailwindcss/vite`）+ `@` alias（`src/`）+ dev 代理（`/api` → 后端，端口对齐后端 SERVER_PORT）。
- **element-plus 按需自动导入**：`unplugin-auto-import` + `unplugin-vue-components`（`ElementPlusResolver`）——模板组件/ElMessage 等 API 免手动 import；样式随组件按需注入。
- **Tailwind 4**：CSS 入口一行 `@import "tailwindcss";` 即生效；与 element-plus 共存注意样式优先级（冲突时 `@layer` 归位，不全局覆盖组件库类）。
- `tsconfig.json`：strict + paths alias 与 vite 一致；类型检查用 `vue-tsc`（认识 .vue 单文件）。
- **prettier**：`.prettierrc` 最小配置（printWidth/semi 等按团队口味定一次全局统一），`.prettierignore` 排 dist。
- `eslint.config.js`（flat）：`@eslint/js` + `eslint-plugin-vue`（flat 推荐预设）+ typescript-eslint + globals，末位挂 `eslint-config-prettier`。
- `index.html` + `public/` + `src/` 起步（main.ts / App.vue / router 入口 / stores / 全局 CSS 入口）。
- `.gitignore`：node_modules / dist / *.local / auto-imports.d.ts、components.d.ts（unplugin 生成物）。

## 四、测试基建

- vitest + jsdom 环境 + `@vue/test-utils`（mount/shallowMount）；测试目录起步 `tests/`。

## Checklist

- [ ] Node ≥20 + pnpm + Vite + Vue 3.5 + TS 5 + element-plus + Tailwind 4，版本对表无漂移。
- [ ] 八个 scripts 齐（type-check 用 vue-tsc / lint / format / test 在列）。
- [ ] eslint flat（vue 插件）+ prettier（.prettierrc）+ tsconfig strict + alias 前后端一致。
- [ ] element-plus 经 unplugin 按需自动导入配置好。
- [ ] Tailwind 4 经 vite 插件接入，CSS 入口 `@import "tailwindcss"`。
- [ ] vitest + @vue/test-utils + jsdom 配好，`pnpm test` 空跑绿。
- [ ] `pnpm dev` 起得来、代理到后端 health 可通。
