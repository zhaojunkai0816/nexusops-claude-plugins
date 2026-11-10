---
name: vue-standards
description: Vue 项目编码规范（公司级落地版）：SFC 区块与 script 内组织顺序、组件/文件/composable 命名约定、目录参考骨架、路由组织（懒加载/根 redirect/模块拆分）、ESLint+Prettier 关键规则、注释三层粒度。当用户要「Vue 组件怎么命名、SFC/script setup 代码怎么组织、Vue 目录结构怎么搭、路由怎么拆分/守卫放哪、ESLint/Prettier 怎么配、代码注释怎么写」，或提到 Vue 编码规范、命名规范、SFC 结构、组件选项顺序时使用。不要用于：组件响应性写法与状态/性能方法论（查 vue:vue-coding-method / vue:vue-state-management / vue:vue-performance）、测试写法（查 vue:vue-test）、UI/UX 设计（查 ui-ux-pro-max:ui-ux-pro-max）。
user-invocable: false
---

# vue-standards —— Vue 项目编码规范

本 skill 管**代码长什么样**：SFC 结构、命名、目录、路由组织、lint 配置、注释。组件写法方法论（响应性纪律/通信/复杂交互）查 `vue:vue-coding-method`。Vue 3 组合式 API 基线；Vue 2/options API 存量按「存量迁移」条款处理（新代码不写 options API，改到即迁）。目录/命名的**项目特化**（真实目录约定、已有 lint 配置）agent 运行时 Grep 项目现状——本 skill 给通用基线。

## 一、SFC 区块结构

单文件组件三个区块，顺序固定：`template` → `script setup` → `style scoped`。

- **template 保持简洁**：复杂逻辑不进模板——条件聚合/格式化收敛成 computed，模板只做绑定与少量指令（复杂表达式进 computed 还有缓存收益）。
- **style 默认 `scoped`**：全局样式只放全局样式文件（`styles/`），组件内一律 scoped 防污染（详见第五节穿透写法）。

## 二、script 内组织顺序

`<script setup>` 内容按固定区块组织，团队认知一致、review 扫读快（对应 options API 时代「组件选项顺序」规范的组合式版本）：

```
1. 导入（vue API → 类型 → 三方库 → store → 子组件，组间空行）
2. 类型定义（Props / Emits 接口）
3. 组件定义（withDefaults(defineProps<Props>(), {...}) / defineEmits<Emits>()）
4. 状态（store 实例 / ref / reactive / composable 调用）
5. 计算属性（computed）
6. 方法（事件处理器 / 业务函数）
7. 生命周期（onMounted 等）
```

- 每个区块之间空行，区块首可加简短注释（`// 状态` 级别的分节注释按项目既有风格，不强加）。
- **props/emits 必类型化**：`defineProps<{...}>()` + `withDefaults` 给默认值；`defineEmits<{ 'event-name': [arg: Type] }>()` 精确到事件参数元组——禁裸数组 `defineEmits(['click'])` / `defineProps(['title'])`（TS 项目）。

## 三、命名约定

| 对象 | 约定 | 例 |
| --- | --- | --- |
| 组件文件/注册名 | PascalCase + **多词**（`vue/multi-word-component-names`） | `UserProfile.vue`、`DataTable.vue` |
| 页面组件 | PascalCase，按项目约定可带 `Page`/`View` 后缀（跟项目既有） | `UserListPage.vue` |
| composable | `use` 前缀 + camelCase | `useUserStore.ts`、`useVirtualList.ts` |
| 工具函数文件/导出 | camelCase | `formatDate.ts`、`deepClone.ts` |
| 常量 | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| store（Pinia） | `use` + 业务域 + `Store` | `useUserStore`、`useProductStore` |
| 事件名 | kebab-case（模板中） | `@item-click`、`@update:title` |

- 反例：`user-profile.vue` / `product_list.vue` / `FormatDate.js`（大小写混用导致 import 路径跨 OS 出问题——macOS 大小写不敏感、Linux 敏感）。

## 四、目录骨架（views/ 页面 + 顶层共享）

页面统一放 `views/`，共享代码放顶层基础设施目录。一个业务域一个页面目录，域内专属的组件/接口/类型就近放——页面和它的私有代码共变，但不发明 `features/` 之类的平行体系。

```
src/
├── api/                 # 跨页面共享的请求层：modules/ 按业务域 + interceptors.ts
├── assets/              # 静态资源
├── components/          # 跨页面共享组件
│   ├── common/          # 通用展示组件
│   └── business/        # 跨页业务组件
├── composables/         # 跨页面共享组合式函数
├── layouts/             # 布局组件
├── router/              # 路由：modules/ 按域拆 + guards.ts
├── stores/              # 全局状态（Pinia；组织规范查 vue:vue-state-management）
├── styles/              # 全局样式 / 设计 token
├── types/               # 全局类型（后端契约等）
├── utils/               # 与业务无关的工具：constants.ts / helpers.ts / validators.ts
└── views/               # 路由页面：一个业务域一个目录
    └── order/
        ├── OrderList.vue      # 页面
        ├── OrderDetail.vue    # 同域页面
        ├── components/        # 仅本域页面使用的组件
        ├── api.ts             # 仅本域使用的请求
        ├── composables.ts     # 仅本域使用的逻辑
        └── types.ts           # 仅本域使用的类型
```

- **页面统一在 `views/`**：路由指向 `views/<domain>/<Page>.vue`，不散落到 `components/`，也不另建 `features/` 目录。
- **共享判定**：只有本域用的组件/请求/类型/composable 留 `views/<domain>/` 内；**≥2 个业务域共用才提升到顶层** `components/`、`api/`、`composables/`、`utils/`。复用是事后确认的，不预判。
- **依赖方向单向**：`views/` → 顶层共享；顶层共享不 import `views/`；`views/` 各域之间不互相 import，需要共享就提升到顶层。
- **公共组件用文件夹管理**：`components/Foo/` 下 `Foo.vue` + `index.ts` 暴露（`export { default as Foo } from './Foo.vue'`），后续加子组件/样式/测试有处放，import 路径稳定（`@/components/Foo` 不因内部重构变）。
- **文件路由框架沿用框架目录**：Nuxt 的 `pages/`、Umi 的 `src/pages/`、Next 的 `app/` 是框架路由边界，域名目录就地组织页面专属代码，**不另建 `views/` 或 `features/` 与之并行**；顶层共享目录规则不变。

## 五、路由组织

- **路由组件一律懒加载**：`component: () => import('@/views/order/OrderList.vue')`——首屏只打主包，页面按需分 chunk。重型组件（图表/编辑器）同理用 `defineAsyncComponent(() => import(...))`（性能依据详见 `vue:vue-performance`）。
- **根路径用 redirect，不直接绑组件**：`{ path: '/', redirect: '/home' }`——默认入口变更只改 redirect 一行，不动组件配置。
- **按模块拆路由文件**：`router/modules/order.ts`、`router/modules/user.ts` 各导出本域路由数组，`index.ts` 聚合——避免单文件千行路由表，路由变更按域定位。
- **守卫集中** `router/guards.ts`：鉴权/埋点/标题等全局守卫一处注册，不散在组件里。

## 六、ESLint + Prettier 关键规则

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

- **样式穿透写法**（改子组件/组件库样式时）：Vue 3 统一 `:deep(.el-table__row)`；`/deep/`、`>>>` 是 Vue 2 时代语法已废弃，存量项目遇到顺手迁移。穿透只用于「定向覆盖组件库内部结构」，主题级定制走组件库 css 变量（EP 项目详见 `vue:vue-coding-method` 的 vue-pitfalls「Element Plus」节）。

## 七、注释三层粒度

按「会不会被 grep 到」分层写，不写废话注释：

1. **文件级**（公共模块值得写）：模块用途 + 职责边界——`/** 用户管理相关工具函数…… @module utils/user */`
2. **函数级**（导出函数/composable 写）：`@param` / `@returns` / 必要时 `@example`——非导出的局部函数简单一行足够
3. **逻辑级**（只写「为什么」）：解释实现思路/取舍（如「二分查找把 O(n) 降到 O(log n)」「规避 Safari 的 xxx bug」）——**禁复述代码**（`// 设置 loading 为 true` 这类零价值注释）
4. **需求追踪号**（非显然业务规则 / 交互约束）：写「规则内容 + 完整需求 ID」尾注——一行即可，如 `// 未读不可删：先读后删，未读副本删除拒绝（NOTIF-INV11）。`；ID 写全（域前缀，不写裸 `AC5` / `§4.1`），不写 URL / 链接，禁「二轮 / 拍板 / 待确认」过程语言。

**必覆盖对象**（新增/改动逐一对照的硬基线，不随项目有无样例漂移——「Grep 项目现有注释用法」只在项目已有好样例时有效，冷启动区域按本清单兜底）：

- **导出函数 / composable**：函数级注释（`@param`/`@returns`），公共模块补文件级
- **组件 props / emits**：`defineProps`/`defineEmits` 每项一行说明，组件头一段职责说明
- **store 异步 action / 非直觉 getter**：写「为什么」（同步 setter 不强求）
- **非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）**：写「为什么」
- **业务规则 / 交互约束（非直觉）**：规则内容 + 完整需求 ID 尾注（同第 4 条）
- **request 层拦截器与 helper**（token 单飞刷新、错误去重弹栈这类机制）：必写「为什么」——最典型的非直觉关键逻辑
- **utils 导出函数**：一句话用途 + 边界

## 存量迁移（Vue 2 / options API 项目）

- **Vue 2 只维护不新增**：新组件/新页面一律 Vue 3 组合式 API；存量组件改到即迁（本次改动涉及的组件按组合式重写），不等到专项迁移。
- 迁移期的 options API 写法：组件选项顺序基线 `name → components → props → data → computed → watch → 生命周期（按调用序）→ methods → render`，未用的选项缺省；props 类型化用 `Object` 声明或 `PropType<T>`。
- 全局 API 迁移按 Vue 3 官方 mapping（`new Vue` → `createApp`、filters → 函数/computed、`$listeners` → `$attrs`），不为兼容 Vue 2 保留双轨。
