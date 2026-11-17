---
name: vue-performance
description: Vue 性能优化方法论：渲染优化（v-if vs v-show 判定、computed 缓存预过滤、大列表虚拟滚动）、加载优化（路由懒加载、defineAsyncComponent 异步组件、按需引入组件库）、响应性开销（shallowRef 大数据、$patch 批量更新）、首屏与包体积。当用户要「Vue 页面卡、首屏慢、包体积大、列表几千条卡顿、组件懒加载、按需引入、性能优化」，或提到 v-if v-show 怎么选、虚拟滚动、shallowRef、懒加载、白屏优化时使用。不要用于：基础组件写法（查 vue:vue-coding-method）、store 组织规范（查 vue:vue-state-management）、后端/网络层性能（归后端与运维）。
user-invocable: false
---

# vue-performance —— Vue 性能优化方法论

本 skill 管**跑得快不快**：渲染、加载、响应性开销三类。先定位再优化——用性能证据（Chrome DevTools Performance/Network、Vue DevTools 渲染耗时、bundle 分析）确认瓶颈类别再动手，不凭感觉撒优化。微优化（v-for 里挪一个表达式）没有度量支撑不做；下面的都是量级差异的结构性手段。

## 一、先分流：卡顿、首屏慢还是包大

| 现象 | 先看 | 对应节 |
| --- | --- | --- |
| 交互卡顿 / 列表千条级卡 | DOM 数量与重复渲染 | 二、渲染优化 |
| 首屏慢 / 白屏久 | 加载了不该加载的 | 三、加载优化 |
| 包体积大 | 整包引入 / 缺分包 | 三、加载优化 + 构建分析确认 |
| 高频更新卡（输入/轮询/批量回填） | 响应性开销 | 四、响应性开销 |

现象交叉或拿不准时，按第五节的检查顺序从数据层往下排查。

## 二、渲染优化

### v-if vs v-show 判定

- **v-if**：真实挂载/卸载——条件**少变**、初始大概率不渲染（权限块、空态）用它，省掉不渲染的开销。
- **v-show**：只切 `display`——**频繁切换**（tab、折叠面板、hover 提示）用它，免反复挂载成本。
- 初始渲染成本高 + 条件常变 → 权衡：先 `v-if` 懒挂载，进入高频切换期后自身已常驻。
- 复杂条件收敛成 computed（如 `shouldShow = hasData && hasPermission && !isLoading`）——可读 + 缓存，不裸写进模板。

### 列表渲染

- **预过滤/预排序进 computed**：`v-for="item in activeList"`（computed 过滤排序），禁 `v-for` + 同元素 `v-if`（全量渲染再逐个判）。
- **大数据列表（千条级）上虚拟滚动**：只渲染可视区条目（按项目既有库：vueuse `useVirtualList`、组件库内置虚拟表格等，Grep 项目现状定）——全量 DOM 数量是卡顿根因，别的优化救不回。
- 分页/懒加载优先于一次拉全量：数据量问题先在数据层切小，再谈渲染层优化。

### computed 拆分（化繁为简）

- ❌ 一个 computed 里塞完整链条（算底价 → 折扣 → 最终价一把梭）
- ✅ 拆成 computed 链：`basePrice → discount → finalPrice`，后段依赖前段
- **为什么**：拆分后每段有独立缓存，输入只影响链上相关段；需求变更只动一段；模板里可直接引用中间值。复杂 computed 是「无缓存的重复计算 + 不可复用」双重浪费。

## 三、加载优化

- **路由懒加载（页面级必做）**：路由表一律 `component: () => import('@/views/order/OrderList.vue')` 动态 import 按 chunk 分包（写法基线同 `vue:vue-standards` 第五节路由组织），禁静态 import 进路由表——全部页面打进首屏 bundle；校验用 `vite build` 后看 chunk 划分 / rollup-plugin-visualizer 分析包体。
- **重型组件异步加载**：图表/富文本/大表格用 `defineAsyncComponent(() => import('./HeavyChart.vue'))` 进可视区才拉取，配 `loadingComponent`/`errorComponent`/`delay: 200` 避免加载期白块。
- **组件库按需引入**：只用部分组件时按需引入（`unplugin-vue-components` + 对应 resolver，样式随组件自动导入）——全量样式与全量注册是包体与首屏双杀；Element Plus 细节坑见 `vue:vue-coding-method` 的 vue-pitfalls「Element Plus」节。

## 四、响应性开销

### 大数据集 shallowRef

- ❌ 千条级列表/树 `ref()` 深层响应化（递归 Proxy 代理每条记录）
- ✅ `shallowRef(list)` + **整体替换**触发更新（`list.value = [...newList]`）；单条修改走替换而非深层 mutate
- **为什么**：深层代理化是首渲染的隐藏大头；列表场景几乎只做整体刷新，深层响应性是白付的成本。

### 批量更新合并

- 循环/高频回填场景用 `$patch` 批量提交（详见 `vue:vue-state-management` 第三节）——逐字段连改每次都触发订阅。

- **防抖节流**：输入搜索/resize/scroll 高频事件防抖（等停了再发）或节流（按频率放行）——vueuse `useDebouncedRef` / `useThrottleFn` 有现成的，按项目既有依赖。

## 五、优化检查顺序（先数据层后渲染层）

1. 数据是不是太多了？（分页/懒加载/接口聚合——最大头）
2. DOM 是不是太多了？（虚拟滚动/条件渲染收窄）
3. 是不是重复渲染了？（key 稳定性、computed 缓存、v-show/v-if 选型、shallowRef）
4. 是不是加载了不该加载的？（路由懒加载、异步组件、按需引入、tree-shaking）

按此顺序排查，前三步往往已解决；包体类最后用构建分析确认。

## 六、判定与产物（优化要有前后对比）

- **同条件前后对比**：同一输入、同一数据量，优化前后各测一遍（Performance 录制 / bundle 分析 / 接口耗时），不凭体感宣布「快了」。
- **结论四要素**：数据量、前后指标、环境（设备/浏览器/构建模式）、结论——四项齐了才算一次完成的优化验证；验证手段见 `performance:web-performance-testing`。
- **结论落进本批输出**：改善显著留下改动；无改善如实记录并回退无度量支撑的改动（微优化纪律见文首）；批内无法定论的列入待确认点并给出验证方式，不得默认无影响。
