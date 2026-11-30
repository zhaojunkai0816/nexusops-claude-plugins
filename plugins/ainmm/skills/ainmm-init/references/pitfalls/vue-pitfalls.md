# Vue / 前端陷阱清单

> 前端编码方法论（views/ 页面目录 / 组合式 API / 状态管理 / 就近 API / 分批编码 + Gate）见 `vue:vue-coding-method` SKILL 正文。

## 组件库

### 禁止手搓基础组件

- 反例：裸 `<div>` + CSS 拼按钮/输入框/下拉/弹窗/表格/Toast/日期选择
- 正例：用项目既有组件库；未确定选 element-plus，库缺组件先用库内基础件组合，仍缺再自研并注释记录理由
- 手搓控件缺可访问性与焦点管理，组件库只选一套（shadcn/ui 仅 React，Vue 不套用）

## 响应性系统

### props 解构响应性看 Vue 版本

- 反例：低版本项目直接 `const { title } = defineProps<{ title: string }>()` 然后当响应式用
- 正例：Vue 3.5+ 同态解构被编译器支持（可解构）；低版本一律 `props.title` 访问，先 Grep 项目 package.json 确认版本
- 低版本解构即丢响应性，watch/computed 不追踪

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

## 数据精度

### Snowflake ID 禁 `Number()`

- 反例：`Number(id)` / `parseInt(id)`（19 位丢精度）
- 正例：id 类型 `string | number`，直接当字符串用（后端 Long 已 String 序列化）
- lint 本 `ts-snowflake-number`（ts 栈跨框架规则，ERROR 拦截档，`--stack vue` 自动并入）

## 测试

- Vitest + jsdom 29 环境 import 经 esbuild 转换的模块报 TextEncoder invariant 崩溃，通用坑，react 栈同源（两栈底稿同条）
  - 报错原文：`Invariant violation: "new TextEncoder().encode("") instanceof Uint8Array" is incorrectly false`
  - 修复：`tests/setup.ts` 用 Node 原生 `TextEncoder`/`TextDecoder` 覆盖 jsdom 注入版
- 组件断言走 `wrapper.vm` 暴露的顶层绑定与 `emitted()`，禁摸 `wrapper.vm.$.setupState`（非公开契约，升级即碎）
- 测试方法论展开见 `vue:vue-test`
