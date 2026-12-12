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
