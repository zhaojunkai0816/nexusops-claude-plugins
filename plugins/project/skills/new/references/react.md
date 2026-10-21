---
name: react
description: React 前端项目初始化标准：Node 20 + pnpm + Vite + React 19 + TypeScript 5 + antd 6 + Tailwind CSS 技术栈、工程配置清单（eslint flat/prettier/tsconfig/vite）、vitest 测试基建、scripts 约定。
---

# React 前端初始化标准

> project:new 的前端部件 reference（React 形态；Vue 形态见 [vue.md](vue.md)）。只定**栈与配置清单**；组件写法/feature 组织查 `react:react-coding-method`。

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

- devDependencies 关键件：`@eslint/js` + `typescript-eslint` + `eslint-plugin-react-hooks` + `eslint-plugin-react-refresh` + `globals` + `eslint-config-prettier` + `prettier` + `@types/node` + `@types/react` + `@types/react-dom` + 测试三件（`vitest` / `@testing-library/react` / `jsdom`）。

## 三、工程配置清单

- `vite.config.ts`：react 插件 + **tailwindcss 插件**（`@tailwindcss/vite`）+ `@` alias（`src/`）+ dev 代理（`/api` → 后端，端口对齐后端 SERVER_PORT）。
- **Tailwind 4**：CSS 入口一行 `@import "tailwindcss";` 即生效；与 antd 共存注意样式优先级（antd 的组件样式与 preflight 冲突时用 `@layer` 归位，不全局覆盖 antd 类）。
- `tsconfig.json`：strict、`jsx: react-jsx`、paths alias 与 vite 一致。
- **prettier**：`.prettierrc` 最小配置（printWidth/semi 等按团队口味定一次全局统一），`.prettierignore` 排 dist。
- `eslint.config.js`（flat）：`@eslint/js` + `typescript-eslint` + react-hooks/react-refresh + globals，末位挂 `eslint-config-prettier`。
- `index.html` + `public/` + `src/`（main.tsx / App.tsx / 路由入口 + 全局 CSS 入口）。
- `.gitignore`：node_modules / dist / *.local。

## 四、测试基建

- vitest + jsdom 环境 + `@testing-library/jest-dom`（setup 文件引入）；测试目录起步 `tests/`。

## Checklist

- [ ] Node ≥20 + pnpm + Vite + React 19 + TS 5 + antd 6 + Tailwind 4，版本对表无漂移。
- [ ] 八个 scripts 齐（type-check / lint / format / test 在列）。
- [ ] eslint flat + **prettier（.prettierrc）** + tsconfig strict + alias 前后端一致。
- [ ] Tailwind 4 经 vite 插件接入，CSS 入口 `@import "tailwindcss"`。
- [ ] vitest + testing-library + jsdom 配好，`pnpm test` 空跑绿。
- [ ] `pnpm dev` 起得来、代理到后端 health 可通。
