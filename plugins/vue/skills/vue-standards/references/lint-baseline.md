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

## 分层边界基线（eslint-plugin-boundaries）

SKILL §四「依赖方向单向」的机器投影——三件事机械强制：**分层方向**（views/ 页面域 + 顶层共享）、**参数上限**（核心规则 `max-params`：
>4 收拢参数对象——AI 补丁式加参是膨胀主因）、**循环依赖**（`import/no-cycle`）。
`eslint-plugin-boundaries` 需显式安装（`pnpm add -D eslint-plugin-boundaries`）；`import/no-cycle`
来自 `eslint-plugin-import`（多数脚手架已带，没有则 `pnpm add -D eslint-plugin-import`）。

```js
// eslint.config.mjs 追加（flat config；目录按项目实际改，方向语义不变）
import boundaries from 'eslint-plugin-boundaries'

{
  files: ['src/**/*.{ts,vue}'],
  plugins: { boundaries },
  settings: {
    'boundaries/include': ['src/**/*.{ts,vue}'],
    'boundaries/elements': [
      // 顶层共享层（SKILL §四目录骨架；按项目实际增删）
      {
        type: 'shared',
        pattern: ['src/{api,components,composables,layouts,stores,styles,types,utils}/**'],
        mode: 'full',
      },
      // 路由单列一类：它是唯一合法引页面的地方（§五懒加载注册）
      { type: 'router', pattern: ['src/router/**'], mode: 'full' },
      // 页面域：(*):domain 捕获域名，供「同域才可互引」判定；文件路由框架（Nuxt pages/ 等）
      // 把 pattern 对齐路由目录，router 类型对应路由清单文件
      { type: 'domain', pattern: ['src/views/(*):domain/**'], mode: 'full' },
    ],
  },
  rules: {
    // 分层方向：页面域只引「本域 + 共享层」，共享层禁引 views/，域间互引即报（default disallow 兜底）
    'boundaries/element-types': [
      'error',
      {
        default: 'disallow',
        message:
          '${file.type}(${file.domain}) 禁止依赖 ${dependency.type}(${dependency.domain})——跨域共享先提顶层（SKILL §四判定口诀）',
        rules: [
          { from: 'domain', allow: ['shared', 'same'] },
          { from: 'shared', allow: ['shared'] },
          { from: 'router', allow: ['shared', 'domain'] },
        ],
      },
    ],
    // 参数上限：>4 即报（改收拢成参数对象/props 聚合，不给函数继续加参）
    'max-params': ['error', 4],
    // 循环依赖：出现即报（把被两边共用的部分下沉到共享层解）
    'import/no-cycle': ['error', { maxDepth: 1 }],
  },
}
```

- `allow: ['same']` 指捕获域相同的实例（页面域只可引自己域）；
- 违规修复方向：跨域互引 → 提顶层共享；共享层引页面 → 被引部分下沉共享层；参数 >4 → 收拢
  参数对象；环 → 拆下沉公共依赖；
- 配置落好后无新增命令——Gate1 `pnpm lint` 一并跑（Gate 接线见 `vue:vue-coding-method` 的
  vue-gates Gate2 表）；项目已有 lint 配置以项目为准，缺配置的按此追加。

