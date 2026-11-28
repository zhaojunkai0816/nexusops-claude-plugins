# RATIONALE —— 机制与原由

> 本文件解释各 skill 规则背后的机制与因果，纯给人看：方便理解与排查。模型执行不加载本文件；skill 正文只留规则与踩坑标签。

# vue:vue-coding-method

## 为什么 reactive 对象解构或展开后更新不触发视图

reactive 返回原对象的 Proxy，响应性挂在 get/set 拦截上；解构把属性值拔成普通值快照，后续赋值绕过代理，依赖追踪无从建立。恢复响应用 toRefs（保持 ref 包装）或始终经 state.x 访问。

## 为什么 props 解构的响应性取决于 Vue 版本

同态解构是 3.5 编译器宏特性：编译器把解构变量重写为 props.x 访问保持响应；3.5 之前解构拿到的是当次渲染的普通值，watch/computed 不追踪。开工先 Grep package.json 定版本。

## 为什么 ref 在 script 里忘 .value 时真值恒真

ref 是 `{ value }` 容器对象，对象恒 truthy，`if (loading)` 判的是容器；`loading = true` 是把容器引用整个换掉。script 段必须 `.value`，只有模板里自动解包。

## 为什么 v-for 用 index 当 key 会串数据

diff 按 key 复用节点；增删/排序后 index 与内容整体错位，复用错位节点导致输入框内容串行、过渡跳变。key 必须业务稳定 id。

## 为什么 v-if 和 v-for 不能写在同一元素

Vue 3 中 v-if 优先级高于 v-for：同元素时 v-if 先求值，表达式拿不到 v-for 作用域变量，引用 item 即报错。先筛后渲的语义用 computed 预过滤表达（`v-for="item in activeList"`）。（Vue 2 中 v-for 先执行，表现为全量渲染再逐个判，是性能陷阱；两代行为不同，别混淆。）

## 为什么 defineModel 要看项目版本

defineModel 是 3.4 编译器宏，低版本项目没有；同一项目混用宏与手写 props/emits 两套双向绑定，认知翻倍，按版本统一一套。

## 为什么 watch 侦听 reactive 对象不触发属性变更

直接传 reactive 对象等价于侦听引用，属性变更不换引用就不触发；getter 形式依赖精确到字段，deep 全量遍历大对象有开销。

## 为什么派生状态用 computed 而不是 watch 回写

computed 自动追踪依赖、惰性求值、带缓存；watch 回写要自己维护触发时机，漏一条路径即与源脱同步。

## 为什么异步 watch 回调要 onCleanup 防竞态

连续变更时两个请求并发，旧请求后到覆盖新状态；onCleanup 在下次触发前执行，配 AbortController 作废上一个请求。

## 为什么「创建时跑一次 + 变化再跑」要用 immediate 收口

同一逻辑两条触发路径，改 fetch 只动一处就漏另一处；immediate 让首跑与后续走同一条 watch 路径。

## 为什么定时器不清理在 SPA 里危害大

路由切换销毁的是组件实例不是页面，泄漏的回调继续执行，访问已卸载的响应式对象还可能抛错，长会话累积成泄漏。

## 为什么 .vue 文件类型检查必须用 vue-tsc

.vue 是 SFC 单文件格式，tsc 只认 ts/tsx，模板表达式类型无从检查；vue-tsc 以 SFC 感知方式包装 tsc 一并查。

## 为什么禁止手搓基础控件

手搓控件缺可访问性、键盘交互、焦点管理与样式一致性，维护成本远高于引入库；组件库只选一套，混用主题与交互语义分裂。

## 为什么 Snowflake ID 过 Number() 会静默出错

JS Number 只有 2^53 个安全整数位，后端 Long 雪花 id 通常 19 位十进制，超出 `Number.MAX_SAFE_INTEGER` 后 `Number()`/`parseInt()` 静默截断成相邻错误值且不报错，比对与回传必不匹配。前端全程用 string 接收、比较与序列化。

# vue:vue-state-management

## 为什么 store 直接解构会丢响应性

store 是 reactive 代理，解构拔出的是值快照，脱离响应式上下文；`storeToRefs` 把 state/getter 保持为 ref 包装所以页面照常更新。方法（函数）不丢，可直接解；直接 `store.users` 属性访问不经过解构，无此坑。

## 为什么批量更新用 $patch

每次赋值都触发一遍订阅与渲染调度，批量导入/轮询回填成倍触发副作用；$patch 把一批变更合并为一次通知。

## 为什么禁把 store 状态复制成本地副本

两份状态靠手工同步必漂移，违反单一数据源；表单编辑的合法形态是拷贝再改、提交回写。

## 为什么 setup store 可以不挂组件直接调

Pinia setup store 是普通函数组合，`setActivePinia` 提供上下文后即可直调断言，无组件渲染依赖。

# vue:vue-performance

## 为什么高频切换用 v-show、少变条件用 v-if

v-if 真实挂载/卸载整棵子树，切一次付一次挂载成本；v-show 常驻 DOM 只切 display。初始大概率不渲染的块用 v-if 省常驻开销，两者是挂载成本与常驻成本的权衡。

## 为什么千条级数据集用 shallowRef

深层响应化对每条记录建递归 Proxy，是首渲染的隐藏大头；列表场景几乎只做整体刷新，深层响应性是白付的成本。

## 为什么 computed 要拆成链

拆分后每段有独立缓存，输入只影响链上相关段；需求变更只动一段，模板里可直接引用中间值。复杂 computed 是「无缓存的重复计算 + 不可复用」双重浪费。

## 为什么路由组件要懒加载

静态 import 把全部页面打进首屏 bundle，首屏体积与页面数线性增长；动态 import 按 chunk 分包，重组件用 defineAsyncComponent 进可视区才拉。

## 为什么千条级列表要虚拟滚动

卡顿根因是全量 DOM 的渲染与内存开销，渲染层其他优化救不回；虚拟滚动只渲染可视区，数据能分页切小先在数据层切。

# vue:vue-standards

## 为什么模板里不写复杂表达式，要收敛进 computed

模板表达式每次渲染都重新求值；computed 依赖不变即命中缓存，重复渲染不重算。收敛后模板只剩绑定与少量指令，可读性与渲染成本两头收益。

## 为什么 script setup 内容按固定区块组织

统一区块顺序让团队 review 按固定位置扫读（导入、状态、副作用一眼定位），也是 options API 时代「组件选项顺序」规范的组合式延续。

# vue:vue-test

## 为什么 jsdom 29 下 Vitest 会崩在 TextEncoder invariant

jsdom 29 注入的 TextEncoder 返回的 Uint8Array 与全局构造器不一致，esbuild 依赖该 instanceof invariant 直接崩；tests/setup.ts 用 node:util 原生 TextEncoder/TextDecoder 覆盖即可。react 栈同源坑见 react:react-coding-method 的 react-pitfalls。

## 为什么禁摸 wrapper.vm.$.setupState

$ 是内部实例结构，非公开契约，Vue 升级随时变形；公开通道是 defineExpose 显式暴露、DOM 断言与 emitted()。

## 为什么交互断言前必须 await nextTick

Vue 的 DOM 更新是异步批处理，trigger/改 props 后立即断言拿到的是旧 DOM，是单测头号假失败来源。
