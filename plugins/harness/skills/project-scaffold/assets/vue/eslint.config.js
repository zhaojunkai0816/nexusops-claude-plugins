// eslint.config.js —— 前端 lint 基线（flat config；目录与页面框架按项目实际改，方向语义不变）
import js from '@eslint/js'
import eslintComments from '@eslint-community/eslint-plugin-eslint-comments'
import query from '@tanstack/eslint-plugin-query'
import vitest from '@vitest/eslint-plugin'
import boundaries from 'eslint-plugin-boundaries'
import importPlugin from 'eslint-plugin-import'
import jsdoc from 'eslint-plugin-jsdoc'
import prettierConfig from 'eslint-config-prettier'
import pluginVue from 'eslint-plugin-vue'
import testingLibrary from 'eslint-plugin-testing-library'
import globals from 'globals'
import tseslint from 'typescript-eslint'

import { DESIGN_IMPORT_PATTERNS, DESIGN_SYNTAX_RULES } from './eslint.design-rules.mjs'

// 共享层类型：跨页共享基建；全部类型之间可互引，禁引 views
const SHARED_TYPES = [
  'api',
  'components',
  'composables',
  'layouts',
  'lib',
  'stores',
  'styles',
  'theme',
  'types',
  'utils',
]

// 架构红线（导入类）：请求只在 api/ 层；Query 调用只在 composables 层；页面域不互引
const VIEW_IMPORT_BAN = {
  group: ['@/views/*'],
  message: '页面内部文件用相对路径引用本页，禁止引用 @/views/*（含自身 index.ts，防循环依赖）',
}
const AXIOS_BAN = {
  group: ['axios', 'axios/*'],
  message: '请求只在 src/api/ 层发起；UI 与 composables 经 api/ 函数 + Query composables。',
}
const QUERY_IMPORT_BAN = {
  group: ['@tanstack/vue-query'],
  importNames: [
    'useQuery',
    'useInfiniteQuery',
    'useQueries',
    'useSuspenseQuery',
    'useMutation',
    'useQueryClient',
  ],
  message:
    'useQuery / useMutation 只在 composables 层（src/composables、src/views/*/composables）使用；页面经 useXxx composable 取数。',
}

const restrictedImports = (patterns = [], paths = []) => [
  'error',
  {
    patterns: [...DESIGN_IMPORT_PATTERNS, ...patterns],
    ...(paths.length > 0 ? { paths } : {}),
  },
]

// 架构红线（语法类）
const QUERY_SYNTAX_RULES = [
  {
    selector:
      "CallExpression[callee.name=/^use(Query|InfiniteQuery|Queries|SuspenseQuery)$/] > ObjectExpression > Property[key.name='queryKey'][value.type='ArrayExpression']",
    message: 'queryKey 必须引用 query-keys.ts 工厂，禁内联数组字面量。',
  },
  {
    selector:
      "CallExpression[callee.name=/^use(Query|InfiniteQuery|Queries|SuspenseQuery)$/] > ObjectExpression > Property[key.name=/^(staleTime|gcTime|retry|refetchOnWindowFocus|refetchOnReconnect|refetchInterval)$/]",
    message:
      '查询默认策略集中在 src/api/query-client.ts，组件与 composable 不单独覆盖；确需覆盖时写 eslint-disable 并注明理由。',
  },
]
const FETCH_SYNTAX_RULES = [
  {
    selector: "CallExpression[callee.name='fetch']",
    message: '请求只在 src/api/ 层发起；经 api/ 函数 + Query composables 取数。',
  },
  {
    selector: "CallExpression[callee.object.name='window'][callee.property.name='fetch']",
    message: '请求只在 src/api/ 层发起；经 api/ 函数 + Query composables 取数。',
  },
]
const INDEX_SYNTAX_RULES = [
  { selector: 'ExportAllDeclaration', message: '禁 export *；页面出口显式命名导出。' },
  {
    selector: 'ExportNamedDeclaration:not([source])',
    message: 'index.ts 只做 re-export，禁在出口文件声明本地符号。',
  },
]

const TEST_FILES = ['src/**/*.test.{ts,tsx}', 'tests/**/*.{ts,tsx}']

export default [
  // 构建 / 覆盖率与 unplugin 生成物不参与 lint
  {
    ignores: [
      'dist/',
      'coverage/',
      'auto-imports.d.ts',
      'components.d.ts',
      'src/styles/generated/',
      'src/api/schema.gen.ts',
      'src/api/endpoints.gen.ts',
    ],
  },
  // ESLint 官方推荐规则
  js.configs.recommended,
  // TypeScript 推荐规则（含 TS 解析器）
  ...tseslint.configs.recommended,
  // 类型感知规则（仅 .ts；.vue 由 vue-tsc 类型检查兜底）
  ...tseslint.configs.recommendedTypeChecked.map((config) => ({
    ...config,
    files: ['src/**/*.ts', 'tests/**/*.ts'],
  })),
  {
    files: ['src/**/*.ts', 'tests/**/*.ts'],
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
  },
  // Vue 官方 flat 推荐预设
  ...pluginVue.configs['flat/recommended'],
  // .vue 的 <script lang="ts"> 交给 TS 解析器
  {
    files: ['**/*.vue'],
    languageOptions: {
      parserOptions: { parser: tseslint.parser },
    },
  },
  // TanStack Query 官方规则：exhaustive-deps / 禁解构结果 / 稳定 queryClient 等
  ...query.configs['flat/recommended'],
  // 禁悄悄绕过门禁：eslint-disable 必须带 -- 理由
  {
    plugins: { '@eslint-community/eslint-comments': eslintComments },
    rules: {
      ...eslintComments.configs.recommended.rules,
      '@eslint-community/eslint-comments/require-description': 'error',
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
  // 注释门：导出函数 / composable / 组件 / 类必须有 JSDoc 与描述
  {
    files: ['src/**/*.{ts,vue}', 'tests/**/*.{ts,tsx}'],
    ignores: ['src/views/*/index.ts'],
    ...jsdoc.configs['flat/recommended-typescript'],
    rules: {
      'jsdoc/require-jsdoc': [
        'error',
        {
          publicOnly: true,
          require: {
            FunctionDeclaration: true,
            MethodDefinition: true,
            ClassDeclaration: true,
            ArrowFunctionExpression: false,
            FunctionExpression: false,
          },
          contexts: ['ExportDefaultDeclaration', 'ExportNamedDeclaration'],
        },
      ],
      'jsdoc/require-description': 'error',
      'jsdoc/check-param-names': 'error',
      'jsdoc/check-tag-names': 'error',
      'jsdoc/no-blank-block-descriptions': 'error',
      'jsdoc/tag-lines': ['error', 'any', { startLines: 1 }],
      'jsdoc/no-types': 'error',
    },
  },
  // 架构边界：分层方向、页面域互引、循环依赖、参数上限（tsconfig 路径解析支撑 @/ 别名）
  {
    files: ['src/**/*.{ts,vue}'],
    ignores: ['**/*.test.ts', '**/*.spec.ts', '**/__tests__/**'],
    plugins: { boundaries, import: importPlugin },
    settings: {
      'import/resolver': {
        typescript: {
          project: './tsconfig.json',
          extensions: ['.ts', '.tsx', '.vue', '.js'],
        },
      },
      'boundaries/include': ['src/**/*.{ts,vue}'],
      'boundaries/elements': [
        { type: 'view', pattern: 'src/views/*', partialMatch: false },
        ...SHARED_TYPES.map((type) => ({
          type,
          pattern: `src/${type}`,
          partialMatch: false,
        })),
        { type: 'router', pattern: 'src/router', partialMatch: false },
      ],
    },
    rules: {
      'boundaries/dependencies': [
        'error',
        {
          default: 'disallow',
          message:
            '{{from.element.type}} 禁止依赖 {{to.element.type}}——跨域共享先提顶层，页面内部走相对路径',
          policies: [
            {
              from: { element: { type: 'view' } },
              allow: { to: { element: { types: SHARED_TYPES } } },
            },
            {
              from: { element: { types: SHARED_TYPES } },
              allow: { to: { element: { types: SHARED_TYPES } } },
            },
            {
              from: { element: { type: 'router' } },
              allow: { to: { element: { types: SHARED_TYPES } } },
            },
            {
              // router 只能走页面入口 index.ts；页面内部文件不对外暴露
              from: { element: { type: 'router' } },
              allow: { to: { element: { type: 'view', fileInternalPath: 'index.ts' } } },
            },
          ],
        },
      ],
      'import/no-cycle': ['error', { maxDepth: 1 }],
      'max-params': ['error', 4],
    },
  },
  // 业务页面与共享层（非 composables / 非 api / 非 router）：设计红线 + 架构红线合并成同一块。
  // flat config 同规则后写覆盖先写，no-restricted-syntax / no-restricted-imports 必须只在这一块声明。
  {
    files: [
      'src/{views,components,layouts,lib,stores,theme,styles,types,utils}/**/*.{ts,vue}',
    ],
    ignores: [
      'src/views/*/composables/**',
      'src/styles/generated/**',
      'src/**/*.test.ts',
    ],
    rules: {
      'no-restricted-imports': restrictedImports([
        VIEW_IMPORT_BAN,
        AXIOS_BAN,
        QUERY_IMPORT_BAN,
      ]),
      'no-restricted-syntax': [
        'error',
        ...DESIGN_SYNTAX_RULES,
        ...QUERY_SYNTAX_RULES,
        ...FETCH_SYNTAX_RULES,
      ],
    },
  },
  // 路由层：允许引 @/views/*，禁请求与 Query
  {
    files: ['src/router/**/*.{ts,vue}'],
    rules: {
      'no-restricted-imports': restrictedImports([AXIOS_BAN, QUERY_IMPORT_BAN]),
      'no-restricted-syntax': ['error', ...DESIGN_SYNTAX_RULES, ...FETCH_SYNTAX_RULES],
    },
  },
  // composables 层：允许 @tanstack/vue-query，禁直接请求；queryKey 必须走工厂
  {
    files: ['src/composables/**/*.{ts,vue}', 'src/views/*/composables/**/*.{ts,vue}'],
    ignores: ['src/**/*.test.ts'],
    rules: {
      'no-restricted-imports': restrictedImports([VIEW_IMPORT_BAN, AXIOS_BAN]),
      'no-restricted-syntax': [
        'error',
        ...DESIGN_SYNTAX_RULES,
        ...QUERY_SYNTAX_RULES,
        ...FETCH_SYNTAX_RULES,
      ],
    },
  },
  // api 层：纯请求 / 契约 / key 工厂，不依赖 Vue Query；axios 允许
  {
    files: ['src/api/**/*.{ts,vue}'],
    ignores: ['src/**/*.test.ts'],
    rules: {
      'no-restricted-imports': restrictedImports([VIEW_IMPORT_BAN, QUERY_IMPORT_BAN]),
      'no-restricted-syntax': ['error', ...DESIGN_SYNTAX_RULES],
    },
  },
  // 页面出口 index.ts：纯 re-export，禁 export * 与本地声明
  {
    files: ['src/views/*/index.ts'],
    rules: {
      'no-restricted-syntax': ['error', ...INDEX_SYNTAX_RULES],
    },
  },
  // 测试文件：Vitest + Testing Library 规则
  {
    ...vitest.configs.recommended,
    files: TEST_FILES,
  },
  {
    ...testingLibrary.configs['flat/vue'],
    files: TEST_FILES,
  },
  // 末位关闭与 prettier 冲突的格式规则
  prettierConfig,
]