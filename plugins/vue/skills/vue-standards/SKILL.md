---
name: vue-standards
description: "本 skill 用于 Vue 编码规范：SFC 结构、命名、目录落位、依赖方向、路由组织、lint 配置与注释纪律。当用户要「Vue 组件怎么命名、script setup 代码怎么组织、Vue 目录结构怎么搭、路由怎么拆分/守卫放哪、ESLint/Prettier 怎么配、代码注释怎么写」，或提到 Vue 编码规范、命名规范、SFC 结构、组件选项顺序时使用。"
user-invocable: false
---

# vue-standards：Vue 项目编码规范

本 skill 管代码长什么样：目录落位、SFC 结构、命名、依赖方向、路由、lint、注释。组件行为怎么写（响应性/通信/复杂交互）查 `vue:vue-coding-method`。基线 Vue 3 组合式 API，Vue 2/options 存量按文末「存量迁移」处理。

## 落地顺序（新页面 / 新组件）

按顺序走，完成判据不满足就停在本步返工，不带着缺口进下一步：

1. **落位**：页面进 `views/<domain>/`，跨域复用才提顶层共享目录；文件路由框架沿用 `pages/`、`app/` 等框架目录。
   - 完成判据：新文件目录由「谁用」决定，仓库没有与 `views/` 并行的 `features/`。
2. **组件内三判据**：模板只做绑定与少量指令，条件聚合/格式化收敛进 computed，样式默认 `scoped`。
   - 完成判据：模板没有链式表达式与格式化函数调用，样式块带 `scoped`。
3. **命名**：组件 PascalCase 多词，composable/store 加 `use` 前缀，模板事件 kebab-case。
   - 完成判据：`vue/multi-word-component-names` 零报错。
4. **依赖方向**：`views/` 只引本域与顶层共享，顶层共享不 import `views/`，域间不互引，跨域就提顶层。
   - 完成判据：Gate1 类型检查 + lint 零错。无 lint 基线时走第二节「无基线兜底」。
5. **注释**：按三层粒度写，导出函数与组件契约逐项覆盖，非直觉业务规则带完整需求 ID。
   - 完成判据：第七节必覆盖对象逐项有注释，需求 ID 带域前缀且无链接。
6. **Gate**：Gate1 类型检查 + lint，注释门，性能影响评估（转 `vue:vue-coding-method`）。
   - 完成判据：全绿再进下一批，不攒批验证。

## 一、目录骨架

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

- 共享判定以后续复用为准：只本域用留 `views/<domain>/`，≥2 个业务域共用才提顶层。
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

## 五、路由组织

- 路由组件一律懒加载：`component: () => import('@/views/order/OrderList.vue')`。
- 重型组件（图表/编辑器）用 `defineAsyncComponent`，性能依据查 `vue:vue-performance`。
- 根路径 redirect 到默认页：`{ path: '/', redirect: '/home' }`，换入口只改一行。
- 按域拆 `router/modules/`，守卫集中 `router/guards.ts`，不散在组件里。

## 六、样式穿透与 lint 基线

- Vue 3 改子组件/组件库样式统一 `:deep(.el-table__row)`。
- 穿透只用于定向覆盖组件库内部结构，主题级定制走组件库 css 变量。
- 关键规则、prettier 与分层边界全文见 [`references/lint-baseline.md`](references/lint-baseline.md)。
- 新项目按基线起步，已有配置以项目为准。

## 七、注释三层与必覆盖对象

按「会不会被 grep 到」分层写，不写复述代码的废话注释：

1. 文件级：公共模块写用途与职责边界，如 `/** 用户管理相关工具函数 @module utils/user */`。
2. 函数级：导出的函数/composable 写 `@param` / `@returns`，必要时 `@example`，局部函数一行即可。
3. 逻辑级：只解释思路与取舍，如「二分查找把 O(n) 降到 O(log n)」「规避 Safari 的 xxx bug」。

非直觉业务规则再加需求追踪号：规则内容 + 完整需求 ID 尾注，一行写完。

- 示例：`// 未读不可删：先读后删，未读副本删除拒绝（NOTIF-INV11）。`
- ID 写全域前缀。

必覆盖对象是新增/改动逐一对照的硬基线，不随项目有无样例漂移：

- 导出函数 / composable：函数级注释，公共模块补文件级。
- 组件 props / emits：每项一行说明，组件头一段职责说明。
- store 异步 action / 非直觉 getter：写明非直觉点，同步 setter 不强求。
- 非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）：写明非直觉点。
- 业务规则 / 交互约束（非直觉）：规则内容 + 完整需求 ID 尾注。
- request 层拦截器与 helper（token 单飞刷新、错误去重弹栈）：必写，最典型的非直觉关键逻辑。
- utils 导出函数：一句话用途 + 边界。

项目已有好样例时先 Grep 现状跟随写法，冷启动区域按本清单兜底。

## 八、存量迁移（Vue 2 / options API）

- Vue 2 只维护不新增：新组件/新页面一律 Vue 3 组合式，不等待专项迁移。
- 存量组件改到即迁：本次改动涉及的组件按组合式重写，不顺手重写无关组件。
- 迁移期 options API 选项顺序（未用的省略）：
  - `name → components → props → data → computed → watch → 生命周期 → methods → render`
  - props 类型化用 `Object` 声明或 `PropType<T>`。
- 全局 API 按 Vue 3 官方 mapping 替换，不为兼容 Vue 2 保留双轨：
  - `new Vue` → `createApp`、filters → 函数/computed、`$listeners` → `$attrs`。

## 九、反模式（写前对照）

- 禁裸数组声明 props/emits（`defineProps(['title'])`）：丢类型，TS 查不出漏传与错传。
- 禁 `/deep/` 与 `>>>`：Vue 3 编译器不再支持，存量遗留静默失效。
- 禁裸需求号（`AC5` / `§4.1`）与链接：读者无法从尾注回溯到需求条目。
- 禁过程语言（「二轮 / 拍板 / 待确认」）进代码：注释只留稳定结论，过程留交付记录。
- 禁把跨域组件复制进两个 `views/` 域：两份实现漂移，改一处漏一处。
- 禁逐次追加参数消 lint：补丁堆叠膨胀，超过 4 个收拢为参数对象。
