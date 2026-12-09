---
name: vue
description: Vue 前端项目初始化标准：Node 24 + pnpm + Vite 8 + Vue 3.5 + TypeScript 6 + vue-router 5 + pinia 4 + element-plus + Tailwind CSS 技术栈、工程配置清单（eslint flat/prettier/tsconfig/vite/按需自动导入）、vitest 测试基建、scripts 约定。
---

# Vue 前端初始化标准

> ainmm:project-scaffold 的前端部件 reference（Vue 形态；React 形态见 [react.md](react.md)）。只定栈与配置清单；组件写法/组合式 API/目录组织查 `vue:vue-coding-style`（目录骨架细节查 `vue:vue-coding-style`「一、目录与落位」节）。

## 一、版本基线

| 项 | 版本 | 说明 |
| --- | --- | --- |
| Node | ≥ 24（LTS） | engines 声明钉住 |
| 包管理 | pnpm | lockfile 进 git |
| 构建 | Vite 8 + `@vitejs/plugin-vue`（6.x） | |
| Vue | 3.5.x | 组合式 API 基线 |
| 路由 | vue-router 5 | |
| 状态 | pinia 4 | Vue 3 官方配套 |
| UI 库 | element-plus + `@element-plus/icons-vue` | 默认组件库；日期依赖自带 dayjs |
| 样式 | Tailwind CSS 4 + `@tailwindcss/vite` | 原子样式；v4 零配置（CSS 入口 `@import "tailwindcss"`） |
| TypeScript | 6.x | `vue-tsc --noEmit` 类型检查 |
| Lint/格式 | eslint 10（flat）+ `eslint-plugin-vue` + typescript-eslint + prettier | 格式归 prettier，eslint 用 eslint-config-prettier 让路 |
| 测试 | vitest 5 + `@vue/test-utils` + jsdom | |

## 二、package.json 骨架要点

- `"type": "module"`、`"private": true`、`engines.node >= 24`。
- scripts 十一枚（缺一不可）：

```json
{
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview",
  "type-check": "vue-tsc --noEmit",
  "lint": "eslint .",
  "lint:fix": "eslint . --fix",
  "format": "prettier --write .",
  "format:check": "prettier --check .",
  "tokens:generate": "node scripts/design-tokens.mjs generate --tokens design-tokens.json --out src/styles/generated",
  "tokens:check": "node scripts/design-tokens.mjs check --tokens design-tokens.json --out src/styles/generated",
  "test": "vitest run"
}
```

- devDependencies 关键件：`@eslint/js` + `eslint-plugin-vue` + `typescript-eslint` + `eslint-plugin-jsdoc`（65.4.4，注释门）+ `globals` + `eslint-config-prettier` + `prettier` + `prettier-plugin-tailwindcss` + `@types/node` + 测试三件（`vitest` / `@vue/test-utils` / `jsdom`）。

## 三、工程配置清单

### UI 组件库选型（必问，禁手搓）

- 初始化必须问清用哪个组件库，用户未确定 → 默认 element-plus，已确定 Naive UI / Ant Design Vue / 自有库 → 按用户选择。
- 禁止手搓基础组件：按钮、输入框、下拉、弹窗、表格、Toast、日期选择等，不允许用裸 `div` + CSS 自行拼一套。库缺的组件先用库内基础件组合，仍缺再自研并记录理由。
- shadcn/ui 仅 React；Vue 侧 shadcn-vue 是社区移植，用户明确要 shadcn 风格时再评估引入，默认仍用 element-plus。组件库只选一套。
- element-plus：按需自动导入（`unplugin-auto-import` + `unplugin-vue-components`）；图标用 `@element-plus/icons-vue`；日期用自带 dayjs。

### 工程配置

- `vite.config.ts`：vue 插件 + tailwindcss 插件（`@tailwindcss/vite`）+ `@` alias（`src/`）+ dev 代理（`/api` → 后端，端口对齐后端 SERVER_PORT）。
- element-plus 按需自动导入：`unplugin-auto-import` + `unplugin-vue-components`（`ElementPlusResolver`），模板组件/ElMessage 等 API 免手动 import，样式随组件按需注入。
- Tailwind 4：CSS 入口一行 `@import "tailwindcss";` 即生效；与 element-plus 共存注意样式优先级（冲突时 `@layer` 归位，不全局覆盖组件库类）。
- 设计令牌（必配）：根 `design-tokens.json` 是唯一真相；按 `ui:design-system` 拷 `scripts/design-tokens.mjs`、生成 `src/styles/generated/`（CSS 主题变量 + TS 常量）；组件只用语义类，值不从 Markdown 手抄。
- 设计红线（必配）：按 `ui:design-system` 落 `eslint.design-rules.mjs` 并在 `eslint.config.js` 引入；Vue 模板选择器按 `eslint-plugin-vue` AST 适配，禁非选定组件库、禁令牌外色值、禁原生弹窗、禁整页跳转、图标只走项目图标层。
- 通用技术红线（Snowflake ID 等）由 `nexusops-plugins lint --stack vue` 兜底，与项目 eslint 并行。
- `tsconfig.json`：strict + paths alias 与 vite 一致；类型检查用 `vue-tsc`（认识 .vue 单文件）。
- prettier：只留 `prettier.config.mjs`（不用 `.prettierrc`：strict JSON 写不了注释，调参理由无处记；同目录存在 `.prettierrc` 时它优先，Tailwind 插件静默失效），`.prettierignore` 排 dist；Gate1 跑 `pnpm format:check`。
- `eslint.config.js`（flat）：基线见下，格式规则交给 `eslint-config-prettier` 关闭。
- 注释门（必配）：`eslint-plugin-jsdoc` 65.4.4（`flat/recommended-typescript`）+ `require-jsdoc` / `require-param` / `require-returns` / 描述非空，导出函数 / composable / 组件 / 类必须有 JSDoc；TS 类型走签名，JSDoc 不写 `{type}`；块标签前空一行；`pnpm lint`（Gate1）强制，违规即红。
- `index.html` + `public/` + `src/` 起步（main.ts / App.vue / router 入口 / stores / 全局 CSS 入口）。
- `.gitignore`：node_modules / dist / *.local / auto-imports.d.ts、components.d.ts（unplugin 生成物）。

### 契约生成接线（带 OpenAPI 后端的全栈项目必配；纯前端跳过）

- 仓库根 `openapi.json` 快照是前后端契约唯一交付真相（快照导出与门接线查 [java.md](java.md)）；本包只接消费端。
- devDependencies 加 `openapi-typescript`（^7），scripts 加两条（scripts 工作目录在包根，快照在仓库根，包更深时相对路径跟着调）：

```json
"openapi:gen": "openapi-typescript ../openapi.json -o src/api/schema.gen.ts",
"openapi:check": "mkdir -p node_modules/.cache && openapi-typescript ../openapi.json -o node_modules/.cache/schema.check.ts && diff src/api/schema.gen.ts node_modules/.cache/schema.check.ts"
```

- 生成物落顶层共享层 `src/api/schema.gen.ts`（入库，diff 可评审）；项目检查薄入口（Gate1）加契约过期门步骤跑 `openapi:check`。
- 消费纪律（域 `api.ts` type alias 自生成物、禁手写接口镜像、禁逐字段 mapper）查 `vue:vue-coding-style`「就近 API」节。

格式基线（照抄即用，全仓唯一一份，子目录不另立）：

```js
// prettier.config.mjs
/** @type {import('prettier').Config} */
export default {
  // 单行宽度：模板属性 / 泛型在 80 下换行过碎，100 兼顾可读性与 diff 噪声
  printWidth: 100,
  // 缩进 2 空格，JS/TS/Vue 生态一致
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

Lint 基线（flat config，照抄即用）：

```js
// eslint.config.js
import js from '@eslint/js'
import pluginVue from 'eslint-plugin-vue'
import tseslint from 'typescript-eslint'
import prettierConfig from 'eslint-config-prettier'
import globals from 'globals'
import jsdoc from 'eslint-plugin-jsdoc'

export default [
  // 构建 / 覆盖率产物与 unplugin 生成物不参与 lint
  { ignores: ['dist/', 'coverage/', 'auto-imports.d.ts', 'components.d.ts'] },
  // ESLint 官方推荐规则
  js.configs.recommended,
  // TypeScript 推荐规则（含 TS 解析器）
  ...tseslint.configs.recommended,
  // Vue 官方 flat 推荐预设
  ...pluginVue.configs['flat/recommended'],
  // .vue 的 <script lang="ts"> 交给 TS 解析器
  {
    files: ['**/*.vue'],
    languageOptions: {
      parserOptions: { parser: tseslint.parser },
    },
  },
  {
    languageOptions: {
      globals: { ...globals.browser, ...globals.node },
    },
    rules: {
      // 组件名多词 + PascalCase，防止与原生 HTML 标签冲突
      'vue/multi-word-component-names': 'error',
      'vue/component-definition-name-casing': ['error', 'PascalCase'],
      'vue/component-name-in-template-casing': ['error', 'PascalCase'],
      // props 只读，禁止子组件直接改（响应性红线）
      'vue/no-mutating-props': 'error',
      // emits 必须显式声明（类型推导 + 审查可查）
      'vue/require-explicit-emits': 'error',
      // v-html 有 XSS 风险，出现即需人工复核
      'vue/no-v-html': 'warn',
      // 未使用变量：模板交给 vue 规则，脚本交给 TS 规则
      'vue/no-unused-vars': 'error',
      '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
      // 控制台只保留 warn/error；生产收紧交给构建 / CI
      'no-console': ['warn', { allow: ['warn', 'error'] }],
    },
  },
  // 注释门：导出函数 / composable / 组件 / 类必须有 JSDoc，参数与返回值说明完整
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

初始化必须落出页面目录 + 顶层共享层（细节与命名查 `vue:vue-coding-style`「一、目录与落位」节）：

- 页面 → `src/views/<domain>/<Page>.vue`；域内专属的组件/API/类型/composable 就近放 `src/views/<domain>/`。
- 跨域共享 → 顶层 `src/components/`、`src/api/`、`src/composables/`、`src/stores/`、`src/utils/`、`src/types/`。
- 禁建 `src/features/`（不是本项目标准）；Vue 文件路由框架（Nuxt）沿用其 `pages/`，不另建 `views/`。
- 初始化边界：只落应用壳/欢迎页与空页面目录，不建业务页面/业务组件/业务接口，业务页面由需求开发按上述落位规则新增。

## 五、测试基建

- vitest + jsdom 环境 + `@vue/test-utils`（mount/shallowMount）；测试目录起步 `tests/`。

## 六、分层边界基线（eslint-plugin-boundaries）

`vue:vue-coding-style`「一、目录与落位」依赖方向单向的机器投影：分层方向、参数上限（>4 收拢参数对象）、循环依赖三件机械强制。`eslint-plugin-boundaries` 需显式安装（`pnpm add -D eslint-plugin-boundaries`），`import/no-cycle` 来自 `eslint-plugin-import`。

```js
// eslint.config.mjs 追加（flat config；目录按项目实际改，方向语义不变）
import boundaries from 'eslint-plugin-boundaries'

{
  files: ['src/**/*.{ts,vue}'],
  plugins: { boundaries },
  settings: {
    'boundaries/include': ['src/**/*.{ts,vue}'],
    'boundaries/elements': [
      { type: 'shared', pattern: ['src/{api,components,composables,layouts,stores,styles,types,utils}/**'], mode: 'full' },
      { type: 'router', pattern: ['src/router/**'], mode: 'full' },
      { type: 'domain', pattern: ['src/views/(*):domain/**'], mode: 'full' },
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

- `allow: ['same']` 指捕获域相同的实例（页面域只可引自己域）；文件路由框架把 `domain` pattern 对齐路由目录，`router` 对应路由清单文件。
- 违规修复：跨域互引 → 提顶层共享；共享层引页面 → 被引部分下沉共享层；参数 >4 → 收拢参数对象；环 → 拆下沉公共依赖。
- 配置落好后无新增命令，Gate1 `pnpm lint` 一并跑、零错才算过；项目已有配置以项目为准。

## Checklist

- [ ] Node ≥24 + pnpm + Vite 8 + Vue 3.5 + vue-router 5 + pinia 4 + TS 6 + element-plus + Tailwind 4，版本对表无漂移。
- [ ] UI 组件库已确认：未确定用 element-plus，已定其他按用户；无手搓基础组件；只选一套。
- [ ] scripts 齐（type-check 用 vue-tsc / lint / format / format:check / tokens:generate / tokens:check / test 在列）。
- [ ] eslint flat（vue 插件）+ prettier（prettier.config.mjs，无 `.prettierrc`）+ tsconfig strict + alias 前后端一致；`pnpm format:check` 零差异。
- [ ] 注释门落：`eslint-plugin-jsdoc` 已配，导出函数 / composable / 组件 / 类 JSDoc 完整，`pnpm lint` 零错。
- [ ] element-plus 经 unplugin 按需自动导入配置好。
- [ ] Tailwind 4 经 vite 插件接入，CSS 入口 `@import "tailwindcss"`。
- [ ] 设计令牌：根 `design-tokens.json` 存在，`scripts/design-tokens.mjs` 已拷，`src/styles/generated/` 已生成且 `pnpm tokens:check` 零漂移；DESIGN.md 无令牌值副本。
- [ ] 设计红线：`eslint.design-rules.mjs` 已落并接入；禁非选定组件库 / 令牌外色值 / 原生弹窗 / 整页跳转 / 直引图标库零命中。
- [ ] vitest + @vue/test-utils + jsdom 配好，`pnpm test` 空跑绿。
- [ ] 契约生成接线（全栈项目）：`openapi:gen` 出 `src/api/schema.gen.ts` 且契约过期门绿。
- [ ] `pnpm dev` 起得来、代理到后端 health 可通。
