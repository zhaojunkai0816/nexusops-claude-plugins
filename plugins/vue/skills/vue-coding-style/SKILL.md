---
name: vue-coding-style
description: "Vue 3 组合式 API 编码方法论：目录落位、SFC 结构、命名、依赖方向、路由、lint、注释与分批验证。当用户要「写 Vue 组件、组织 Vue 项目目录、Vue 组件怎么命名、script setup 怎么写、路由怎么拆、ESLint 怎么配、注释怎么写、Pinia 状态放哪、排查 Vue 响应性踩坑」，或提到 Vue 3、Nuxt、composables、element-plus、data-testid、defineProps 时使用。"
user-invocable: false
paths:
  - "**/*.vue"
---

# Vue 前端编码方法论

Vue 编码单一入口：SFC、命名、目录、路由、lint、注释与组合式写法都在本篇。状态管理、性能、组件测试的细则按需加载对应 skill。基线 Vue 3 组合式 API；Vue 2 / options 存量按「十二、存量迁移」处理。

## 一、目录与落位

```
src/
├── api/          # 跨页面请求层：modules/ 按域 + interceptors.ts
├── components/   # 跨页面共享：common/ + business/
├── composables/  # 跨页面 composable
├── layouts/
├── router/       # modules/ 按域 + guards.ts
├── stores/       # 全局状态（归属见第六节）
├── styles/       # 全局样式与设计 token
├── types/        # 后端契约类型
├── utils/        # 与业务无关的工具
└── views/        # 路由页面：一域一目录
    └── order/
        ├── OrderList.vue
        ├── components/  # 仅本域使用
        ├── api.ts
        ├── composables.ts
        └── types.ts
```

- 只本域用留 `views/<domain>/`；≥2 个业务域共用才提顶层。
- 依赖方向是硬门：`views/` 只能引本域与顶层共享，反向与域间互引由 lint 拦截。
  - 规则由 eslint-plugin-boundaries、import/no-cycle、max-params 机械强制；项目已有同方向配置就跳过，不重复追加。
  - 项目已有同方向配置就跳过，不重复追加。
- 参数 >4 收拢成参数对象，禁逐次追加参数。
- 公共组件用 `components/Foo/` 下 `Foo.vue` 加 `index.ts`，引用方固定 `@/components/Foo`。
- 文件路由框架沿用框架目录（Nuxt `pages/`、Umi `src/pages/`、Next `app/`），域名目录就地组织，不另建 `views/`。顶层共享与依赖方向不变。

## 二、规范优先级

项目既有约定优先，本规范只补没覆盖的部分：

- 有约定跟随项目，不按本规范强改存量。
- 项目无 lint 基线时，先落团队 ESLint 基线再写码；已有配置以项目为准。
- 不能装 lint 按下方清单人工核，全绿等同类型检查加 lint 通过。
- 文件路由框架页面落框架目录，其余规则不变。
- Vue 2 存量新代码禁 options API，改到的组件按迁移条款重写。

无基线兜底清单：

- 组件名多词 PascalCase。
- props 只读，emits 显式声明。
- 无裸 `v-html`，控制台只留 warn/error。
- `views/` 单向依赖。
- 参数 ≤4。

## 三、SFC 与 script 结构

单文件组件固定 `template` → `script setup` → `style scoped`，全局样式只进 `styles/`。

`<script setup>` 按区块组织，块间空行：

1. 导入：vue API → 类型 → 三方库 → store → 子组件。
2. 类型定义：Props / Emits 接口。
3. 组件定义：defineProps / defineEmits。
4. 状态：store 实例、ref、reactive、composable。
5. computed。
6. 方法：事件处理器、业务函数。
7. 生命周期。

props/emits 必类型化：

- props 用 `defineProps<{...}>()` 配 `withDefaults` 给默认值。
- emits 用 `defineEmits<{ 'event-name': [arg: Type] }>()`，类型精确到事件参数元组。

## 四、命名与跨 OS 大小写

- 组件 PascalCase 多词。
- composable、store 用 `use` 前缀。
- 模板事件 kebab-case。

import 路径大小写必须与文件名逐字一致。macOS 默认不区分大小写，Linux 区分；本机跑通不代表 CI 能找到模块。改文件名时全局搜旧名。

## 五、组件写法

### 组件库选型

- 按项目既有库（Grep 确认），未定用 element-plus。
- 只选一套，不混用。
- 禁手搓基础控件：按钮、输入框、下拉、弹窗、表格、Toast、日期选择。
- 库内能组合就不自研；仍缺再自研，并在注释记录理由。
- 表单 API 按项目既有用法。

### 响应性与通信

- reactive 禁直接解构，用 `toRefs()` 或 `ref`。
- props 解构依赖 Vue 3.5+ 编译器；低版本用 `props.x` 访问，按 `package.json` 判版本。
- 派生值用 computed，不 watch 后赋值存 ref。
- 副作用用 watch。
- 通信 props down / emits up；深层共享用 provide/inject 或状态库，禁逐层透传。

### 复杂交互自查

组件涉及表单、表格或弹窗时，逐项自查：

- 校验时机。
- 提交防重复。
- 开合状态。
- 数据回填。
- 未保存离开二次确认。

二次确认、破坏性操作、离开拦截一律用组件库 Dialog/MessageBox；禁 `window.confirm/alert/prompt`。

### 可测试性锚点（data-testid）

业务组件的可交互元素一律加 `data-testid`：

- 范围：按钮、表单控件、表格行、弹窗及操作按钮、链接、自定义交互控件。
- 命名 `<域>-<元素>`，例如 `order-list-row`、`order-submit-btn`；项目已有约定则跟随。
- UI 自动化经 `getByTestId` 依赖它稳定定位；缺锚点只能退化用脆弱选择器。
- 存量缺失即债，改到哪个组件补哪个；新增代码不留缺失。
- 组件库吞 testid 的透传坑见 `autotest:pytest-autotest` 第一节。

## 六、状态管理

- 只本页用：组件 ref 或 composable。
- 跨页：提升到全局 store，默认 Pinia（Vue 3 官方状态库）；Vuex 只做存量迁移，不新建。
- 有状态逻辑要复用：封装 composable，落点同第一节。
- 就近优先，提升是例外。
- store 写法细则加载 `vue:vue-pinia`。

## 七、就近 API

页面或组件专属 API 与唯一消费者放一起，跨域复用才提公共 `services/`：

- 1 个消费者：放对应目录。
- ≥2 个：提公共 `services/`。
- 文件名按项目既有约定。

项目接入 OpenAPI 契约生成时，接口类型 alias 自 `src/api/schema.gen.ts` 起友好名。禁手写接口镜像与逐字段 mapper；字段同构直接用生成物类型，仅真实形状分叉（单位换算、枚举转文案、分页结构、null 三态）在域内转换。无生成接线的项目不适用。

## 八、路由组织

- 路由组件一律懒加载：`component: () => import('@/views/order/OrderList.vue')`。禁静态 import 进路由表，否则全部页面打进首屏 bundle。
- 重型组件（图表、编辑器）用 `defineAsyncComponent`，性能依据加载 `vue:vue-performance`。
- 根路径 redirect 到默认页，换入口只改一行。
- 按域拆 `router/modules/`，守卫集中 `router/guards.ts`，不散在组件里。

## 九、样式与 lint

- 子组件或组件库样式用 `:deep(.el-table__row)` 只做定向覆盖；主题级定制走组件库 css 变量。
- 颜色、间距走项目设计 token 或组件库变量，禁裸 `style="color:#xxx"` 硬编码。
- lint 关键规则、prettier 与分层边界以项目配置为准；本 skill 管编码判据，不复制配置。
- 新项目按基线起步，已有配置以项目为准。

## 十、注释三层与必覆盖对象

按「会不会被 grep 到」分层，不写复述代码的废话注释：

1. 文件级：公共模块写用途与职责边界。
2. 函数级：导出函数、composable 写 `@param` / `@returns`，必要时 `@example`；局部函数一行即可。
3. 逻辑级：只解释思路与取舍，例如「二分查找把 O(n) 降到 O(log n)」。

非直觉业务规则加需求追踪号，规则内容在前，完整需求 ID 作尾注：

- 示例：`// 未读不可删：先读后删，未读副本删除拒绝（NOTIF-INV11）。`
- ID 写全域前缀。
- 禁裸需求号（`AC5`、`§4.1`）与链接。
- 禁过程语言（二轮、拍板、待确认），注释只留稳定结论。

必覆盖对象是新增、改动逐一对照的硬基线，不随项目有无样例漂移：

- 导出函数、composable：函数级注释，公共模块补文件级。
- 组件 props/emits：每项一行说明，组件头一段职责。
- store 异步 action、非直觉 getter：写明非直觉点。
- 非直觉机制（单飞、去重、竞态、幂等、防御兜底、时序依赖）：写明原因。
- 业务规则、交互约束：规则内容加完整需求 ID 尾注。
- request 拦截器与 helper（token 单飞刷新、错误去重弹栈）：必写。
- utils 导出函数：一句话用途与边界。

项目已有好样例时先 Grep 跟随写法；冷启动区域按本清单兜底。

## 十一、分批编码与四步验证

每批改完跑四步验证（团队称 Gate1–Gate4），绿了再下一批。任一步红即返工当前批，不攒到最后。

1. 类型检查加 lint，只查改动面。
2. diff 审查：有 code-review-graph MCP 用 `detect_changes` 风险打分；否则人工审 diff。
3. 受影响单测：全量只在交付基线、公共契约、影响面不可判时跑；内环不跑 `pnpm build`。写法加载 `vue:vue-test`。
4. 注释门：第 1 步由 `eslint-plugin-jsdoc` 机械强制，评审只查语义。

性能影响每批必答四问并留结论，不可跳过：

1. 渲染放大：改动会不会让高频交互触发大范围重渲染。
2. 列表与数据规模：列表会到千条级吗，有无一次拉全量、缺分页、缺虚拟滚动。
3. 请求与响应式开销：有无循环内请求、可并行却串行、重复请求未去重。
4. 包体积与加载：路由是否懒加载、重组件是否异步、组件库是否按需引入。

结论三态：`无（理由）/ 有（已按 X 处理）/ 待确认（原因 + 待测点）`。

- 判定为「有」：加载 `vue:vue-performance` 逐条对照。
- 批内无法定论：列入待确认点并给出验证方式，不得默认无影响。
- 「不做」是评估后的结论，不是跳过评估的理由；评估必做不等于微优化必做。

> 项目真实验证命令以项目现状为准；缺失时按通用命令形态（类型检查、lint、单测）执行，不凭记忆臆造。涉及交互、样式补可视化验证。

## 十二、存量迁移（Vue 2 / options API）

- 只维护不新增：新组件、新页面一律 Vue 3 组合式。
- 改到即迁：只重写本次改动涉及的组件，不顺手重写无关组件。
- 迁移期 options 顺序：name → components → props → data → computed → watch → 生命周期 → methods → render。props 用 `Object` 声明或 `PropType<T>`。
- 全局 API 按 Vue 3 官方 mapping 替换，不保留双轨：`new Vue` → `createApp`，filters → 函数或 computed，`$listeners` → `$attrs`。

## 十三、反模式

- 禁裸数组声明 props/emits，例如 `defineProps(['title'])`。丢类型后 TS 查不出漏传与错传。
- 禁 `/deep/` 与 `>>>`。Vue 3 编译器不再支持，存量遗留静默失效。
- 禁把跨域组件复制进两个 `views/` 域。两份实现漂移，改一处漏一处。
- 禁逐次追加参数消 lint。补丁堆叠膨胀，超过 4 个收拢为参数对象。
- Snowflake ID 禁 `Number()`。后端 Long 雪花 id 超 `Number.MAX_SAFE_INTEGER`，截断后 id 不匹配；用 string 接收、比较。
