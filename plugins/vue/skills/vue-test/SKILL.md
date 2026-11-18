---
name: vue-test
description: Vue 组件测试方法论（Vitest + @vue/test-utils）：mount 测试模式（setActivePinia/stubs/props 注入）、交互断言（trigger + nextTick、emitted 事件断言）、走暴露 API 不摸内部状态、store/组合式函数测试、jsdom 环境坑。当用户要「写 Vue 组件测试、Vue 单测、Vitest、@vue/test-utils、组件测试怎么写、emitted 断言、wrapper、Vue 测试环境报错」，或提到 Vue 测试、组件单测、test-utils 时使用。不要用于：TDD 纪律（红-绿-重构流程查 tdd:tdd-method）、接口/UI 自动化测试（查 autotest:pytest-api-autotest / autotest:playwright-ui-autotest）、React 组件测试不在本 skill 范围（react 栈暂无测试 skill）。
user-invocable: false
---

# vue-test —— Vue 组件测试方法论

本 skill 管 **Vue 生态的测试写法**（Vitest + @vue/test-utils 基线）；**测试纪律**（先写失败测试/命名抓 bug/测真东西）查 `tdd:tdd-method`——两者配合用：tdd 管流程与铁律，本 skill 管 Vue 侧落地。

测试栈按项目现状（Vitest 为主流基线），UI 库组件的测试写法 Grep 项目既有 spec 现状。**存量 Jest 项目**：按同构迁移概念直接写 Vitest——describe/it/expect 断言语义同构，`jest.*`（`jest.mock`/`jest.fn`/`jest.useFakeTimers`）对应替换为 `vi.*`；改到哪个测试文件就在该文件内落 Vitest 写法（改到即迁），不专项停线迁移。

## 一、组件测试基本形

```ts
import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import UserProfile from '../UserProfile.vue'

describe('UserProfile', () => {
  beforeEach(() => {
    setActivePinia(createPinia())   // 每例新 Pinia，防 store 状态串例
  })

  it('渲染用户信息', () => {
    const wrapper = mount(UserProfile, {
      props: { userId: '1' },
      global: { stubs: { UserAvatar: true, UserInfo: true } }  // 子组件打桩，测本组件
    })
    expect(wrapper.find('.user-profile').exists()).toBe(true)
  })

  it('触发 update 事件', async () => {
    const wrapper = mount(UserProfile, { props: { userId: '1' } })
    await wrapper.vm.handleUpdate(mockUser)
    expect(wrapper.emitted('update')![0]).toEqual([mockUser])   // 事件断言看 emitted
  })
})
```

要点：

- **子组件打桩**：测本组件的渲染与逻辑，子组件 `global.stubs` 桩掉——不把子组件的实现细节卷进来（集成验证交给 E2E/可视化验证）。
- **store 隔离**：`beforeEach` 里 `setActivePinia(createPinia())`，每例干净 store；不需要真发请求，store 方法可 `vi.spyOn` 打桩。
- **mock 边界**：网络请求 mock 在 API 层（`vi.mock('@/api/user')`），不 mock 到组件内部函数——测的是组件对数据的消费，不是 mock 自身。

## 二、交互与断言纪律

- **状态更新是异步的**：`trigger('click')` / 改 props / 改 store 后必须 `await nextTick()` 再断言 DOM——不 await 断言的是旧 DOM（头号假失败来源）。
- **事件断言走 `wrapper.emitted()`**：断言「发了什么事件、带什么 payload」，不监听 DOM 自定义事件字符串拼接。
- **走暴露的 API，禁摸内部**：`<script setup>` 组件默认封闭，断言经 DOM/`emitted()`/props 交互；确实要触达内部逻辑时经 `defineExpose` 显式暴露（公开契约），**禁** `wrapper.vm.$.setupState.xxx` 摸内部实例结构（非公开契约，升级即碎）。
- **测行为不测实现**：断言「点提交后发了 save 事件且 payload 正确」，不断言「loading ref 的值在某行变成了 true」——实现重构不该改测试。

## 三、异步与定时器

- 组件内 `setTimeout`/轮询逻辑：`vi.useFakeTimers()` + `vi.advanceTimersByTime()` 驱动，测完 `vi.useRealTimers()` 还原——不真等时钟。
- 异步请求流：mock 的 Promise 用 `flushPromises()`（test-utils 提供）推进一步到位；防竞态逻辑（onCleanup/AbortController）用「先发 A 再改 id 发 B，断言只有 B 落地」的时序用例覆盖。

## 四、store 与 composable 测试

- **store 测试**：不挂组件直接测——`setActivePinia(createPinia())` 后调 store 方法，断言状态变化（setup store 是普通函数组合，直接调）。
- **composable 测试**：依赖响应式上下文的用 `withSetup` 辅助（临时挂一个宿主组件执行 setup）；纯函数逻辑（无响应式依赖）直接当普通函数测。
- 边界：thin wrapper（纯模板透传）不值得单测，交给可视化验证；逻辑密度高的组件（表单校验/状态流转/复杂交互）是测试重心。

## 五、环境坑（触发时对照）

- **Vitest + jsdom 的 TextEncoder invariant 崩溃**：`tests/setup.ts` 用 Node 原生 `TextEncoder`/`TextDecoder` 覆盖 jsdom 注入版——详见 `vue:vue-coding-method` 的 vue-pitfalls「测试」节。
- **vue-tsc 也要过测试文件**：type-check 把 `*.spec.ts` 圈进去（exclude 掉测试文件会漏检测试代码类型）。
- **router 依赖的组件**：mount 时 `global.plugins: [createRouter({...})]` 注入测试路由，或桩掉 `useRouter`；集成形态（createApp + 真路由表）留给少量冒烟用例，组件单测默认桩。

## 六、与 Gate3 的衔接

前端 Gate3（单测批次）跑**受影响用例**：`vitest related --run <改动文件>` 或指定测试文件（全量 `vitest run` 只在交付基线/CI）；红-绿证据与批次纪律按 `tdd:tdd-method`；命令形态与项目特化以 `.claude/rules/verification-gates.md` 为准（存在则读、缺失按通用形态执行）。

## 七、用例与需求追踪

- `describe` / `it` 标题或用例上方注释写完整需求 ID（如 `it('未读不可删（ORDER-003-AC5）', ...)`）；禁裸 `AC5` / `§4.1` / 过程语言（二轮 / 拍板 / 待确认）。
- 组件测试与 AC 的对应关系从用例标题 / 注释的 ID 汇总生成，不手维护第二份。
