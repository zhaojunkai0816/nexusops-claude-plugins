---
name: vue-coding-method
description: "Vue 3 组合式 API 编码方法论。当用户要写 Vue 组件、用 script setup / ref / reactive / computed / watch / Pinia、组织 Vue 代码、排查 Vue 响应性踩坑，或提到 Vue 3、Nuxt、composables、element-plus、data-testid、defineProps 时使用。"
user-invocable: false
paths:
  - "**/*.vue"
---

# vue-coding-method —— Vue 前端编码方法论

本篇管怎么写、怎么验（方法选择）。代码长什么样（SFC 顺序、命名、目录骨架、路由、lint、注释粒度）按 `vue:vue-standards` 落。

## 一、目录落位

按消费者定落点。复用是事后确认的，不按「以后可能复用」预判：

- 只本业务域用 → 留 `views/<domain>/` 内。
- ≥2 个业务域共用 → 提顶层共享目录。
- 完整目录骨架、命名、路由组织查 [`vue:vue-standards`](../vue-standards/SKILL.md)「目录骨架」节。
- 文件路由框架（Nuxt `pages/`、Umi `src/pages/`、Next `app/`）沿用框架目录，查同节。

## 二、组件写法（组合式 API）

### 组件库选型

- 按项目既有库（Grep 项目现状确认）。
- 未定用 element-plus。
- 禁手搓基础控件（按钮/输入框/下拉/弹窗/表格/Toast/日期选择）：库内基础件能组合就不自研，仍缺再自研并在注释记录理由。
- 只选一套组件库，不混用。

### 写法与响应性

`<script setup>` + 泛型 `defineProps`/`defineEmits` 为默认。既有 options API 组件改到即迁，不顺手重写，迁移条款查 `vue:vue-standards`「存量迁移」节。

- reactive 禁直接解构（解构丢响应性），改 `toRefs()` 或 `ref`。
- props 解构的响应性依赖 Vue 3.5+ 编译器，低版本直接 `props.x` 访问（Grep `package.json` 定版本）。
- 派生值用 `computed`，不 watch 后赋值存 ref（复制进 ref 会脱同步）。
- 副作用用 `watch`。

### 通信与弹窗

- 组件通信 props down / emits up。
- 深层共享用 provide/inject 或状态库，禁逐层透传（props drilling）。
- 复杂交互组件（表单/表格/弹窗）自查：校验时机、提交防重复、开合状态、数据回填、未保存离开二次确认。
- 组件库表单 API 按项目既有用法。
- 二次确认/破坏性操作/离开拦截一律用组件库 Dialog/MessageBox（Element Plus `ElMessageBox.confirm` 等）。
- 禁 `window.confirm/alert/prompt`：原生弹窗不可主题化、与设计系统割裂。

### 可测试性锚点（data-testid，强制标准）

- 业务组件的可交互元素一律加 `data-testid`：按钮、表单控件、表格行、弹窗及操作按钮、链接、自定义交互控件。
- 命名 `<域>-<元素>`（如 `order-list-row` / `order-submit-btn`），项目已有约定则跟随。
- UI 自动化经 `getByTestId` 依赖它稳定定位，缺锚点只能退化用脆弱选择器。
- 存量缺失即债，改到哪个组件补哪个。
- 新增代码不留缺失。
- 组件库吞 testid 的透传坑见 `autotest:pytest-autotest` §一。

SFC 区块/script 组织顺序、命名约定、ESLint 基线、注释三层粒度查 `vue:vue-standards`。

## 三、状态管理

按项目实际选方案（Grep 项目既有用法），不硬塞某套。判断这个状态谁用：

- 只本页 → 就近放组件 ref/composable。
- 跨页 → 提升到全局（Pinia / 项目既有 store），就近优先，提升是例外。
- 有状态逻辑要复用 → 封装 composable，落点判定同 §一。
- store 写法：setup store、storeToRefs、$patch、readonly、异步统一进 store、Vuex 迁移。
- 详见 [`vue:vue-state-management`](../vue-state-management/SKILL.md)。

## 四、就近 API

页面/组件专属 API 与唯一消费者放一起，跨域复用才提公共 `services/`：

- 1 个消费者 → 放对应目录。
- ≥2 个 → 提公共 `services/`。
- 文件名（`api.ts`+`types.ts` 还是单文件）按项目既有约定。
- 项目接入契约生成（仓库根 `openapi.json` 快照 → `src/api/schema.gen.ts`）时，接口类型 alias 自生成物起友好名，禁手写接口镜像、禁逐字段 mapper：字段同构直接用生成物类型；仅真实形状分叉（单位换算 / 枚举转文案 / 分页结构 / null 三态）在域内转换。无生成接线的项目不适用。

## 五、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着：

1. Gate1：类型检查 + lint（项目对应命令，如 `pnpm type-check` 走 vue-tsc、`pnpm lint`，只查改动面）
2. Gate2：若项目有 code-review-graph MCP，`detect_changes` 风险打分，否则人工审 diff
3. Gate3 单测：只跑受影响集（`vitest related --run <改动文件>` 或指定测试文件），全绿才算过
   - 全量只在交付基线/公共契约/影响面不可判时跑，内环不跑 `pnpm build`。
4. 注释门（交付前自查）
   - 导出函数/composable/组件 props+emits 有 JSDoc。
   - `eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制，评审只查语义。
   - 非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）注释写明原因。
   - 无复述代码的零价值注释。
   - 需求追踪号写「内容 + 完整 ID」，必覆盖对象与细则查 `vue:vue-standards`「注释三层粒度」节。
5. 性能影响评估（每批必做，不可跳过）：见本节末。

任一 Gate 红即返工当前批，不攒到最后一并验证（攒批重验定位成本指数级上升）。

### 性能影响评估（每批必做）

性能不是「页面卡了才管」的可选项。每批改动都必须回答四问并留结论，不允许「没想过」：

1. 渲染放大：这次改动会不会让高频交互（输入/滚动/拖拽/hover）触发大范围重渲染？computed 是否被拆到最小依赖？v-if/v-show 选对了吗？
2. 列表与数据规模：渲染的列表会到千条级吗？有无一次拉全量、缺分页、缺虚拟滚动、大对象进 `ref` 深层响应式追踪？
3. 请求与响应式开销：有无循环内请求、可并行却串行、重复请求未去重？大数组/大对象是否需要 `shallowRef`/`markRaw`？
4. 包体积与加载：路由是否懒加载、重组件是否异步、组件库是否按需引入？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 加载 `vue:vue-performance` 逐条对照处理。
- 批内无法定论 → 列入待确认点，交付时给出验证方式，不得默认无影响。
  - 验证工具（Lighthouse CI / bundle / Vue DevTools）见 `web:web-performance-testing`。
- 评估必做 ≠ 微优化必做：判定不是热点的，不做无度量支撑的微优化（可读性优先）。
- 「不做」是评估后的结论，不是跳过评估的理由。

> 项目真实 Gate 命令以项目 rules 为准（自动加载）；缺失按 `ainmm:ainmm-init` 门禁底稿的通用命令形态执行，不凭记忆臆造。涉及交互/样式的改动补可视化验证（页面查看工具分工见该底稿「前端可视化验证」节）。

## 六、踩坑返工（团队硬规则）

命中即记、即修：

- Snowflake ID 禁 `Number()`：后端 Long 雪花 id 超 `Number.MAX_SAFE_INTEGER`，截断后 id 不匹配。
  - 用 string 接收/比较（`parseInt()` 同理）。
- 样式不硬编码：颜色/间距走项目设计 token / 组件库变量，禁裸 `style="color:'#xxx'"` 硬编码（主题/暗色切换失效）。
  - 具体样式体系按项目既有（Grep 现状）。

> 性能与加载优化查 [`vue:vue-performance`](../vue-performance/SKILL.md)；组件测试写法（Vitest + @vue/test-utils、断言纪律）查 [`vue:vue-test`](../vue-test/SKILL.md)。

## 七、提交

commit message 中文 + conventional-commits。子仓库操作 `git -C <repo>`。
