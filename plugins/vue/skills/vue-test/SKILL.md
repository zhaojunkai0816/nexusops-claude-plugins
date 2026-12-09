---
name: vue-test
description: "本 skill 用于 Vue 组件测试（Vitest + @vue/test-utils）：当用户要写 Vue 组件单测、断言组件交互与 emitted 事件、测 store 或 composable、排查 jsdom 环境报错时使用。关键词：Vue 测试、组件单测、Vitest、@vue/test-utils、wrapper、emitted 断言、测试环境报错。"
user-invocable: false
---

# vue-test

存量 Jest 项目按同构迁移直接写 Vitest：`describe`/`it`/`expect` 断言语义同构，`jest.mock`/`jest.fn`/`jest.useFakeTimers` 对应换成 `vi.*`。改到哪个测试文件就在该文件内落 Vitest 写法，不专项停线迁移。

## 一、组件测试基本形

最小可跑骨架：

```ts
import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import UserProfile from '../UserProfile.vue'

beforeEach(() => setActivePinia(createPinia()))   // 每例新 Pinia，防 store 状态串例

it('渲染用户信息', () => {
  const wrapper = mount(UserProfile, {
    props: { userId: '1' },
    global: { stubs: { UserAvatar: true } },   // 子组件打桩，只测本组件
  })
  expect(wrapper.find('.user-profile').exists()).toBe(true)
})

it('触发 update 事件', async () => {
  const wrapper = mount(UserProfile, { props: { userId: '1' } })
  await wrapper.vm.handleUpdate(mockUser)
  expect(wrapper.emitted('update')![0]).toEqual([mockUser])   // 事件断言看 emitted
})
```

- 子组件经 `global.stubs` 桩掉，只测本组件的渲染与逻辑。集成验证交给 E2E 或可视化验证。
- 每例 `setActivePinia(createPinia())` 拿干净 store。真发请求的 store 方法用 `vi.spyOn` 打桩。
- 网络请求 mock 在 API 层（`vi.mock('@/api/user')`），不 mock 组件内部函数。测的是组件对数据的消费。

## 二、交互与断言纪律

- 状态更新是异步的：`trigger('click')`、改 props、改 store 后先 `await nextTick()` 再断言 DOM。
  - 不 await 断言的是旧 DOM，头号假失败来源。
- 事件断言走 `wrapper.emitted()`，断言「发了什么事件、带什么 payload」。
- 不监听 DOM 自定义事件字符串拼接。
- 走暴露的 API，禁摸内部：断言经 DOM、`emitted()`、props 交互。
  - `<script setup>` 组件默认封闭，需触达内部逻辑时经 `defineExpose` 显式暴露。
  - **禁** `wrapper.vm.$.setupState.xxx` 摸内部实例结构，非公开契约，升级即碎。
- 测行为不测实现：断言「点提交后发了 save 事件且 payload 正确」，不断言「loading ref 在某行变成 true」。
  - 实现重构不该改测试。

## 三、快照断言

- **禁** 对整棵组件树做宽快照：无关的样式或文案改动都让 `toMatchSnapshot` 失败，测试退化成常量比对。
  - 快照只圈最小意图范围（单个子块或关键属性），或改用针对性断言（`find`、`emitted`）。
- **禁** 盲跑 `-u` 更新快照：没看 diff 就接受，等于把 bug 固化进快照。
  - 更新前逐条比对渲染差异，确认变化符合预期再接受。

## 四、异步与定时器

- 组件内 `setTimeout`、轮询逻辑用 `vi.useFakeTimers()` + `vi.advanceTimersByTime()` 驱动，不真等时钟。
  - 测完 `vi.useRealTimers()` 还原。
- 异步请求流：mock 的 Promise 用 `flushPromises()` 推进一步到位。
- 防竞态逻辑（onCleanup、AbortController）用「先发 A 再改 id 发 B，断言只有 B 落地」的时序用例覆盖。

## 五、store 与 composable 测试

- store 测试不挂组件：`setActivePinia(createPinia())` 后调 store 方法，断言状态变化。
- composable 测试：依赖响应式上下文的用 `withSetup` 辅助，临时挂一个宿主组件执行 setup。
  - 纯函数逻辑（无响应式依赖）直接当普通函数测。
- 边界：thin wrapper（纯模板透传）不值得单测，交给可视化验证。
  - 测试重心是逻辑密度高的组件（表单校验、状态流转、复杂交互）。

## 六、环境坑（症状到诊断）

### TextEncoder invariant

症状：报 `TextEncoder is not defined` 或 TextDecoder。

在 `tests/setup.ts` 用 Node 原生覆盖 jsdom 注入版：

```ts
import { TextEncoder, TextDecoder } from 'node:util'
globalThis.TextEncoder = TextEncoder
globalThis.TextDecoder = TextDecoder
```

诊断：`vitest run` 复现该 invariant 报错即命中。

### vue-tsc 漏检测试文件

症状：测试文件的类型错误没在 type-check 里报出。

确认 `tsconfig` 的 `include` 含 `*.spec.ts`。诊断：`vue-tsc --noEmit` 后在 spec 里故意写错类型，报错才算覆盖。

### useRouter 返回 undefined

症状：报 `Cannot read properties of undefined (reading 'push')`。

mount 时注入测试路由或桩掉 `useRouter`：

```ts
global: { plugins: [createRouter({ history: createMemoryHistory(), routes })] }
```

集成形态（createApp + 真路由表）只留少量冒烟用例，组件单测默认桩。

## 七、与 Gate3 的衔接

- 前端 Gate3（单测批次）跑受影响用例：`vitest related --run <改动文件>` 或指定测试文件。
- 全量 `vitest run` 只在交付基线、CI 跑。
- 红-绿证据与批次纪律按 `tdd:tdd`。
- 命令形态与项目特化以项目真实 Gate 命令为准，未定义按通用形态执行。

## 八、用例与需求追踪

- `describe` / `it` 标题或用例上方注释写完整需求 ID，如 `it('未读不可删（ORDER-003-AC5）', ...)`。
  - 需求 ID 写法（禁裸 `AC5`、`§4.1`、过程语言）见 `vue:vue-coding-style`「十、注释三层与必覆盖对象」节。
- 组件测试与 AC 的对应关系从用例标题、注释的 ID 汇总生成，不手维护第二份。
