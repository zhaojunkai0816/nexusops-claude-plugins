---
name: vue-coding-method
description: Vue 前端编码通用方法论：组合式 API 组件写法、目录组织（views/ 页面 + 顶层共享）、状态管理、就近 API、分批编码 + Gate1-3 验证（含注释门）、踩坑返工流程。当用户要「写 Vue 组件、Vue 3、组合式 API、script setup、Pinia、ref/reactive、computed/watch、v-for/v-model、provide/inject、组织 Vue 前端代码、views 目录、前端分批编码、前端 Gate、Vue 踩坑」，或提到 Vue 编码、Vue3、Nuxt、组合式函数、composables、组件可测试性（data-testid）时使用。本 skill 只给框架级方法论；样式体系、UI 组件库（Element Plus/Ant Design Vue/Native UI）、构建框架（Vite/Nuxt）、状态库选型由 agent 运行时 Grep 项目现状按既有模式写，不假设项目用某套。专项细节：编码规范/命名/SFC 结构查 vue:vue-standards、store 组织查 vue:vue-state-management、性能优化查 vue:vue-performance、组件测试查 vue:vue-test。不要用于：React 相关（查 react:react-coding-method）、UI/UX 设计与设计知识（查 ui-ux-pro-max:ui-ux-pro-max）、样式/组件库/构建框架选型（agent Grep 项目现状，不假设）。
user-invocable: false
paths:
  - "**/*.vue"
---

# vue-coding-method —— Vue 前端编码方法论

本 skill 只给**框架级通用方法论**（Vue 3 组合式 API 基线；Vue 2/options API 存量按 `vue:vue-standards` 的存量迁移条款处理——新代码不写 options API，改到即迁）。项目特化的技术选型（UI 组件库、样式方案、构建框架、状态库）各项目不同——agent 运行时 Grep 项目现有代码确认既有模式，按项目现状写，不假设项目用某套，不读项目本地 rules 文件。

## 一、目录组织（views/ 页面 + 顶层共享）

页面统一放 `views/`，跨页面共享的代码放顶层基础设施目录。一个业务域一个页面目录，域内专属的组件/API/类型/composable 就近放。

```
src/
├── api/ · components/ · composables/ · layouts/ · router/ · stores/ · styles/ · types/ · utils/   # 顶层共享层
└── views/
    └── order/
        ├── OrderList.vue
        ├── components/       # 仅本域页面使用的组件
        ├── api.ts            # 仅本域使用的请求
        ├── composables.ts    # 仅本域使用的逻辑
        └── types.ts          # 仅本域使用的类型
```

- 判定口诀：**只有本业务域用 → 留 `views/<domain>/` 内；≥2 个业务域共用 → 提顶层共享目录。** 复用是事后确认的，不预判「以后可能复用」而提前放公共。
- 目录结构、命名约定按项目既有模式（Grep 项目 `src/` 现状）；Nuxt `pages/`、Umi `src/pages/`、Next `app/` 等文件路由框架沿用其路由目录，域名目录就地组织，不另建并行体系。完整骨架查 [`vue:vue-standards`](../vue-standards/SKILL.md) 第四节。

## 二、组件写法（组合式 API）

- **组件库先选型**：项目已定 element-plus / Naive UI / Ant Design Vue 等按既有；**未确定 → element-plus**。**禁止手搓基础控件**（按钮/输入框/下拉/弹窗/表格/Toast/日期选择），库缺组件先用库内基础件组合，仍缺再自研并在注释记录理由；组件库只选一套，不混用。
- **`<script setup>` 优先**：单文件组件默认写法；选项式 API 只在改既有 options API 组件时保持同构（不顺手重写）。
- **props/emits 类型化**：`defineProps<{...}>()` / `defineEmits<{...}>()` 泛型定义，不裸 JS 对象声明（TS 项目）。
- **响应性纪律**：`ref` 在 `<script>` 里带 `.value`、模板自动解包；`reactive` **禁直接解构**（解构后变普通值丢响应性）——解构用 `toRefs()` 或改 `ref`；props 解构响应性依赖 Vue 3.5+ 编译器支持，按项目 Vue 版本定（Grep package.json），低版本直接 `props.x` 访问。
- **派生用 computed，副作用用 watch**：能从响应式状态算出来的值用 `computed`，不 watch 后赋值再存 ref（派生状态复制进 ref 会脱同步）。
- **组件通信**：props down / emits up；深层共享用 provide/inject 或状态库，**禁逐层透传（props drilling）**。
- **复杂交互组件**（表单/表格/弹窗）的取舍同通用方法论：校验时机、提交防重复、打开/关闭状态、数据回填、未保存离开二次确认；组件库表单 API 按项目既有用法。**二次确认/破坏性操作/离开拦截一律用组件库 Dialog/MessageBox**（Element Plus `ElMessageBox.confirm` 等），**禁 `window.confirm/alert/prompt`**——原生弹窗不可主题化、与设计系统割裂。
- **可测试性锚点（data-testid，强制标准）**：业务组件的**可交互元素一律加 `data-testid`**（按钮、表单控件、表格行、弹窗及其操作按钮、链接、自定义交互控件），命名 `<域>-<元素>`（如 `order-list-row` / `order-submit-btn`），项目已有约定则跟随——UI 自动化经 `getByTestId` 依赖它做稳定定位，缺锚点测试只能退化用脆弱选择器。**存量缺失即债**：改到哪个组件就补全哪个（改到即迁），新增代码不留缺失。组件库吞 testid 的透传坑见 `autotest:playwright-ui-autotest` §一。
- **SFC 区块/script 内组织顺序、命名约定**（组件 PascalCase 多词 / composable `use` 前缀 / 目录参考骨架 / 路由组织 / ESLint 基线 / 注释三层粒度）查 [`vue:vue-standards`](../vue-standards/SKILL.md)。

## 三、状态管理

按项目实际选方案（Grep 项目既有用法）：跨页状态提升到全局（Pinia store / 项目既有 store），页面内状态就近（组件 ref/composable）。不硬塞某套状态管理库。

- 判定口诀：**这个状态谁用？只本页 → 就近；跨页 → 提升。** 状态就近优先，提升是例外。
- 可复用有状态逻辑封装成 composables（组合式函数），放法同 feature 判定口诀。
- **提升后的 store 怎么写**（setup store 组织/storeToRefs 解构/$patch 批量/readonly 导出/异步统一进 store/Vuex 存量迁移）查 [`vue:vue-state-management`](../vue-state-management/SKILL.md)。

## 四、就近 API（colocation）

页面/组件专属 API 就近放置（与它的唯一消费者放一起），跨域复用才提升到公共 `services/`。

- 1 个消费者 → 放对应目录；≥2 个 → 提公共。
- 不一开始就放公共，避免过早抽象（复用是事后确认的）。
- 具体目录/文件名（`api.ts`+`types.ts` 还是单文件）按项目既有约定。

## 五、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着：

1. **Gate1**：类型检查 + lint（项目对应命令，如 `pnpm type-check`（vue-tsc）+ `pnpm lint`，只查改动面）
2. **Gate2**：若项目有 code-review-graph MCP，`detect_changes` 风险打分；否则人工审 diff
3. **Gate3 单测**：只跑受影响集（`vitest related --run <改动文件>` 或指定测试文件），全绿才算过；全量只在交付基线/公共契约/影响面不可判时跑。命令形态见 [`references/vue-gates.md`](references/vue-gates.md)，内环不跑 `pnpm build`
4. **注释门（交付前自查）**：导出函数/composable/组件 props+emits 有 JSDoc（`eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制，评审只查语义）；非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）有「为什么」注释；无复述代码的零价值注释；需求追踪号内容 + 完整 ID（禁裸 `AC5` / `§4.1` / 过程语言）——必覆盖对象全表查 [`vue:vue-standards`](../vue-standards/SKILL.md) 第七节
5. **性能影响评估（每批必做，不可跳过）**：见本节末。

任一 Gate 红即返工当前批——攒着改到最后一起验证，定位成本指数级上升。

### 性能影响评估（每批必做）

性能不是「页面卡了才管」的可选项。每批改动都必须回答四问并留结论，不允许「没想过」：

1. **渲染放大**：这次改动会不会让高频交互（输入/滚动/拖拽/hover）触发大范围重渲染？computed 是否被拆到最小依赖？v-if/v-show 选对了吗？
2. **列表与数据规模**：渲染的列表会到千条级吗？有无一次拉全量、缺分页、缺虚拟滚动、大对象进 `ref` 深层响应式追踪？
3. **请求与响应式开销**：有无循环内请求、可并行却串行、重复请求未去重；大数组/大对象是否需要 `shallowRef`/`markRaw`？
4. **包体积与加载**：路由是否懒加载、重组件是否异步、组件库是否按需引入？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 加载 `vue:vue-performance` 逐条对照处理。
- 批内无法定论 → 列入待确认点，交付时给出验证方式（Lighthouse CI / bundle / Vue DevTools 见 `performance:web-performance-testing`），不得默认无影响。
- **评估必做 ≠ 微优化必做**：判定不是热点的，不做无度量支撑的微优化（可读性优先）；但「不做」是评估后的结论，不是跳过评估的理由。

> 完整命令形态、可视化验证（页面查看工具分工）见 [`references/vue-gates.md`](references/vue-gates.md)。若项目存在 `.claude/rules/verification-gates.md`（ainmm:initialize 填实）则以其中真实命令为准；**缺失则跳过**，按 vue-gates.md 的通用命令形态执行，不凭记忆臆造。

## 六、踩坑返工（通用 Vue 陷阱）

编码中即时对照通用 Vue 陷阱，命中即记、即修：

- **Snowflake ID 禁 `Number()`**：后端 Long 雪花 id 超 JS `Number.MAX_SAFE_INTEGER`（2^53），前端 `Number()`/`parseInt()` 截断后 id 不匹配——用 string 接收/比较。
- **v-for 必带稳定 `:key`**：禁用数组 index（顺序变/增删时复用错乱）；`:key` 用业务 id。
- **`v-if` 与 `v-for` 禁同元素**：v-for 优先级高于 v-if，筛选用 computed 预过滤。
- **`reactive` 解构丢响应性**：解构后是普通值，更新不触发视图——`toRefs()` 或改 `ref`。
- **watch 侦听对象是浅层**：`watch(obj)` 只侦听引用替换，属性变更要 `watch(() => obj.x)` 或 `{ deep: true }`。
- **异步副作用必清理**：定时器/事件监听器/订阅在 `onUnmounted` 清理，防泄漏与卸载后回调。
- **样式不硬编码**：颜色/间距走项目设计 token / 组件库变量，禁裸 `style="color:'#xxx'"` 硬编码（项目主题/暗色切换失效）——具体样式体系按项目既有（Grep 现状）。

> 项目特化的样式反模式与更细的栈级陷阱（响应性系统/watch 深浅/TypeScript/Element Plus（项目用 EP 时适用）/Vitest 测试等）见 [`references/vue-pitfalls.md`](references/vue-pitfalls.md)。
> 性能与加载优化（v-if vs v-show 判定、computed 拆分、虚拟滚动、路由懒加载、异步组件、shallowRef、防抖节流）展开查 [`vue:vue-performance`](../vue-performance/SKILL.md)；组件测试写法（Vitest + @vue/test-utils、断言纪律）查 [`vue:vue-test`](../vue-test/SKILL.md)。

## 七、提交规范

遵循项目 `AGENTS.md`/`CLAUDE.md`（若有）：commit message 中文 + conventional-commits、禁 AI 署名 trailer、子仓库操作 `git -C <repo>`；提交前确认本批已过 Gate3 受影响单测 + 注释门。

## 规则来源（项目特化靠 agent Grep 现状）

本 skill 给框架级通用方法论。项目特化的规范由 agent 运行时 Grep 项目现有代码确认既有模式，按现状写：

- **样式体系**（Tailwind / CSS Modules / 原生 CSS / scoped CSS）、**UI 组件库**（Element Plus / Ant Design Vue / Native UI / 自研）、**主题/暗色**、**设计 token**：Grep 项目 `src/` 现有样式写法、主题配置、token 定义。
- **构建框架**目录约定（Vite / Nuxt）：Grep 项目 `src/` 目录结构 + 路由配置。
- **状态库**（Pinia / 项目既有 store）：Grep 现有 store 组织。
- **注释规范**：硬基线（三层粒度 + 必覆盖对象，即注释门对照）查 [`vue:vue-standards`](../vue-standards/SKILL.md) 第七节，不随项目漂移；风格样例（有无分节注释等）Grep 项目现有注释用法；**测试文件同适用**：用例名 / 注释带完整需求 ID（禁裸 `AC5` / `§4.1` / 过程语言）。
- **API 放置/类型组织**：Grep 项目现有 `api.ts`/`services/` 组织。

公共插件不假设项目用某套技术选型；项目特化是项目自己的事，agent 运行时看代码现状落地，不是 skill 的事。
