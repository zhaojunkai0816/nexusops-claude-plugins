---
name: vue-state-management
description: "本 skill 用于 Vue 共享状态管理：Pinia setup store 的组织、拆分与消费，Vuex 存量模块向 Pinia 迁移。当用户要「Pinia store 怎么写、状态放哪、全局状态、跨组件共享状态、$patch、store 怎么拆模块、Pinia 还是 Vuex、Vuex 怎么迁 Pinia」，或提到状态管理、Pinia、Vuex、store、全局状态时使用。"
user-invocable: false
---

# vue-state-management —— Vue 状态管理规范

## 一、拆分粒度与选型

按业务域拆 store，一域一文件。三种判定：

- 一个 store：同一业务域的状态与操作同生共死（`stores/user.ts`、`stores/order.ts`），不按实体或页面拆。
- 拆成多个：两个域状态独立、消费方不同，各建一个 store，大项目收拢到 `stores/modules/`。
- 跨域组合在 composable 里调多个 store，不在 store 之间互相深度引用成环。
- 不进 store：只本组件/本页用 → 组件 ref 或页面级 composable。
  - 跨页共享的真全局态（登录态、字典、权限、跨页业务实体）才进 store。
  - 「页面 A 跳页面 B 要带状态」优先路由参数/查询串，持久共享才进 store。
  - 预判「以后可能共用」不是进 store 的理由，复用是事后确认的。
- 就近与提升的口诀见 `vue:vue-coding-method`「状态管理」节。

## 二、Pinia setup store 组织

Setup 语法为基线，三条组织纪律：

- 异步操作统一进 store：loading/error/try-catch 三态在 store 里管一遍，组件只调方法并消费 loading/error。
  - 禁在组件里再包一层重复的 try/catch 与本地 loading（两处状态漂移）。
- 状态导出 `readonly()`：组件只读，修改走 store 方法，防止绕过方法直接改状态导致流转不可追踪。
- 单一数据源：store 里有的状态，组件不再复制一份本地 ref。
  - 响应式解构用 `storeToRefs`（见第三节）。
  - 需要本地可编辑副本用拷贝再改，如表单回填 `ref({ ...store.user })`，提交时回写 store。

骨架按「获取 → 异步操作 → 修改 → 重置」分组方法，异步三态照 fetchUsers 写：

```ts
export const useUserStore = defineStore('user', () => {
  // 1. 状态：ref / reactive
  const users = ref<User[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 2. 计算属性：computed（从状态派生，不存副本）
  const activeUsers = computed(() => users.value.filter(u => u.isActive))

  // 3. 方法按功能分组
  const getUserById = (id: string) => users.value.find(u => u.id === id)

  const fetchUsers = async () => {
    loading.value = true
    error.value = null
    try {
      users.value = await userApi.getUsers()
    } catch (err) {
      error.value = err instanceof Error ? err.message : '获取用户失败'
      throw err   // 是否上抛按调用方是否需要感知决定，但 error 态必须落 store
    } finally {
      loading.value = false
    }
  }

  // 4. 导出：状态包 readonly——组件只读，修改必须走 store 方法（单向数据流）
  return {
    users: readonly(users), loading: readonly(loading), error: readonly(error),
    activeUsers, getUserById, fetchUsers,
  }
})
```

## 三、组件消费 store

### 解构取状态

- 反例：`const { users } = useUserStore()` 解构出普通值快照，状态变化页面不更新。
- 正例：状态与派生经 `storeToRefs(store)` 解构，方法直接从 store 解，函数不丢。

### 派生处理

- 组件里基于 store 状态的派生（过滤/排序/格式化）优先加进 store 的 computed，共享派生一处维护。
- 仅单组件用的派生留在组件 computed。

## 四、批量更新用 $patch

- 反例：循环里逐条 `store.items[i] = x`、逐字段连改，每次改动触发一遍订阅与渲染调度。
- 正例：一次 `$patch` 提交全部变更。
  - `store.$patch(state => { state.items.splice(0, state.items.length, ...newItems) })`
  - 对象式：`$patch({ count: 10, name: 'x' })`
- 批量导入、轮询回填等高频更新不合并会成倍触发副作用。

## 五、Vuex 存量迁移

只维护不新建、改到即迁：新状态一律 Pinia（或组件内 ref/composable），存量 Vuex 只做缺陷修复，触达的模块按 Pinia setup store 重写，不保留双轨。

按模块迁移，一次一个模块，完成后再迁下一个：

1. 选定一个 Vuex 模块，记录它的 action 名与入参签名。
2. 在 `stores/<域>.ts` 建 Pinia setup store：state → ref，getter → computed，action → async 方法，骨架见第二节。
3. action 同名同参承接：`dispatch('order/fetch', id)` 机械替换为 `orderStore.fetch(id)`，入参与副作用不变。
4. 组件读状态：`mapState`、`mapGetters`、`$store.state.x.y.z` 深链换成 `storeToRefs(store)` 加 store 字段，不深链取值。
5. 该模块调用点全部切换后删 Vuex 模块，再迁下一个。

迁移期必须扩展 Vuex 时，按模块化组织：

- `store/` 根按职能分文件：`state.js`、`getters.js`、`mutations.js`、`actions.js`。
- `modules/` 一域一模块（如 `modules/order.js`）。
- 模块内 `namespaced: true`，组件 `mapState('order', ...)` 与 `dispatch('order/fetch')` 带命名空间。
