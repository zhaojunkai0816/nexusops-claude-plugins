---
name: vue-state-management
description: Vue 状态管理规范（Pinia 主基线 + Vuex 存量迁移）：setup store 组织（状态/computed/按功能分组的方法）、storeToRefs 保响应解构、$patch 批量更新、readonly 导出、异步操作统一进 store、按业务域拆 store、Vuex 模块化组织与改到即迁。当用户要「Pinia store 怎么写、状态放哪、storeToRefs、全局状态、跨组件共享状态、$patch、Pinia 还是 Vuex、store 怎么拆模块」，或提到状态管理、Pinia、Vuex、store、全局状态时使用。不要用于：组件内局部状态的响应性写法（查 vue:vue-coding-method）、性能向的 shallowRef/批量更新细节（查 vue:vue-performance）。
user-invocable: false
---

# vue-state-management —— Vue 状态管理规范

本 skill 管**共享状态怎么组织**。选型判定（状态就近优先、何时提升全局）见 `vue:vue-coding-method` 第三节口诀；本 skill 管提升后的 store 怎么写。Pinia 为 Vue 3 主基线；Vuex 只维护不新建、改到即迁（见第五节）。

## 一、Pinia setup store 组织

Setup 语法（与组合式组件同构）为基线：

```ts
export const useUserStore = defineStore('user', () => {
  // 1. 状态：ref / reactive
  const users = ref<User[]>([])
  const currentUser = ref<User | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 2. 计算属性：computed（从状态派生，不存副本）
  const activeUsers = computed(() => users.value.filter(u => u.isActive))

  // 3. 方法按功能分组：获取（同步派生/查找）→ 异步操作 → 修改 → 重置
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

  const updateUser = async (user: User) => { /* 修改操作 */ }

  const resetStore = () => { users.value = []; currentUser.value = null; error.value = null }

  return {
    // 状态导出包 readonly——组件只读，修改必须走 store 方法（单向数据流）
    users: readonly(users),
    currentUser: readonly(currentUser),
    loading: readonly(loading),
    error: readonly(error),
    activeUsers,
    getUserById, fetchUsers, updateUser, resetStore
  }
})
```

组织纪律：

- **异步操作统一进 store**：loading/error/try-catch 三态在 store 里管一遍，组件只调方法 + 消费 loading/error——禁在组件里再包一层重复的 try/catch + 本地 loading（两处状态漂移）。
- **状态导出 `readonly()`**：组件侧只读；需要改走 store 方法。防止组件绕过方法直接改状态导致流转不可追踪。
- **单一数据源**：store 里有的状态组件不再复制一份本地 ref——组件需要响应式解构用 `storeToRefs`（见下），需要本地可编辑副本用「拷贝再改」（如表单回填 `ref({ ...store.user })`），提交时回写 store。
- **按业务域拆 store 文件**：`stores/user.ts`、`stores/order.ts` 一域一文件（大项目 `stores/modules/` 收拢）；跨域组合在 composable 里调多个 store，不在 store 里互相深度引用成环。

## 二、组件消费 store

### storeToRefs 解构（响应性红线）

- ❌ `const { users, activeUsers } = useUserStore()` —— 解构即丢响应性，页面不更新
- ✅ `const store = useUserStore(); const { users, activeUsers } = storeToRefs(store)`；**方法直接从 store 解**（`const { fetchUsers } = store`，函数不丢）
- **为什么**：解构拔出的 state/getter 是普通值快照；`storeToRefs` 保持 ref 包装。直接用 `store.users` 访问也行（不解构就没这坑）。

### 派生处理

- 组件里基于 store 状态的派生（过滤/排序/格式化）优先加进 store 的 computed（共享派生一处维护）；仅单组件用的派生留在组件 computed。

## 三、批量更新用 $patch

- ❌ 循环里逐条 `store.items[i] = x` / 逐字段连改（每次改动触发一遍订阅与渲染调度）
- ✅ `store.$patch(state => { state.items.splice(0, state.items.length, ...newItems) })` 或 `$patch({ count: 10, name: 'x' })` 一次提交
- **为什么**：$patch 把多个变更合并为一次订阅通知；高频循环更新（批量导入/轮询回填）不合并会成倍触发副作用。

## 四、状态提升判定（与主 skill 口诀衔接）

- 只本组件/本页用 → 组件 ref / 页面级 composable，**不进 store**（store 只收跨页共享的真全局态：登录态、字典、权限、跨页业务实体）。
- 「页面 A 跳页面 B 要带状态」 → 优先路由参数/查询串，持久共享才进 store。
- 预判「以后可能共用」不是进 store 的理由——复用是事后确认的（同就近判定）。

## 五、Vuex 存量迁移（Vue 2 项目 / 已有 Vuex 的项目）

**只维护不新建、改到即迁**：新状态一律 Pinia（或组件内 ref/composable）；存量 Vuex 模块只做缺陷修复，本次改动触达的模块按 Pinia setup store 重写（模块化组织到 `stores/<域>.ts`），不保留双轨。迁移期扩展 Vuex 时按模块化组织：

- `store/` 下 `state.js` / `getters.js` / `mutations.js` / `actions.js` + `modules/` 一域一模块（`modules/order.js`）。
- 模块内 `namespaced: true`，组件 `mapState('order', ...)` / `dispatch('order/fetch')` 带命名空间。
- 不在组件直接 `$store.state.x.y.z` 深链取值——经 getter 收口，防 store 结构重构牵连组件。
