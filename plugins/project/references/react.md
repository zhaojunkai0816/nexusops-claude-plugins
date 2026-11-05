---
name: react
description: React 前端项目初始化标准：Node 20 + pnpm + Vite + React 19 + TypeScript 5 + antd 6 + Tailwind CSS 技术栈、工程配置清单（eslint flat/prettier/tsconfig/vite）、vitest 测试基建、scripts 约定。
---

# React 前端初始化标准

> project:new 的前端部件 reference（React 形态；Vue 形态见 [vue.md](vue.md)）。只定**栈与配置清单**；组件写法/目录组织查 `react:react-coding-method` 第一节。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Node | **≥ 20** | engines 声明钉住 |
| 包管理 | **pnpm** | lockfile 进 git |
| 构建 | **Vite 8** + `@vitejs/plugin-react` | |
| React | **19** + react-dom | |
| 路由 | **react-router 8** | |
| UI 库 | **antd 6** + dayjs | 不引 moment |
| 样式 | **Tailwind CSS 4** + `@tailwindcss/vite` | 原子样式；v4 零配置（CSS 入口 `@import "tailwindcss"`） |
| TypeScript | **5.x** | `tsc --noEmit` 只做类型检查 |
| Lint/格式 | **eslint 10**（flat）+ typescript-eslint + **prettier** | 格式归 prettier，eslint 用 eslint-config-prettier 让路 |
| 测试 | **vitest** + @testing-library/react + jsdom | |

## 二、package.json 骨架要点

- `"type": "module"`、`"private": true`、`engines.node >= 20`。
- scripts 八枚（缺一不可）：

```json
{
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview",
  "type-check": "tsc --noEmit",
  "lint": "eslint .",
  "lint:fix": "eslint . --fix",
  "format": "prettier --write .",
  "test": "vitest run"
}
```

- devDependencies 关键件：`@eslint/js` + `typescript-eslint` + `eslint-plugin-react-hooks` + `eslint-plugin-react-refresh` + `globals` + `eslint-config-prettier` + `prettier` + `prettier-plugin-tailwindcss` + `@types/node` + `@types/react` + `@types/react-dom` + 测试三件（`vitest` / `@testing-library/react` / `jsdom`）。

## 三、工程配置清单

- `vite.config.ts`：react 插件 + **tailwindcss 插件**（`@tailwindcss/vite`）+ `@` alias（`src/`）+ dev 代理（`/api` → 后端，端口对齐后端 SERVER_PORT）。
- **Tailwind 4**：CSS 入口一行 `@import "tailwindcss";` 即生效；与 antd 共存注意样式优先级（antd 的组件样式与 preflight 冲突时用 `@layer` 归位，不全局覆盖 antd 类）。
- `tsconfig.json`：strict、`jsx: react-jsx`、paths alias 与 vite 一致。
- **prettier**：`prettier.config.mjs`（**不用 `.prettierrc`**——strict JSON 写不了注释，调参理由无处记），`.prettierignore` 排 dist。
- `eslint.config.js`（flat）：基线见下，格式规则交给 `eslint-config-prettier` 关闭。
- `index.html` + `public/` + `src/`（main.tsx / App.tsx / 路由入口 + 全局 CSS 入口）。
- `.gitignore`：node_modules / dist / *.local。

格式基线（照抄即用，全仓唯一一份，子目录不另立）：

```js
// prettier.config.mjs
/** @type {import('prettier').Config} */
export default {
  // 单行宽度：TS 泛型 / JSX 嵌套在 80 下换行过碎，100 兼顾可读性与 diff 噪声
  printWidth: 100,
  // 缩进 2 空格，JS/TS/React 生态一致
  tabWidth: 2,
  // 行尾不写分号，全仓统一，避免两种风格混用
  semi: false,
  // 字符串单引号；JSX 属性保持默认双引号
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

Lint 基线（flat config，照抄即用）：

```js
// eslint.config.js
import js from '@eslint/js'
import tseslint from 'typescript-eslint'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import prettierConfig from 'eslint-config-prettier'
import globals from 'globals'

export default [
  // 构建 / 覆盖率产物不参与 lint
  { ignores: ['dist/', 'coverage/'] },
  // ESLint 官方推荐规则
  js.configs.recommended,
  // TypeScript 推荐规则（含 TS 解析器）
  ...tseslint.configs.recommended,
  // Hooks 规则（依赖数组、调用位置）
  reactHooks.configs['recommended-latest'],
  // Fast Refresh 约束：组件文件只导出组件
  reactRefresh.configs.vite,
  {
    languageOptions: {
      globals: globals.browser,
    },
  },
  // 末位关闭与 prettier 冲突的格式规则
  prettierConfig,
]
```

## 四、目录骨架

初始化必须落出页面目录 + 顶层共享层（细节与命名查 `react:react-coding-method` 第一节）：

- 页面 → `src/pages/<domain>/<Page>.tsx`；域内专属的组件/API/类型/hook 就近放 `src/pages/<domain>/`。
- 跨域共享 → 顶层 `src/components/`、`src/api/`、`src/hooks/`、`src/stores/`、`src/utils/`、`src/types/`。
- **禁**建 `src/features/`（不是本项目标准）；文件路由框架（Umi `src/pages/`、Next `app/`）沿用其路由目录，不另建并行体系。

## 五、测试基建

- vitest + jsdom 环境 + `@testing-library/jest-dom`（setup 文件引入）；测试目录起步 `tests/`。

## Checklist

- [ ] Node ≥20 + pnpm + Vite + React 19 + TS 5 + antd 6 + Tailwind 4，版本对表无漂移。
- [ ] 八个 scripts 齐（type-check / lint / format / test 在列）。
- [ ] eslint flat + **prettier（prettier.config.mjs）** + tsconfig strict + alias 前后端一致。
- [ ] Tailwind 4 经 vite 插件接入，CSS 入口 `@import "tailwindcss"`。
- [ ] vitest + testing-library + jsdom 配好，`pnpm test` 空跑绿。
- [ ] `pnpm dev` 起得来、代理到后端 health 可通。
