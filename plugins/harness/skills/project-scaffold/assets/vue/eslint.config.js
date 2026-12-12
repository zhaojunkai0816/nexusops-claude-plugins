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
