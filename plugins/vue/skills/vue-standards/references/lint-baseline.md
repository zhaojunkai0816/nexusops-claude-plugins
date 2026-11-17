# lint-baseline —— Vue 项目 ESLint + Prettier 基线

Vue 项目的 lint 基线（项目已有配置以项目为准，缺配置的项目按此起步）：

```js
// eslint 关键 Vue 规则（在 eslint-plugin-vue flat/recommended + prettier 兼容层之上追加）
{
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
  // 控制台只保留 warn/error（不依赖 NODE_ENV，生产收紧交给构建 / CI）
  'no-console': ['warn', { allow: ['warn', 'error'] }],
}
```

```js
// prettier.config.mjs 基线（全仓一份，子目录不另立；不用 .prettierrc——strict JSON 写不了注释）
/** @type {import('prettier').Config} */
export default {
  // 单行宽度：模板属性 / 泛型在 80 下换行过碎，100 兼顾可读性与 diff 噪声
  printWidth: 100,
  // 缩进 2 空格
  tabWidth: 2,
  // 行尾不写分号，全仓统一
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
