---
name: react
description: React 前端项目初始化标准：Node 24 + pnpm + Vite 8 + React 19 + TypeScript 6 + Tailwind CSS 4 技术栈、UI 组件库选型（未确定默认 shadcn/ui，禁手搓基础组件；antd 6 可选）、工程配置清单（eslint flat/prettier/tsconfig/vite）、vitest 测试基建、scripts 约定。
---

# React 前端初始化标准

> ainmm:project-scaffold 的前端部件 reference（React 形态；Vue 形态见 [vue.md](vue.md)）。只定栈与配置清单；组件写法/目录组织查 `react:react-coding-style`「目录组织」节。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Node | ≥ 24（LTS） | engines 声明钉住 |
| 包管理 | pnpm | lockfile 进 git |
| 构建 | Vite 8 + `@vitejs/plugin-react`（6.x） | |
| React | 19 + react-dom | |
| 路由 | react-router 8 | |
| UI 库 | shadcn/ui（未确定时默认）/ antd 6（用户指定） | 禁止手搓基础组件；两套不混用 |
| 样式 | Tailwind CSS 4 + `@tailwindcss/vite` | 原子样式；v4 零配置（CSS 入口 `@import "tailwindcss"`） |
| TypeScript | 6.x | `tsc --noEmit` 只做类型检查 |
| Lint/格式 | eslint 10（flat）+ typescript-eslint + prettier | 格式归 prettier，eslint 用 eslint-config-prettier 让路 |
| 测试 | vitest 5 + @testing-library/react + jsdom | |

## 二、package.json 骨架要点

- `"type": "module"`、`"private": true`、`engines.node >= 24`。
- scripts（缺一不可）：

```json
{
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview",
  "type-check": "tsc --noEmit",
  "lint": "eslint .",
  "lint:fix": "eslint . --fix",
  "format": "prettier --write .",
  "format:check": "prettier --check .",
  "tokens:generate": "node scripts/design-tokens.mjs generate --tokens design-tokens.json --out src/styles/generated",
  "tokens:check": "node scripts/design-tokens.mjs check --tokens design-tokens.json --out src/styles/generated",
  "test": "vitest run"
}
```

- devDependencies 关键件：
  - `@eslint/js` + `typescript-eslint` + `eslint-plugin-react` + `eslint-plugin-react-hooks` + `eslint-plugin-react-refresh` + `eslint-plugin-jsdoc`（65.4.4，注释门）+ `globals` + `eslint-config-prettier`。
  - `prettier` + `prettier-plugin-tailwindcss` + `@types/node` + `@types/react` + `@types/react-dom` + 测试三件（`vitest` / `@testing-library/react` / `jsdom`）。

## 三、工程配置清单

### UI 组件库选型（必问，禁手搓）

- 初始化必须问清用哪个组件库，用户未确定 → 默认 shadcn/ui，已确定 antd / MUI / 自有库 → 按用户选择，不自作主张替换。
- 禁止手搓基础组件：按钮、输入框、下拉、弹窗、表格、Toast、日期选择等，不允许用裸 `div` + CSS 自行拼一套。库缺的组件先用 Radix primitives 组合，仍缺再自研，并在代码注释记录理由。
- shadcn/ui（源码级组件，不是依赖包）：`pnpm dlx shadcn@latest init` 生成 `components.json`，`pnpm dlx shadcn@latest add <component>` 按需加入；代码落在 `src/components/ui/`，允许按项目需要修改（这是它的设计，不视为改上游）。
- shadcn/ui 前置：Tailwind 4 + `@` alias + `cn()`（`clsx` + `tailwind-merge`）；图标用 `lucide-react`。组件库只选一套，不与另一套混用。
- antd 形态：日期用自带 dayjs（不引 moment）；Tailwind preflight 与 antd 样式冲突时用 `@layer` 归位，不全局覆盖 antd 类。

### 工程配置

- `vite.config.ts`：react 插件 + tailwindcss 插件（`@tailwindcss/vite`）+ `@` alias（`src/`）+ dev 代理（`/api` → 后端，端口对齐后端 SERVER_PORT）。
- Tailwind 4：CSS 入口一行 `@import "tailwindcss";` 即生效；与 antd 共存注意样式优先级（antd 的组件样式与 preflight 冲突时用 `@layer` 归位，不全局覆盖 antd 类）。
- 设计令牌（必配）：根 `design-tokens.json` 是唯一真相；按 `ui:design-system` 拷 `scripts/design-tokens.mjs`、生成 `src/styles/generated/`（CSS 主题变量 + TS 常量）；组件只用语义类（`bg-primary` / `text-ink` / `border-line` / `font-body` / `text-body`），值不从 Markdown 手抄。
- 设计红线（必配）：按 `ui:design-system` 落 `eslint.design-rules.mjs` 并在 `eslint.config.js` 引入，禁非选定组件库、禁令牌外色值、禁原生弹窗、禁整页跳转、图标只走项目图标层；`pnpm lint`（Gate1）强制。
- 通用技术红线（Snowflake ID 等）由 `nexusops-plugins lint --stack react` 兜底，与项目 eslint 并行。
- `project.yaml` 的 `nexusops.rules.css_prefix`（团队共享入库，读取用 `nexusops-plugins config rules.css_prefix`）配 `css_prefix: <命名空间>`，scoped css 类前缀，lint R07 B 档校验，缺失即拦。
- `tsconfig.json`：strict、`jsx: react-jsx`、paths alias 与 vite 一致。
- prettier：只留 `prettier.config.mjs`（不用 `.prettierrc`：strict JSON 写不了注释，调参理由无处记；同目录存在 `.prettierrc` 时它优先于 `prettier.config.mjs`，Tailwind 插件会静默失效），`.prettierignore` 排 dist；Gate1 跑 `pnpm format:check`。
- `eslint.config.js`（flat）：基线见下，格式规则交给 `eslint-config-prettier` 关闭。
- 注释门（必配）：`eslint-plugin-jsdoc` 65.4.4（`flat/recommended-typescript`）+ `require-jsdoc` / `require-param` / `require-returns` / 描述非空，导出函数 / hook / 组件 / 类必须有 JSDoc；TS 类型走签名，JSDoc 不写 `{type}`；块标签前空一行；`pnpm lint`（Gate1）强制，违规即红。
- `index.html` + `public/` + `src/`（main.tsx / App.tsx / 路由入口 + 全局 CSS 入口）。
- `.gitignore`：node_modules / dist / *.local。

### 契约生成接线（带 OpenAPI 后端的全栈项目必配；纯前端跳过）

- 仓库根 `openapi.json` 快照是前后端契约唯一交付真相（快照导出与门接线查 [java.md](java.md)）；本包只接消费端。
- devDependencies 加 `openapi-typescript`（^7），scripts 加两条（scripts 工作目录在包根，快照在仓库根，包更深时相对路径跟着调）：

```json
"openapi:gen": "openapi-typescript ../openapi.json -o src/api/schema.gen.ts",
"openapi:check": "mkdir -p node_modules/.cache && openapi-typescript ../openapi.json -o node_modules/.cache/schema.check.ts && diff src/api/schema.gen.ts node_modules/.cache/schema.check.ts"
```

- 生成物落顶层共享层 `src/api/schema.gen.ts`（入库，diff 可评审）；项目检查薄入口（Gate1）加契约过期门步骤跑 `openapi:check`。
- 消费纪律（域 `api.ts` type alias 自生成物、禁手写接口镜像、禁逐字段 mapper）查 `react:react-coding-style`「就近 API」节。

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
import react from 'eslint-plugin-react'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import prettierConfig from 'eslint-config-prettier'
import globals from 'globals'
import jsdoc from 'eslint-plugin-jsdoc'
import { designRules } from './eslint.design-rules.mjs'

export default [
  // 构建 / 覆盖率产物不参与 lint
  { ignores: ['dist/', 'coverage/'] },
  // ESLint 官方推荐规则
  js.configs.recommended,
  // TypeScript 推荐规则（含 TS 解析器）
  ...tseslint.configs.recommended,
  // React 规则（jsx-key / no-unknown-property / no-danger 等）
  react.configs.flat.recommended,
  react.configs.flat['jsx-runtime'],
  // TS 项目由类型系统管 props，不跑 prop-types
  { rules: { 'react/prop-types': 'off' } },
  // Hooks 规则（依赖数组、调用位置）
  reactHooks.configs['recommended-latest'],
  // Fast Refresh 约束：组件文件只导出组件
  reactRefresh.configs.vite,
  // 项目设计红线（令牌色值 / 组件库 / 原生弹窗 / 整页跳转）
  ...designRules,
  {
    languageOptions: {
      globals: globals.browser,
    },
  },
  // 注释门：导出函数 / hook / 组件 / 类必须有 JSDoc，参数与返回值说明完整
  jsdoc.configs['flat/recommended-typescript'],
  {
    rules: {
      'jsdoc/require-jsdoc': ['error', {
        publicOnly: true,
        require: {
          FunctionDeclaration: true,
          MethodDefinition: true,
          ClassDeclaration: true,
          ArrowFunctionExpression: false,
          FunctionExpression: false,
        },
        contexts: ['ExportDefaultDeclaration', 'ExportNamedDeclaration'],
      }],
      'jsdoc/require-description': 'error',
      'jsdoc/require-param': 'error',
      'jsdoc/require-param-description': 'error',
      'jsdoc/require-returns': 'error',
      'jsdoc/require-returns-description': 'error',
      'jsdoc/check-param-names': 'error',
      'jsdoc/check-tag-names': 'error',
      'jsdoc/no-blank-block-descriptions': 'error',
      'jsdoc/tag-lines': ['error', 'any', { startLines: 1 }],
      'jsdoc/no-types': 'error',
    },
  },
  // 末位关闭与 prettier 冲突的格式规则
  prettierConfig,
]
```

## 四、目录骨架

初始化必须落出页面目录 + 顶层共享层（细节与命名查 `react:react-coding-style`「目录组织」节）：

- 页面 → `src/pages/<domain>/<Page>.tsx`；域内专属的组件/API/类型/hook 就近放 `src/pages/<domain>/`。
- 跨域共享 → 顶层 `src/components/`、`src/api/`、`src/hooks/`、`src/stores/`、`src/utils/`、`src/types/`。
- shadcn/ui 组件落 `src/components/ui/`（CLI add 生成，不手写基础控件），业务组合组件放 `src/components/business/`。
- 禁建 `src/features/`（不是本项目标准）；文件路由框架（Umi `src/pages/`、Next `app/`）沿用其路由目录，不另建并行体系。
- 初始化边界：只落应用壳/欢迎页与空页面目录，不建业务页面/业务组件/业务接口，业务页面由需求开发按上述落位规则新增。

## 五、测试基建

- vitest + jsdom 环境 + `@testing-library/jest-dom`（setup 文件引入）；测试目录起步 `tests/`。

## 六、分层边界基线（eslint-plugin-boundaries）

`react:react-coding-style` 目录组织的机器投影：分层方向、参数上限（>4 收拢参数对象）、循环依赖三件机械强制。`eslint-plugin-boundaries` 需显式安装（`pnpm add -D eslint-plugin-boundaries`），`import/no-cycle` 来自 `eslint-plugin-import`。

```js
// eslint.config.mjs 追加（flat config；目录与页面框架按项目实际改，方向语义不变）
import boundaries from 'eslint-plugin-boundaries'

{
  files: ['src/**/*.{ts,tsx}'],
  plugins: { boundaries },
  settings: {
    'boundaries/include': ['src/**/*.{ts,tsx}'],
    'boundaries/elements': [
      { type: 'shared', pattern: ['src/{api,components,hooks,layouts,stores,styles,types,utils}/**'], mode: 'full' },
      { type: 'router', pattern: ['src/router/**'], mode: 'full' },
      { type: 'domain', pattern: ['src/pages/(*):domain/**'], mode: 'full' },
    ],
  },
  rules: {
    'boundaries/element-types': [
      'error',
      {
        default: 'disallow',
        message: '${file.type}(${file.domain}) 禁止依赖 ${dependency.type}(${dependency.domain})——跨域共享先提顶层',
        rules: [
          { from: 'domain', allow: ['shared', 'same'] },
          { from: 'shared', allow: ['shared'] },
          { from: 'router', allow: ['shared', 'domain'] },
        ],
      },
    ],
    'max-params': ['error', 4],
    'import/no-cycle': ['error', { maxDepth: 1 }],
  },
}
```

- `allow: ['same']` 指捕获域相同的实例；文件路由框架（Next `app/` 等）把 `domain` pattern 对齐路由目录，`router` 对应路由清单文件。
- 违规修复：跨域互引 → 提顶层共享；共享层引页面 → 被引部分下沉共享层；参数 >4 → 收拢参数对象；环 → 拆下沉公共依赖。
- 配置落好后无新增命令，Gate1 `pnpm lint` 一并跑、零错才算过；项目已有配置以项目为准。

## 七、变异测试（按需）

- 引擎：StrykerJS **10.1.1** + `@stryker-mutator/vitest-runner` **10.1.1**；Vitest 必须 >= 2。
- pnpm 严格依赖布局下，`stryker.config.json` 必须显式声明 `plugins`，否则 Stryker 报 `Cannot find TestRunner plugin "vitest"`。
- 只跑纯逻辑模块；展示组件、`.tsx` 渲染分支不跑。
- 配置与脚本从 `code-quality:mutation-testing` 的 `references/web-stryker.md` 与 `assets/` 拷贝；`pnpm test:mutation` 入口，报告落 `reports/mutation/` 并 gitignore。

```json
{
  "testRunner": "vitest",
  "plugins": ["@stryker-mutator/vitest-runner"],
  "mutate": ["src/{api,lib,utils,stores}/**/*.ts", "!**/*.test.ts"],
  "thresholds": { "high": 80, "low": 60, "break": 50 }
}
```

## Checklist

- [ ] Node ≥24 + pnpm + Vite 8 + React 19 + TS 6 + Tailwind 4，版本对表无漂移。
- [ ] UI 组件库已确认：未确定用 shadcn/ui，已定 antd/MUI 按用户；无手搓基础组件；两套不混用。
- [ ] scripts 齐（type-check / lint / format / format:check / tokens:generate / tokens:check / test 在列）。
- [ ] eslint flat + prettier（prettier.config.mjs，无 `.prettierrc`）+ tsconfig strict + alias 前后端一致；`pnpm format:check` 零差异。
- [ ] 注释门落：`eslint-plugin-jsdoc` 已配，导出函数 / hook / 组件 / 类 JSDoc 完整，`pnpm lint` 零错。
- [ ] `eslint-plugin-react` 已配（recommended + jsx-runtime），`react/prop-types` 关闭。
- [ ] Tailwind 4 经 vite 插件接入，CSS 入口 `@import "tailwindcss"`。
- [ ] 设计令牌：根 `design-tokens.json` 存在，`scripts/design-tokens.mjs` 已拷，`src/styles/generated/` 已生成且 `pnpm tokens:check` 零漂移；DESIGN.md 无令牌值副本。
- [ ] 设计红线：`eslint.design-rules.mjs` 已落并接入 `eslint.config.js`；禁非选定组件库 / 令牌外色值 / 原生弹窗 / 整页跳转 / 直引图标库零命中。
- [ ] `project.yaml` 已配 `nexusops.rules.css_prefix`（随项目提交）。
- [ ] vitest + testing-library + jsdom 配好，`pnpm test` 空跑绿。
- [ ] 契约生成接线（全栈项目）：`openapi:gen` 出 `src/api/schema.gen.ts` 且契约过期门绿。
- [ ] `pnpm dev` 起得来、代理到后端 health 可通。
