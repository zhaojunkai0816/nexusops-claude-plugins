---
name: frontend-unit-test
description: 前端组件与单元测试方法论（Vitest + Testing Library，React / Vue / vanilla 通用）：组件逻辑、hooks / composables、工具函数、请求拦截器的测试设计与断言纪律（role/label 查询、userEvent、行为不实现）、mock 边界（网络 mock 在 API 层）、异步与 fake timers、覆盖率采集与阈值（v8 / istanbul，JSON 喂 autotest-loop）、组件单测与 E2E 的分层判定、AC 追溯、表单 schema 纯逻辑测试。当用户要「写前端单测、组件测试、Vitest、Testing Library、React 组件测试怎么写、hook 测试、composable 测试、前端覆盖率、vitest coverage、单测和 E2E 怎么分工、表单校验规则单测、schema 测试」时使用。Vue 生态写法细节（@vue/test-utils mount/stubs/emitted）查 vue:vue-test；页面级流程与 E2E 查 autotest:playwright-ui-autotest。 不要用于：Playwright E2E / UI 自动化（查 autotest:playwright-ui-autotest）、TDD 流程纪律（查 tdd:tdd-method）、后端 pytest 单测（查 autotest:pytest-unit-test）、Java 单测（查 java:junit）。
user-invocable: false
---

# frontend-unit-test —— 前端组件与单元测试方法论

前端测试只做 E2E 时，组件内部逻辑、边界分支、错误处理很难被稳定覆盖，且反馈慢。本 skill 管**组件/单元层**的测试设计与写法（Vitest + Testing Library 基线）；测试纪律（红-绿-重构、断言强度）查 `tdd:tdd-method`，Vue 生态具体写法查 `vue:vue-test`，页面流程与 E2E 查 `autotest:playwright-ui-autotest`。

## 一、范围与分层判定

| 被测对象 | 归属 | 手段 |
| --- | --- | --- |
| 纯函数、工具、格式化、校验 schema（zod / yup / 自定义 validator） | 单元测试 | Vitest，直接调用 |
| hooks / composables / store 逻辑 | 单元测试 | `renderHook` / `withSetup` |
| 组件渲染与交互（表单、列表、开关、错误态） | 组件测试 | Testing Library + jsdom |
| 多组件协作 + 真实路由 | 组件集成 / E2E | 少量集成测试或 Playwright |
| 页面流程、跨页导航、真实接口、权限 | E2E | `autotest:playwright-ui-autotest` |
| 视觉/布局/响应式 | 视觉回归 / 人工 | Playwright 截图或人工验收 |

判据：**断言能否脱离真实浏览器 + 真后端成立？** 能 → 组件/单元测试；必须真栈才成立 → E2E。不要用 E2E 验组件内部逻辑，也不要用组件单测冒充跨页流程。

## 二、三种基本范式

### 范式一：纯函数 / schema（最便宜，覆盖边界最彻底）

```ts
import { describe, it, expect } from 'vitest'
import { orderFormSchema } from '../order.schema'

describe('orderFormSchema', () => {
  it.each([
    ['缺少用户名', { amount: 1 }, 'username'],
    ['金额超精度', { username: 'u', amount: 0.001 }, 'amount'],
  ])('%s 应校验失败', (_desc, input, field) => {
    const result = orderFormSchema.safeParse(input)
    expect(result.success).toBe(false)
    expect(result.error?.issues.some(i => i.path.includes(field))).toBe(true)
  })
})
```

- 表单校验 schema 是纯逻辑：**边界矩阵（min-1/min/max/max+1、多字节、精度）优先在 schema 单测穷举**，比 E2E 快且稳。
- schema 单测不替代 UI 绑定测试（错误消息是否挂到字段）和后端校验测试（见 `autotest:pytest-api-autotest` 的 [field-contract-consistency.md](../pytest-api-autotest/references/field-contract-consistency.md)）。

### 范式二：hook / composable

```ts
import { renderHook, act } from '@testing-library/react'

it('超过上限后不再增加', () => {
  const { result } = renderHook(() => useCounter({ max: 2 }))
  act(() => { result.current.inc(); result.current.inc(); result.current.inc() })
  expect(result.current.count).toBe(2)
})
```

- 依赖响应式/组件上下文的（Vue composable）用 `withSetup` 辅助或 `vue:vue-test` 的写法；纯函数逻辑直接调用。
- 测**返回值与副作用**，不测内部 ref/state 名字。

### 范式三：组件交互

```tsx
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

it('必填为空时显示错误且不提交', async () => {
  const onSubmit = vi.fn()
  render(<OrderForm onSubmit={onSubmit} />)
  await userEvent.click(screen.getByRole('button', { name: '提交' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('用户名不能为空')
  expect(onSubmit).not.toHaveBeenCalled()
})
```

- Vue 侧用 `@vue/test-utils` 的 `mount` / `trigger` / `emitted`，写法见 `vue:vue-test`；本 skill 只给通用纪律。

## 三、断言纪律

- **按用户视角查询**：`getByRole` > `getByLabelText` > `getByText` > `getByTestId`；禁 `container.querySelector('.cls')`。
- **行为不实现**：断言「点击提交后发了什么请求 / 显示了什么错误 / 状态变成什么」，不断言内部 state 变量、组件实例字段、具体 class。
- **`userEvent` 优于 `fireEvent`**：前者模拟真实交互序列（focus / hover / 键盘）。
- **异步用 `findBy*` / `waitFor`**，不用固定 setTimeout；状态更新后先等断言条件成立。
- **一条用例一个行为**；断言消息用 `toHaveTextContent` 包含匹配，不精确等整句动态文案。
- **快照不是主断言**：`toMatchSnapshot` 只用于稳定结构回归，不作为行为验证；快照更新需人工确认。

## 四、Mock 边界

- **网络 mock 在 API 层**：MSW（推荐）或 `vi.mock('@/api/order')`——测组件对数据的消费，不 mock 组件内部函数。
- **不 mock 被测对象本身**：mock 掉被测 hook/组件的核心逻辑 = 测了个 mock。
- **子组件**：测试本组件时桩掉重子组件（Vue `global.stubs` / React mock 子模块），集成验证交给少量集成测试或 E2E。
- **时间**：`vi.useFakeTimers()` + `vi.advanceTimersByTime()`，测完 `vi.useRealTimers()`。
- **环境 API**：`matchMedia` / `ResizeObserver` / `IntersectionObserver` / `scrollTo` / `TextEncoder` 在 setup 文件统一补桩（jsdom 缺失项）。

## 五、覆盖率

```ts
// vitest.config.ts
export default defineConfig({
  test: {
    environment: 'jsdom',
    setupFiles: ['./tests/setup.ts'],
    coverage: {
      provider: 'v8',
      include: ['src/**'],
      exclude: ['src/**/*.d.ts', 'src/**/types.ts', 'src/generated/**', 'src/main.ts'],
      reporter: ['text', 'html', 'json'],   // json 产出 coverage-final.json
      thresholds: { lines: 80, statements: 80, functions: 80, branches: 70 },
    },
  },
})
```

- **只对组件/单元测试开 coverage**，E2E 覆盖率走 `autotest:autotest-loop` 的 UI 运行时轮（istanbul 快照），两者不混算。
- **阈值按层定**：纯函数/schema ≥90%；hooks/composables/store ≥80%；有逻辑的组件 ≥70–80%；纯展示组件、类型、生成代码排除。不追求 100%。
- `coverage-final.json`（istanbul 格式）可直接 `nexusops-autotest-loop-cli store`（配 `--source-root`），与 `autotest-loop` 的单元轮打通。
- 覆盖率是信号不是目标：先看未覆盖分支是否高价值，再补测试；不为凑行数写无断言用例。

## 六、AC 追溯

- 用例标题/注释写全 AC ID（`<STORY-ID>-AC<n>`），AC 标了 `UNIT` 层的必须由单测引用。
- 组件测试只能覆盖 `UNIT` / 部分 `UI` 行为的逻辑面；视觉呈现、布局、响应式 AC 归 E2E 或人工验收，不在单测里虚标。

## 七、环境与工程坑

- **jsdom 不是浏览器**：无真实布局，`getBoundingClientRect` 全 0，`scrollIntoView` 不存在——布局相关断言放 E2E。
- **测试文件类型检查**：`tsc` / `vue-tsc` 把 `*.spec.ts` 圈进去，别 exclude 掉测试代码。
- **模块 mock 提升**：`vi.mock` 会 hoist 到文件顶部，引用外部变量要用 `vi.hoisted`。
- **清理**：`afterEach(cleanup)`（Testing Library 新版自动）与 fake timers 还原，防用例间串状态。
- **测试目录**：跟随项目现状（`tests/unit/` 或与被测文件同级 `*.spec.ts`）；无约定时与被测模块同目录，便于镜像查找。

## Checklist

- [ ] 先判层：组件/单元测试能成立的不上 E2E。
- [ ] 表单 schema / 纯函数边界矩阵在单测穷举（min-1/min/max/max+1、多字节、精度）。
- [ ] 查询按 role/label；断言行为不实现；异步用 findBy/waitFor。
- [ ] 网络 mock 在 API 层，不 mock 被测逻辑；fake timers 用完还原。
- [ ] 覆盖率只对组件/单元测试开，阈值按层定，JSON 可喂 autotest-loop。
- [ ] AC ID 写全，UNIT 型 AC 有引用；视觉 AC 不在单测虚标。
- [ ] 受影响用例全绿（`vitest related --run <改动文件>` 或指定测试文件；交付基线/CI 再跑全量 `pnpm test` / `vitest run`），无只有快照没有行为的用例。
