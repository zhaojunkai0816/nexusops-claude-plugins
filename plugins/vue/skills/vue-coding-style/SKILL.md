---
name: vue-coding-style
description: "Vue 3 组合式 API 编码方法论：目录落位、SFC 结构、命名、依赖方向、路由、lint、注释三层，以及组件写法、响应性、状态管理、就近 API、分批 Gate。当用户要「写 Vue 组件、组织 Vue 项目目录、Vue 组件怎么命名、script setup 怎么写、路由怎么拆、ESLint 怎么配、注释怎么写、Pinia 状态放哪、排查 Vue 响应性踩坑」，或提到 Vue 3、Nuxt、composables、element-plus、data-testid、defineProps 时使用。"
user-invocable: false
paths:
  - "**/*.vue"
---

# vue-coding-style —— Vue 前端编码方法论

Vue 编码的单一入口：代码长什么样（SFC、命名、目录、路由、lint、注释）与怎么写（组合式 API、响应性、组件通信、状态、就近 API）都在本篇。状态库写法细则查 `vue:vue-state-management`，性能优化查 `vue:vue-performance`，组件测试查 `vue:vue-test`。基线 Vue 3 组合式 API，Vue 2 / options 存量按「十三、存量迁移」处理。

## 一、目录与落位

页面统一 `views/`，共享代码在顶层基础设施目录，一域一页面目录，域内专属代码就近放：

```
src/
├── api/          # 跨页面请求层：modules/ 按域 + interceptors.ts
├── components/   # 跨页面共享组件：common/ 通用 + business/ 跨页业务
├── composables/  # 跨页面 composable
├── layouts/      # 布局
├── router/       # 路由：modules/ 按域 + guards.ts
├── stores/       # 全局状态（组织查 vue:vue-state-management）
├── styles/       # 全局样式与设计 token
├── types/        # 全局类型（后端契约）
├── utils/        # 与业务无关的工具
└── views/        # 路由页面：一域一目录
    └── order/
        ├── OrderList.vue
        ├── components/  # 仅本域使用
        ├── api.ts
        ├── composables.ts
        └── types.ts
```

- 共享判定：只本域用留 `views/<domain>/`，≥2 个业务域共用才提顶层。
- 依赖单向是硬门，不是建议：`views/` → 顶层共享，反向与域间互引都由 lint 拦截。
  - `eslint-plugin-boundaries` + `import/no-cycle` + `max-params` 机械强制。
  - 配置见 [`references/lint-baseline.md`](references/lint-baseline.md) 分层边界节。
  - 项目已有同方向配置就跳过，不重复追加。
  - 参数 >4 收拢成参数对象，逐次追加参数是 AI 补丁膨胀的主因。
- 公共组件用文件夹管理：`components/Foo/` 下 `Foo.vue` + `index.ts` 暴露。
  - `index.ts` 写 `export { default as Foo } from './Foo.vue'`。
  - 引用方固定 `@/components/Foo`，内部拆分不改变 import。
- 文件路由框架沿用框架目录：Nuxt `pages/`、Umi `src/pages/`、Next `app/`。
  - 域名目录就地组织页面专属代码，不另建 `views/` 或 `features/` 并行。
  - 顶层共享与依赖方向不变，只把 boundaries 的 domain pattern 对齐框架路由目录。

## 二、规范优先级与降级

项目既有约定优先于本规范，本规范只补项目没覆盖的部分。按下列分流：

- 项目已有命名/目录/lint 约定：跟随项目，读到什么用什么，不按本规范强改存量。
- 项目无 lint 基线：按 [`references/lint-baseline.md`](references/lint-baseline.md) 起步。
- 项目不能装 lint：按「无基线兜底」人工核查，全绿等同 Gate1 通过。
- 文件路由框架（Nuxt/Umi/Next）：页面落框架目录，其余规则不变。
- Vue 2 存量：新代码禁 options API，改到的组件按迁移条款重写。

无基线兜底清单，逐条人工核对：

- 组件名多词且 PascalCase。
- props 只读，emits 显式声明。
- 无裸 `v-html`，控制台只留 warn/error。
- `views/` 单向依赖，无域间互引与循环依赖。
- 函数参数 ≤4，超出收拢为参数对象。

## 三、SFC 与 script 结构

单文件组件固定 `template` → `script setup` → `style scoped`，全局样式只进 `styles/`。

`<script setup>` 按区块组织，块间空行：

```
导入（vue API → 类型 → 三方库 → store → 子组件）
类型定义（Props / Emits 接口）
组件定义（defineProps / defineEmits）
状态（store 实例 / ref / reactive / composable）
computed
方法（事件处理器 / 业务函数）
生命周期
```

- props/emits 必类型化。
  - props：`defineProps<{...}>()` 配 `withDefaults` 给默认值。
  - emits：`defineEmits<{ 'event-name': [arg: Type] }>()`，类型精确到事件参数元组。

## 四、命名与跨 OS 大小写

组件 PascalCase 多词，composable/store `use` 前缀，模板事件 kebab-case，与组件名的大小写形态分开记。

import 路径的字母大小写是跨 OS 隐蔽故障，比命名风格更容易漏：

- macOS 文件系统默认不区分大小写，Linux 区分。
- `import UserProfile from './user-profile.vue'` 本机跑通，CI 的 Linux 容器找不到模块。
- 文件名与 import 逐字一致，改文件名时全局搜旧名，不靠本机验证过关。

## 五、组件写法（组合式 API）

### 组件库选型

- 按项目既有库（Grep 项目现状确认）。
- 未定用 element-plus。
- 禁手搓基础控件（按钮/输入框/下拉/弹窗/表格/Toast/日期选择）：库内基础件能组合就不自研，仍缺再自研并在注释记录理由。
- 只选一套组件库，不混用。

### 写法与响应性

`<script setup>` + 泛型 `defineProps`/`defineEmits` 为默认。既有 options API 组件改到即迁，不顺手重写，迁移条款见「十三、存量迁移」。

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

## 六、状态管理

按项目实际选方案（Grep 项目既有用法），不硬塞某套。判断这个状态谁用：

- 只本页 → 就近放组件 ref/composable。
- 跨页 → 提升到全局（Pinia / 项目既有 store），就近优先，提升是例外。
- 有状态逻辑要复用 → 封装 composable，落点判定同 §一。
- store 写法：setup store、storeToRefs、$patch、readonly、异步统一进 store、Vuex 迁移。
- 详见 [`vue:vue-state-management`](../vue-state-management/SKILL.md)。

## 七、就近 API

页面/组件专属 API 与唯一消费者放一起，跨域复用才提公共 `services/`：

- 1 个消费者 → 放对应目录。
- ≥2 个 → 提公共 `services/`。
- 文件名（`api.ts`+`types.ts` 还是单文件）按项目既有约定。
- 项目接入契约生成（仓库根 `openapi.json` 快照 → `src/api/schema.gen.ts`）时，接口类型 alias 自生成物起友好名，禁手写接口镜像、禁逐字段 mapper：字段同构直接用生成物类型；仅真实形状分叉（单位换算 / 枚举转文案 / 分页结构 / null 三态）在域内转换。无生成接线的项目不适用。

## 八、路由组织

- 路由组件一律懒加载：`component: () => import('@/views/order/OrderList.vue')`。
- 重型组件（图表/编辑器）用 `defineAsyncComponent`，性能依据查 `vue:vue-performance`。
- 根路径 redirect 到默认页：`{ path: '/', redirect: '/home' }`，换入口只改一行。
- 按域拆 `router/modules/`，守卫集中 `router/guards.ts`，不散在组件里。

## 九、样式与 lint 基线

- Vue 3 改子组件/组件库样式统一 `:deep(.el-table__row)`。
- 穿透只用于定向覆盖组件库内部结构，主题级定制走组件库 css 变量。
- 关键规则、prettier 与分层边界全文见 [`references/lint-baseline.md`](references/lint-baseline.md)。
- 新项目按基线起步，已有配置以项目为准。
- 样式不硬编码：颜色/间距走项目设计 token / 组件库变量，禁裸 `style="color:'#xxx'"` 硬编码（主题/暗色切换失效）。
  - 具体样式体系按项目既有（Grep 现状）。

## 十、注释三层与必覆盖对象

按「会不会被 grep 到」分层写，不写复述代码的废话注释：

1. 文件级：公共模块写用途与职责边界，如 `/** 用户管理相关工具函数 @module utils/user */`。
2. 函数级：导出的函数/composable 写 `@param` / `@returns`，必要时 `@example`，局部函数一行即可。
3. 逻辑级：只解释思路与取舍，如「二分查找把 O(n) 降到 O(log n)」「规避 Safari 的 xxx bug」。

非直觉业务规则再加需求追踪号：规则内容 + 完整需求 ID 尾注，一行写完。

- 示例：`// 未读不可删：先读后删，未读副本删除拒绝（NOTIF-INV11）。`
- ID 写全域前缀。
- 禁裸需求号（`AC5` / `§4.1`）与链接：读者无法从尾注回溯到需求条目。
- 禁过程语言（「二轮 / 拍板 / 待确认」）进代码：注释只留稳定结论，过程留交付记录。

必覆盖对象是新增/改动逐一对照的硬基线，不随项目有无样例漂移：

- 导出函数 / composable：函数级注释，公共模块补文件级。
- 组件 props / emits：每项一行说明，组件头一段职责说明。
- store 异步 action / 非直觉 getter：写明非直觉点，同步 setter 不强求。
- 非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）：写明非直觉点。
- 业务规则 / 交互约束（非直觉）：规则内容 + 完整需求 ID 尾注。
- request 层拦截器与 helper（token 单飞刷新、错误去重弹栈）：必写，最典型的非直觉关键逻辑。
- utils 导出函数：一句话用途 + 边界。

项目已有好样例时先 Grep 现状跟随写法，冷启动区域按本清单兜底。

## 十一、分批编码 + Gate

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
   - 需求追踪号写「内容 + 完整 ID」，必覆盖对象与细则见「十、注释三层与必覆盖对象」。
5. 性能影响评估（每批必做，不可跳过）：见下节。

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

> 项目真实 Gate 命令以项目 rules 为准（自动加载）；缺失按 `ainmm:harness-init` 门禁底稿的通用命令形态执行，不凭记忆臆造。涉及交互/样式的改动补可视化验证（页面查看工具分工见该底稿「前端可视化验证」节）。

## 十二、存量迁移（Vue 2 / options API）

- Vue 2 只维护不新增：新组件/新页面一律 Vue 3 组合式，不等待专项迁移。
- 存量组件改到即迁：本次改动涉及的组件按组合式重写，不顺手重写无关组件。
- 迁移期 options API 选项顺序（未用的省略）：
  - `name → components → props → data → computed → watch → 生命周期 → methods → render`
  - props 类型化用 `Object` 声明或 `PropType<T>`。
- 全局 API 按 Vue 3 官方 mapping 替换，不为兼容 Vue 2 保留双轨：
  - `new Vue` → `createApp`、filters → 函数/computed、`$listeners` → `$attrs`。

## 十三、反模式与踩坑

写前对照，命中即改：

- 禁裸数组声明 props/emits（`defineProps(['title'])`）：丢类型，TS 查不出漏传与错传。
- 禁 `/deep/` 与 `>>>`：Vue 3 编译器不再支持，存量遗留静默失效。
- 禁把跨域组件复制进两个 `views/` 域：两份实现漂移，改一处漏一处。
- 禁逐次追加参数消 lint：补丁堆叠膨胀，超过 4 个收拢为参数对象。
- Snowflake ID 禁 `Number()`：后端 Long 雪花 id 超 `Number.MAX_SAFE_INTEGER`，截断后 id 不匹配。
  - 用 string 接收/比较（`parseInt()` 同理）。

> 性能与加载优化查 [`vue:vue-performance`](../vue-performance/SKILL.md)；组件测试写法（Vitest + @vue/test-utils、断言纪律）查 [`vue:vue-test`](../vue-test/SKILL.md)。

## 十四、提交

commit message 中文 + conventional-commits。子仓库操作 `git -C <repo>`。
