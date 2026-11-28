# Vue / 前端陷阱清单

> 本文件是跨项目公共陷阱骨架：项目专属约定（主题/组件/前缀）与陷阱不入本文件，写码时 Grep 项目现状按既有模式写；`/project:new` 把项目专属陷阱提取填实到项目 `.claude/rules/known-bad-patterns.md`。

> 前端编码方法论（views/ 页面目录 / 组合式 API / 状态管理 / 就近 API / 分批编码 + Gate）见 `vue:vue-coding-method` SKILL 正文。

## 组件库

### 禁止手搓基础组件

- 反例：裸 `<div>` + CSS 拼按钮/输入框/下拉/弹窗/表格/Toast/日期选择
- 正例：用项目既有组件库；未确定选 element-plus，库缺组件先用库内基础件组合，仍缺再自研并注释记录理由
- 手搓控件缺可访问性与焦点管理，组件库只选一套（shadcn/ui 仅 React，Vue 不套用）

## 响应性系统

### `reactive` 解构丢响应性

- 反例：`const { count } = state` / `function useX() { return { ...state } }`（reactive 对象解构/展开）
- 正例：`const { count } = toRefs(state)` / 直接 `state.count` / 改用 `ref`
- 解构得普通值快照，更新不触发视图

### props 解构响应性看 Vue 版本

- 反例：低版本项目直接 `const { title } = defineProps<{ title: string }>()` 然后当响应式用
- 正例：Vue 3.5+ 同态解构被编译器支持（可解构）；低版本一律 `props.title` 访问，先 Grep 项目 package.json 确认版本
- 低版本解构即丢响应性，watch/computed 不追踪

### ref 在 script 里忘 `.value`

- 反例：`<script setup>` 里 `if (loading)` / `loading = true`（ref 对象当值用）
- 正例：`loading.value`；模板里才自动解包
- script 段裸用拿到的是容器对象，真值恒真

### 深层大对象按需 shallowRef

- 反例：大列表/树全量 `ref()`（深层响应化开销大）
- 正例：渲染才需要浅层替换的用 `shallowRef()` + 整体替换触发更新；按项目既有用法

## 模板与指令

### v-for 必带稳定 `:key`，禁 index

- 反例：`<div v-for="(item, i) in list" :key="i">`
- 正例：`:key="item.id"`（业务稳定 id）
- index 复用在增删/排序时错乱（输入框串行、过渡跳变）

### `v-if` 与 `v-for` 禁同元素

- 反例：`<li v-for="item in list" v-if="item.active">`
- 正例：computed 预过滤 `v-for="item in activeList"`
- Vue 3 中 v-if 优先级更高，v-if 表达式拿不到 v-for 作用域变量

### v-model 组件双向绑定用 defineModel

- 反例：手写 `:modelValue` + `@update:modelValue` 样板（Vue 3.4+ 项目）
- 正例：`const model = defineModel<T>()`；低版本按既有 `props/emits` 模式
- 按项目版本定，不混用两套写法

### 频繁切换的显隐用 v-show，少变条件用 v-if

- 反例：tab/折叠面板等高频切换块用 `v-if`（反复挂载/卸载子树）
- 正例：高频切换 `v-show`（只切 display）；少变/初始不渲染（权限块、空态）用 `v-if`；复杂条件收敛成 computed
- 展开见 `vue:vue-performance`

## watch / computed

### watch 侦听 reactive 对象是浅层

- 反例：`watch(state, cb)` 期望属性变更触发
- 正例：`watch(() => state.x, cb)`（指定 getter）或 `watch(state, cb, { deep: true })`
- 只监听引用替换；deep 全量遍历有开销，优先 getter

### 派生状态用 computed，不 watch 回写

- 反例：`watch(list, () => { count.value = list.length })`
- 正例：`const count = computed(() => list.value.length)`
- watch 回写漏触发即脱同步

### 异步 watch 回调用 onCleanup 防竞态

- 反例：`watch(id, async () => { const d = await fetch(id); data.value = d })`（旧请求后到覆盖新结果）
- 正例：`watch(id, async (v, old, onCleanup) => { const c = new AbortController(); onCleanup(() => c.abort()); ... })`
- 连续变更先发后至，旧响应覆盖新状态

### 「创建时跑一次 + 变化再跑」用 immediate，不 created/watch 双写

- 反例：`onMounted(() => fetch())` + `watch(keyword, () => fetch())` 两条路维护同一逻辑
- 正例：`watch(keyword, () => fetch(), { immediate: true })` 一处收口；需 `deep`/`immediate` 配置的侦听用对象形式写法
- 双写必漂移，改逻辑漏改一处

## 生命周期与清理

### 定时器/监听器/订阅必在 onUnmounted 清理

- 反例：`onMounted(() => { setInterval(tick, 1000) })` 不清理
- 正例：挂句柄 `onUnmounted(() => clearInterval(timer))`；事件监听/ECharts 实例/订阅同理
- 路由切走组件不销毁页面，泄漏回调继续跑

## TypeScript

### .vue 文件类型检查用 vue-tsc

- 反例：只跑 `tsc --noEmit`（不解析 SFC，.vue 漏检）
- 正例：`vue-tsc --noEmit`（或项目 type-check script）；defineProps 用泛型声明
- 模板表达式类型只有 vue-tsc 能查

## Element Plus（项目用 EP 时适用）

> EP 无官方 CLI/MCP 知识快照（react 栈对照 antd 插件），API 写不准时查官方文档站，别凭记忆造 props。

### 按需导入走 unplugin，样式随组件

- 反例：全量 `import 'element-plus/dist/index.css'` + 全量注册（按需项目）
- 正例：`unplugin-vue-components` + `ElementPlusResolver`（样式自动随组件导入），指令类（`v-loading`）补 `unplugin-auto-import`；按项目既有配置 Grep 确认
- 全量与按需样式混用主题定制失效；指令样式不在组件解析器范围

### ElMessage 等反馈组件与 App 上下文

- 反例：在要 i18n/主题上下文的场景裸调 `ElMessage`，却期望走全局配置
- 正例：全局配置经 `app.use(ElementPlus, { locale })` 或 `ElConfigProvider`；需全局态（暗色等）时确认样式 css-vars 已全局引入
- 命令式挂 body，不继承组件树上下文

### 暗色模式走 css-vars，禁反向硬编码

- 反例：暗色适配写死 `background: #141414` 盖 `.el-` 组件
- 正例：引入 `element-plus/theme-chalk/dark/css-vars.css` + `html.dark` 切换；自定义色对齐 EP css vars（`--el-color-primary` 等）覆盖
- EP 组件全走 `--el-*` 变量链，硬编码不跟随

### `.el-` 样式定制用 css vars 与 :deep()

- 反例：`.el-table .el-table__row { padding: 8px !important }` 暴力覆盖（scoped 外或 `!important` 滥用）
- 正例：scoped 内 `:deep(.el-table__row)` 或 EP 暴露的 css var/`--el-table-*`；跨组件主题定制集中到样式层
- `!important` 暴力覆盖升级即碎

### 日期选择器 value-format

- 反例：拿 `el-date-picker` 的值直接当 Date 用（默认是 Date 对象），或提交时格式与后端约定不符
- 正例：显式 `value-format="YYYY-MM-DD HH:mm:ss"`（对齐后端契约），Grep 项目既有格式约定
- 默认 Date 对象，序列化随时区漂移

### el-form 校验是异步的

- 反例：`formRef.validate()` 不 await 就继续提交
- 正例：`await formRef.validate()`（reject 时 catch 或 try/catch），自定义校验器返回 Promise
- 不 await 校验没过也提交

## 状态管理（Pinia）

- store 解构保响应用 `storeToRefs`，方法直接从 store 解
- 批量更新用 `$patch` 一次提交，禁循环逐字段连改
- 禁把 store 状态复制成本地副本手工同步；表单编辑拷贝改、提交回写
- store 组织规范展开见 `vue:vue-state-management`

## 加载与渲染

- 路由组件动态 `import()` 按 chunk 分包，重型组件（图表/编辑器）用 `defineAsyncComponent`
- 千条级列表上虚拟滚动只渲染可视区；数据层先分页/懒加载切小
- 加载与渲染优化全景展开见 `vue:vue-performance`

## 样式

### 组件样式默认 scoped，穿透用 :deep()

- 反例：改子组件/组件库样式就摘掉 scoped 写全局，或用 `/deep/`、`>>>`（Vue 2 废弃语法）
- 正例：`<style scoped>` + `:deep(.el-table__row)`；主题级定制走组件库 css 变量不硬覆盖
- 全局样式互相污染难溯源
- 硬编码色值陷阱另见 SKILL 正文「踩坑返工」节（lint 本 `ts-hardcoded-color-css`，ts 栈跨框架规则，`--stack vue` 自动并入）

## 数据精度

### Snowflake ID 禁 `Number()`

- 反例：`Number(id)` / `parseInt(id)`（19 位丢精度）
- 正例：id 类型 `string | number`，直接当字符串用（后端 Long 已 String 序列化）
- lint 本 `ts-snowflake-number`（ts 栈跨框架规则，ERROR 拦截档，`--stack vue` 自动并入）

## 测试

- Vitest + jsdom 29 环境 import 经 esbuild 转换的模块报 TextEncoder invariant 崩溃，通用坑，react 栈同源，详见 `react:react-coding-method` 的 react-pitfalls
  - 报错原文：`Invariant violation: "new TextEncoder().encode("") instanceof Uint8Array" is incorrectly false`
  - 修复：`tests/setup.ts` 用 Node 原生 `TextEncoder`/`TextDecoder` 覆盖 jsdom 注入版
- 组件断言走 `wrapper.vm` 暴露的顶层绑定与 `emitted()`，禁摸 `wrapper.vm.$.setupState`（非公开契约，升级即碎）
- 交互后状态更新是异步的：`trigger('click')` 后 `await nextTick()` 再断言 DOM
- 测试方法论展开见 `vue:vue-test`
