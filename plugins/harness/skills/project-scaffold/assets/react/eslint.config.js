// eslint.config.js —— 前端 lint 基线（flat config；目录与页面框架按项目实际改，方向语义不变）
import js from '@eslint/js'
import eslintComments from '@eslint-community/eslint-plugin-eslint-comments'
import query from '@tanstack/eslint-plugin-query'
import vitest from '@vitest/eslint-plugin'
import boundaries from 'eslint-plugin-boundaries'
import importPlugin from 'eslint-plugin-import'
import jsdoc from 'eslint-plugin-jsdoc'
import jsxA11y from 'eslint-plugin-jsx-a11y'
import prettierConfig from 'eslint-config-prettier'
import react from 'eslint-plugin-react'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import testingLibrary from 'eslint-plugin-testing-library'
import globals from 'globals'
import tseslint from 'typescript-eslint'

import { DESIGN_IMPORT_PATTERNS, DESIGN_SYNTAX_RULES } from './eslint.design-rules.mjs'

// 共享层类型：跨页共享基建；全部类型之间可互引，禁引 pages
const SHARED_TYPES = [
  'api',
  'components',
  'hooks',
  'layouts',
  'lib',
  'stores',
  'styles',
  'theme',
  'types',
  'utils',
]

// 架构红线（导入类）：请求只在 api/ 层；Query 调用只在 hooks 层；页面域不互引
const PAGE_IMPORT_BAN = {
  group: ['@/pages/*'],
  message: '页面内部文件用相对路径引用本页，禁止引用 @/pages/*（含自身 index.ts，防循环依赖）',
}
const AXIOS_BAN = {
  group: ['axios', 'axios/*'],
  message: '请求只在 src/api/ 层发起；UI 与 hooks 经 api/ 函数 + Query hooks。',
}
const QUERY_IMPORT_BAN = {
  group: ['@tanstack/react-query'],
  importNames: [
    'useQuery',
    'useInfiniteQuery',
    'useQueries',
    'useSuspenseQuery',
    'useMutation',
    'useQueryClient',
  ],
  message: 'useQuery / useMutation 只在 hooks 层（src/hooks、src/pages/*/hooks）使用；组件经 useXxx hook 取数。',
}
const FEATURES_BAN = {
  group: ['@/features/*'],
  message: '禁建 src/features/；页面域放 src/pages/<domain>/。',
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
      '查询默认策略集中在 src/api/query-client.ts，组件与 hook 不单独覆盖；确需覆盖时写 eslint-disable 并注明理由。',
  },
]
const FETCH_SYNTAX_RULES = [
  {
    selector: "CallExpression[callee.name='fetch']",
    message: '请求只在 src/api/ 层发起；经 api/ 函数 + Query hooks 取数。',
  },
  {
    selector: "CallExpression[callee.object.name='window'][callee.property.name='fetch']",
    message: '请求只在 src/api/ 层发起；经 api/ 函数 + Query hooks 取数。',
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
  // 构建 / 覆盖率 / OpenAPI 生成物不参与 lint（生成物禁手改，重生成即可再制）
  {
    ignores: [
      'dist/',
      'coverage/',
      'src/styles/generated/',
      'src/api/schema.gen.ts',
      'src/api/endpoints.gen.ts',
    ],
  },
  // ESLint 官方推荐规则
  js.configs.recommended,
  // TypeScript 推荐规则（含 TS 解析器）
  ...tseslint.configs.recommended,
  // 类型感知规则（仅业务 TS/TSX）：浮空 Promise、误用 Promise、await 非 Thenable 等
  ...tseslint.configs.recommendedTypeChecked.map((config) => ({
    ...config,
    files: ['src/**/*.{ts,tsx}', 'tests/**/*.{ts,tsx}'],
  })),
  {
    files: ['src/**/*.{ts,tsx}', 'tests/**/*.{ts,tsx}'],
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
  },
  // React 规则（jsx-key / no-unknown-property / no-danger 等）
  react.configs.flat.recommended,
  react.configs.flat['jsx-runtime'],
  // TS 项目由类型系统管 props，不跑 prop-types
  { rules: { 'react/prop-types': 'off' } },
  // Hooks 规则（依赖数组、调用位置）
  reactHooks.configs.flat['recommended-latest'],
  // Fast Refresh 约束：组件文件只导出组件
  reactRefresh.configs.vite,
  // 可访问性：jsx-a11y 推荐规则
  {
    ...jsxA11y.flatConfigs.recommended,
    rules: {
      ...jsxA11y.flatConfigs.recommended.rules,
      // 对话框 / 表单首输入项自动聚焦属有意设计
      'jsx-a11y/no-autofocus': 'off',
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
      globals: globals.browser,
    },
    settings: {
      react: { version: 'detect' },
    },
  },
  // 注释门：导出函数 / hook / 组件 / 类必须有 JSDoc 与描述
  {
    files: ['src/**/*.{ts,tsx}', 'tests/**/*.{ts,tsx}'],
    ignores: ['src/pages/*/index.ts'],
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
    files: ['src/**/*.{ts,tsx}'],
    ignores: ['**/*.test.{ts,tsx}', '**/__tests__/**'],
    plugins: { boundaries, import: importPlugin },
    settings: {
      'import/resolver': { typescript: { project: './tsconfig.json' } },
      'boundaries/include': ['src/**/*.{ts,tsx}'],
      'boundaries/elements': [
        { type: 'page', pattern: 'src/pages/*', partialMatch: false },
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
              from: { element: { type: 'page' } },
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
              allow: { to: { element: { type: 'page', fileInternalPath: 'index.ts' } } },
            },
          ],
        },
      ],
      'import/no-cycle': ['error', { maxDepth: 1 }],
      'max-params': ['error', 4],
    },
  },
  // 业务页面与共享层（非 hooks / 非 api / 非 router）：设计红线 + 架构红线合并成同一块。
  // flat config 同规则后写覆盖先写，no-restricted-syntax / no-restricted-imports 必须只在这一块声明。
  {
    files: ['src/{pages,components,layouts,lib,stores,theme,styles,types,utils}/**/*.{ts,tsx}'],
    ignores: [
      'src/pages/*/hooks/**',
      'src/components/ui/**',
      'src/styles/generated/**',
      'src/**/*.test.{ts,tsx}',
    ],
    rules: {
      'no-restricted-imports': restrictedImports([
        PAGE_IMPORT_BAN,
        AXIOS_BAN,
        QUERY_IMPORT_BAN,
        FEATURES_BAN,
      ]),
      'no-restricted-syntax': [
        'error',
        ...DESIGN_SYNTAX_RULES,
        ...QUERY_SYNTAX_RULES,
        ...FETCH_SYNTAX_RULES,
      ],
    },
  },
  // 路由层：允许引 @/pages/*，禁请求与 Query
  {
    files: ['src/router/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': restrictedImports([AXIOS_BAN, QUERY_IMPORT_BAN, FEATURES_BAN]),
      'no-restricted-syntax': ['error', ...DESIGN_SYNTAX_RULES, ...FETCH_SYNTAX_RULES],
    },
  },
  // hooks 层：允许 @tanstack/react-query，禁直接请求；queryKey 必须走工厂
  {
    files: ['src/hooks/**/*.{ts,tsx}', 'src/pages/*/hooks/**/*.{ts,tsx}'],
    ignores: ['src/**/*.test.{ts,tsx}'],
    rules: {
      'no-restricted-imports': restrictedImports([PAGE_IMPORT_BAN, AXIOS_BAN, FEATURES_BAN]),
      'no-restricted-syntax': [
        'error',
        ...DESIGN_SYNTAX_RULES,
        ...QUERY_SYNTAX_RULES,
        ...FETCH_SYNTAX_RULES,
      ],
    },
  },
  // api 层：纯请求 / 契约 / key 工厂，不依赖 React Query；axios 允许
  {
    files: ['src/api/**/*.{ts,tsx}'],
    ignores: ['src/**/*.test.{ts,tsx}'],
    rules: {
      'no-restricted-imports': restrictedImports([PAGE_IMPORT_BAN, QUERY_IMPORT_BAN, FEATURES_BAN]),
      'no-restricted-syntax': ['error', ...DESIGN_SYNTAX_RULES],
    },
  },
  // UI 基础组件层（shadcn/ui）：不取数、不调用 Query
  {
    files: ['src/components/ui/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': restrictedImports([AXIOS_BAN, QUERY_IMPORT_BAN, FEATURES_BAN]),
    },
  },
  // 页面出口 index.ts：纯 re-export，禁 export * 与本地声明
  {
    files: ['src/pages/*/index.ts'],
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
    ...testingLibrary.configs['flat/react'],
    files: TEST_FILES,
  },
  // 末位关闭与 prettier 冲突的格式规则
  prettierConfig,
]