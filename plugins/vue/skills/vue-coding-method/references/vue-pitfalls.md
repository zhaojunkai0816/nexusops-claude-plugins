# Vue / 前端陷阱清单

> vue-coding-method skill 的踩坑 reference：AI 写前端易踩的陷阱（Vue 3 组合式 API / Element Plus）。每条 `❌ 错误 → ✅ 正确 → 为什么`。
> 通用（去项目特化）：项目专属（特定主题/组件/前缀/约定）不在本文件，agent 运行时 Grep 项目现状按既有模式写。
> 关联：前端编码方法论（feature-based / 组合式 API / 状态管理 / 就近 API / 分批编码 + Gate）见 `vue:vue-coding-method` SKILL 正文。
> 本文件是跨项目公共陷阱骨架，项目专属陷阱由 `ainmm:initialize` 探索代码库提取填实到项目 `.claude/rules/known-bad-patterns.md`，不在此。

## 响应性系统

### `reactive` 解构丢响应性
- ❌ `const { count } = state` / `function useX() { return { ...state } }`（reactive 对象解构/展开）
- ✅ `const { count } = toRefs(state)` / 直接 `state.count` / 改用 `ref`
- **为什么**：reactive 是 Proxy 代理，解构/展开拿到的是普通值快照，之后更新不触发视图。

### props 解构响应性看 Vue 版本
- ❌ 低版本项目直接 `const { title } = defineProps<{ title: string }>()` 然后当响应式用
- ✅ Vue 3.5+ 同态解构被编译器支持（可解构）；低版本一律 `props.title` 访问——先 Grep 项目 package.json 确认版本
- **为什么**：props 解构响应性是 3.5 编译器宏特性，低版本解构即丢响应性且 watch/computed 不追踪。

### ref 在 script 里忘 `.value`
- ❌ `<script setup>` 里 `if (loading)` / `loading = true`（ref 对象当值用）
- ✅ `loading.value`；模板里才自动解包
- **为什么**：ref 是 `{ value }` 容器；script 段裸用拿到的是容器对象（真值恒真），赋值改的是容器引用。

### 深层大对象按需 shallowRef
- ❌ 大列表/树全量 `ref()`（深层响应化开销大）
- ✅ 渲染才需要浅层替换的用 `shallowRef()` + 整体替换触发更新；按项目既有用法
- **为什么**：ref 深层代理化递归遍历，大数据集首渲染卡顿。

## 模板与指令

### v-for 必带稳定 `:key`，禁 index
- ❌ `<div v-for="(item, i) in list" :key="i">`
- ✅ `:key="item.id"`（业务稳定 id）
- **为什么**：增删/排序时按 index 复用错乱（输入框内容串行、过渡动画跳变）。

### `v-if` 与 `v-for` 禁同元素
- ❌ `<li v-for="item in list" v-if="item.active">`
- ✅ computed 预过滤：`v-for="item in activeList"`
- **为什么**：v-for 优先级高于 v-if，每次全量渲染再逐个判——逻辑错（本意先筛）+ 性能差。

### v-model 组件双向绑定用 defineModel
- ❌ 手写 `:modelValue` + `@update:modelValue` 样板（Vue 3.4+ 项目）
- ✅ `const model = defineModel<T>()`；低版本按既有 `props/emits` 模式
- **为什么**：3.4 宏消样板；但要按项目版本定，不混用两套。

## watch / computed

### watch 侦听 reactive 对象是浅层
- ❌ `watch(state, cb)` 期望属性变更触发
- ✅ `watch(() => state.x, cb)`（指定 getter）或 `watch(state, cb, { deep: true })`
- **为什么**：侦听 reactive 对象只监听引用替换，属性变更不触发；deep 全量遍历有开销，优先 getter。

### 派生状态用 computed，不 watch 回写
- ❌ `watch(list, () => { count.value = list.length })`
- ✅ `const count = computed(() => list.value.length)`
- **为什么**：watch 回写要维护触发时机，漏触发即脱同步；computed 自动追踪依赖且惰性求值。

### 异步 watch 回调用 onCleanup 防竞态
- ❌ `watch(id, async () => { const d = await fetch(id); data.value = d })`（旧请求后到覆盖新结果）
- ✅ `watch(id, async (v, old, onCleanup) => { const c = new AbortController(); onCleanup(() => c.abort()); ... })`
- **为什么**：连续变更时先发后至，旧响应覆盖新状态。

## 生命周期与清理

### 定时器/监听器/订阅必在 onUnmounted 清理
- ❌ `onMounted(() => { setInterval(tick, 1000) })` 不清理
- ✅ 挂句柄，`onUnmounted(() => clearInterval(timer))`；事件监听/ECharts 实例/订阅同理
- **为什么**：SPA 路由切走组件不销毁页面，泄漏的回调继续跑并可能报错。

## TypeScript

### .vue 文件类型检查用 vue-tsc
- ❌ 只跑 `tsc --noEmit`（不解析 SFC，.vue 漏检）
- ✅ `vue-tsc --noEmit`（或项目 type-check script）；defineProps 用泛型声明
- **为什么**：.vue 是 SFC 格式，tsc 不认；模板表达式类型也只有 vue-tsc 能查。

## Element Plus（项目用 EP 时适用）

> EP 无官方 CLI/MCP 知识快照（react 栈对照 antd 插件），API 写不准时查官方文档站，别凭记忆造 props。

### 按需导入走 unplugin，样式随组件
- ❌ 全量 `import 'element-plus/dist/index.css'` + 全量注册（按需项目）
- ✅ `unplugin-vue-components` + `ElementPlusResolver`（样式自动随组件导入），指令类（`v-loading`）补 `unplugin-auto-import`；按项目既有配置 Grep 确认
- **为什么**：混用全量样式与按需样式会导致主题定制失效、包体膨胀；指令样式不在组件解析器范围，漏配即无样式。

### ElMessage 等反馈组件与 App 上下文
- ❌ 在要 i18n/主题上下文的场景裸调 `ElMessage`，却期望走全局配置
- ✅ 全局配置经 `app.use(ElementPlus, { locale })` 或 `ElConfigProvider`；消息类组件默认脱离上下文渲染，需全局态（暗色等）时确认样式 css-vars 已全局引入
- **为什么**：ElMessage/ElMessageBox/ElNotification 是命令式挂 body 的，不继承组件树上下文——暗色/国际化配置没全局注入就不生效。

### 暗色模式走 css-vars，禁反向硬编码
- ❌ 暗色适配写死 `background: #141414` 盖 `.el-` 组件
- ✅ 引入 `element-plus/theme-chalk/dark/css-vars.css` + `html.dark` 切换；自定义色对齐 EP css vars（`--el-color-primary` 等）覆盖
- **为什么**：EP 组件全走 `--el-*` 变量链，硬编码色值在暗色下不跟随，出现「半暗半亮」混色。

### `.el-` 样式定制用 css vars 与 :deep()
- ❌ `.el-table .el-table__row { padding: 8px !important }` 暴力覆盖（scoped 外或 `!important` 滥用）
- ✅ scoped 内 `:deep(.el-table__row)` 或 EP 暴露的 css var/`--el-table-*`；跨组件主题定制集中到样式层
- **为什么**：暴力 `!important` 覆盖与 EP 内部样式互相打架，升级即碎；css vars 是官方定制通道。

### 日期选择器 value-format
- ❌ 拿 `el-date-picker` 的值直接当 Date 用（默认是 Date 对象），或提交时格式与后端约定不符
- ✅ 显式 `value-format="YYYY-MM-DD HH:mm:ss"`（对齐后端契约），Grep 项目既有格式约定
- **为什么**：不设 value-format 拿到的是 Date 对象，序列化结果随时区/实现漂移。

### el-form 校验是异步的
- ❌ `formRef.validate()` 不 await 就继续提交
- ✅ `await formRef.validate()`（reject 时 catch 或 try/catch），自定义校验器返回 Promise
- **为什么**：validate 返回 Promise，同步往下走=校验没过也提交。

## 数据精度

### Snowflake ID 禁 `Number()`
- ❌ `Number(id)` / `parseInt(id)`（19 位丢精度）
- ✅ id 类型 `string | number`，直接当字符串用
- **为什么**：超 `2^53`，`Number()` 截断成错误值。后端 Long 已 String 序列化，前端直接当字符串。lint 规则本：`hooks/scripts/rules/V01-snowflake-number.sh`（B 红线档）。

## 测试

### Vitest + jsdom：TextEncoder instanceof Uint8Array 崩溃
- ❌ Vitest + jsdom 29 环境 import 经 esbuild 转换的模块报 `Invariant violation: "new TextEncoder().encode("") instanceof Uint8Array" is incorrectly false`
- ✅ `tests/setup.ts` 用 Node 原生 `TextEncoder`/`TextDecoder` 覆盖 jsdom 注入版（`import { TextDecoder, TextEncoder } from 'node:util'`）
- **为什么**：jsdom 29 注入的 TextEncoder 返回的 Uint8Array 与全局构造器不一致，esbuild 依赖该 invariant 崩溃。通用坑，详见 `react:react-coding-method` 的 react-pitfalls（同源）。

### @vue/test-utils 断言走暴露的 API
- ❌ 直接摸内部状态 `wrapper.vm.$.setupState.xxx`
- ✅ `wrapper.vm` 暴露的 `<script setup>` 顶层绑定；交互用 `trigger('click')` 后 `await nextTick()` 再断言
- **为什么**：内部实例结构非公开契约，升级即碎；状态更新是异步的，不 await nextTick 断言旧 DOM。
