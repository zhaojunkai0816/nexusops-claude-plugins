---
name: web-unit-test
description: "前端组件与单元测试方法论（Vitest + Testing Library，React / Vue / vanilla）：组件逻辑、hooks/composables、工具函数、请求拦截器的测试设计与断言纪律、mock 边界、异步与 fake timers、覆盖率采集、组件单测与 E2E 分层判定。当用户要「写前端单测、组件测试、Vitest、Testing Library、hook 测试、composable 测试、前端覆盖率、单测和 E2E 怎么分工、表单 schema 单测」时使用。"
user-invocable: false
---

# web-unit-test —— 前端组件与单元测试方法论

管组件/单元层测试（Vitest + Testing Library 基线）：能脱离真浏览器与真后端断言的进单测，否则交 E2E、视觉回归与选器自愈。用户给组件、hook 或工具函数与测试目标，产出通过的 spec 文件与 `coverage-final.json`。

## 范围与分层判定

| 被测对象 | 归属 | 手段 |
| --- | --- | --- |
| 纯函数、工具、格式化、校验 schema（zod / yup / 自定义） | 单元测试 | Vitest，直接调用 |
| hooks / composables / store 逻辑 | 单元测试 | `renderHook` / `withSetup` |
| 组件渲染与交互（表单、列表、开关、错误态） | 组件测试 | Testing Library + jsdom |
| 多组件协作 + 真实路由 | 组件集成 / E2E | 每页面或每 feature ≤1–2 条集成测试；其余组件级，跨页流程交 Playwright |
| 页面流程、跨页导航、真实接口、权限 | E2E | `autotest:pytest-autotest` |
| 视觉/布局/响应式 | 视觉回归 / 人工 | Playwright 截图或人工验收 |

- 断言能脱离真实浏览器 + 真后端成立 → 组件/单元测试。
- 必须真栈才成立 → E2E。
- 不用 E2E 验组件内部逻辑，也不用单测冒充跨页流程。

## 测试预算与禁测

- 整 App / 真实路由的集成测试每页面或每 feature ≤1–2 条，跨页流程交 E2E；其余用 `mount(Component)` + props / 回调。
- 不写：静态页面标题、纯展示组件、设计系统陈列页、常量文案、只改 class 的样式。
- 同一失败模式的完整断言只在 UI 层写一次；schema 层测边界，API 层测拒绝；三层观察同一句文案时命题必须不同，字面量从共享 fixture 引用。
- 单测试文件建议 ≤300 行；同一 seed / token / fixture 出现 3 次抽 `tests/helpers`，禁止每个文件复制。

## 三种基本范式

### 范式一：纯函数 / schema（最便宜，覆盖边界最彻底）

```ts
// it.each 边界矩阵（imports 略）
it.each([
  ['缺少用户名', { amount: 1 }, 'username'],
  ['金额超精度', { username: 'u', amount: 0.001 }, 'amount'],
])('%s 应校验失败', (_desc, input, field) => {
  const result = orderFormSchema.safeParse(input)
  expect(result.success).toBe(false)
  expect(result.error?.issues.some(i => i.path.includes(field))).toBe(true)
})
```

- 表单 schema 是纯逻辑：边界矩阵（min-1/min/max/max+1、多字节、精度）优先在 schema 单测穷举。
- schema 单测不替代 UI 绑定测试（错误消息挂到字段）和后端校验，字段契约见 `autotest:pytest-autotest`。

### 范式二：hook / composable

```ts
// renderHook + act（imports 略）；用例名「超过上限后不再增加」
const { result } = renderHook(() => useCounter({ max: 2 }))
act(() => { result.current.inc(); result.current.inc(); result.current.inc() })
expect(result.current.count).toBe(2)
```

- 依赖响应式或组件上下文的 Vue composable 用 `withSetup` 临时挂宿主组件。
- 纯函数逻辑直接调用。
- 测返回值与副作用，不测内部 ref/state 名字。

### 范式三：组件交互

```tsx
// userEvent 交互 + findBy 异步断言（imports 略）；用例名「必填为空时显示错误且不提交」
const onSubmit = vi.fn()
render(<OrderForm onSubmit={onSubmit} />)
await userEvent.click(screen.getByRole('button', { name: '提交' }))
expect(await screen.findByRole('alert')).toHaveTextContent('用户名不能为空')
expect(onSubmit).not.toHaveBeenCalled()
```

- Vue 侧用 `@vue/test-utils` 的 `mount` / `trigger` / `emitted`。
- 本 skill 只给跨框架通用纪律。

## 断言三原则

- 行为不实现：断言用户可见结果或发出的请求，不断言内部 state、组件实例、class。
- 查询按用户视角：`getByRole` > `getByLabelText` > `getByText` > `getByTestId`。
- 禁 `container.querySelector`。
- 快照非主断言：`toMatchSnapshot` 只做稳定结构回归，更新必须人工确认。
- 文案断言用 `toHaveTextContent` 包含匹配，不精确等动态整句。
- 异步断言用 `findBy*` / `waitFor`，不用固定 `setTimeout`。
- 红-绿-重构与断言强度查 `tdd:tdd`。

## Mock 边界

- 网络 mock 在 API 层：MSW（推荐）或 `vi.mock('@/api/order')`，测组件对数据的消费。
- 不 mock 被测对象本身，mock 掉被测 hook 或组件的核心逻辑等于测了个 mock。
- 子组件：测试本组件时桩掉重子组件（Vue `global.stubs` / React mock 子模块）。
- 集成验证交给少量集成测试或 E2E。
- 时间：`vi.useFakeTimers()` + `vi.advanceTimersByTime()`，测完 `vi.useRealTimers()`。
- 环境 API 补桩写进 setup 文件：
  - `matchMedia` / `ResizeObserver` / `IntersectionObserver`。
  - `scrollTo` / `TextEncoder`。

### MSW 生命周期

```ts
// tests/setup.ts
beforeAll(() => server.listen({ onUnhandledRequest: 'error' }))
afterEach(() => server.resetHandlers())
afterAll(() => server.close())
```

- `onUnhandledRequest: 'error'` 让漏配 URL 的请求立即失败，不静默穿透。
- 每个用例后 `resetHandlers()`，防 `server.use` 覆盖泄漏到下一用例。
- 同 URL 后注册的 handler 优先，临时覆盖只在当前用例 `server.use`。
- handler 的 method 与 URL 逐字匹配实际请求，路径参数用 `:id`。
- 用 MSW 时不再 `vi.mock` HTTP 客户端，两层拦截会互相遮蔽。

## 异步与 act 警告

- 警告文案：`An update to X inside a test was not wrapped in act(...)`。
- 根因三类：
  - 异步更新未 await。
  - 事件后状态更新未进 act。
  - 定时器或订阅在测试结束后触发。
- 消除：await 交互与随后的 `findBy*` / `waitFor`，让更新在 act 内完成。
- 计时器推进包 `act(() => vi.advanceTimersByTime(n))`。
- 请求后先 `await screen.findBy...` 再断言，不等会让 MSW 响应落到测试外。
- 禁 `IS_REACT_ACT_ENVIRONMENT = false` 压警告，它掩盖真实泄漏。

## 覆盖率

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

- 只对组件/单元测试开 coverage，E2E 覆盖率走 `autotest:autotest-loop` 的 UI 运行时轮（istanbul 快照），两者不混算。
- workspace 共享包（`packages/*`）要么进 `include`，要么在 `exclude` 写明豁免理由；不允许页面层重复测、共享包零测试。
- 分母治理：纯展示组件、类型、生成代码、纯数据载体排除；不为了百分比给无行为代码写测试。
- 阈值按层定，不追求 100%：
  - 纯函数 / schema ≥90%。
  - hooks / composables / store ≥80%。
  - 有逻辑的组件 ≥70–80%。
  - 纯展示组件、类型、生成代码排除。
- `coverage-final.json`（istanbul 格式）可直接 `nexusops-autotest-loop-cli store`。
- 采集时配 `--source-root`，与 `autotest-loop` 的单元轮打通。
- 覆盖率是信号不是目标，先看未覆盖分支是否高价值，再补测试。
- 不为凑行数写无断言用例。

### 阈值不达标排障

- 先查分母：`include` 是否把生成代码、类型、`main.ts` 算进去。
- 核对 `exclude` glob 是否生效，`src/**/*.d.ts` 与 `src/generated/**` 要排除。
- v8 provider 把可选链、默认参数、解构记成隐式分支，branch 比例天然偏低。
- 需要精确分支口径时换 istanbul provider 对照。
- 未执行文件被计入时设 `coverage.all: false` 或收紧 `include`。
- 按目录分层设阈值（`thresholds` 支持 glob 键），不搞全仓一刀切。
- 确认 sourcemap 映射正确（Vue SFC / TS），否则覆盖记到构建产物。
- 防御式不可达分支用 `/* v8 ignore next */` 并写明依据，不整文件忽略。

## AC 追溯

- 用例用项目约定的标注（如 `ac('ORDER-003-ac5', '标题', fn)`）引用 AC ID，只标本用例直接证明的 AC；用例标题与注释不写 AC ID；AC 标 `UNIT` 层的必须由单测引用。
- 组件测试只覆盖 `UNIT` 和部分 `UI` 行为的逻辑面；UI / E2E 型 AC 由对应层引用，组件测试不冒充。
- 视觉呈现、布局、响应式 AC 归 E2E 或人工验收，不在单测虚标。

## 环境与工程坑

- jsdom 不是浏览器：无真实布局，`getBoundingClientRect` 全 0，`scrollIntoView` 不存在。
- 布局相关断言放 E2E。
- 报 `document is not defined` 或环境 API 缺失，先核 `environment: 'jsdom'` 与 setup 补桩。
- 不改断言迁就环境故障。
- `tsc` / `vue-tsc` 把 `*.spec.ts` 圈进类型检查，别 exclude 测试代码。
- `vi.mock` 会 hoist 到文件顶部，引用外部变量用 `vi.hoisted`。
- `afterEach(cleanup)` 防用例间串状态（Testing Library 新版自动）。
- 测完还原 fake timers，按需开 `restoreMocks` / `resetModules`。
- 测试目录跟随项目现状（`tests/unit/` 或与被测同级 `*.spec.ts`）。
- 无约定时与被测模块同目录，便于镜像查找。
- 自定义组件或 UI 库吞 `data-testid` 时先查透传，不改 `querySelector` 绕过。
- 自愈选器与视觉回归归 `autotest:pytest-autotest`，单测不复制。

## Flaky 用例分类

- 先单独跑该用例，再串行跑，定位是否隔离问题。
- 时序：异步未 await、`waitFor` 超时、fake timers 与真实 timer 混用。
- 共享状态：MSW `server.use` 未 reset、模块级变量、`vi.mock` 未还原、缺 cleanup。
- 数据：`Date.now` / `Math.random` / 时区 / locale / 并行数据碰撞。
- 环境：jsdom 缺 API、网络不稳、worker 资源竞争。
- 断言过严：精确等动态文案、像素快照、依赖元素顺序。
- 修根因，不靠 `retry` 掩盖。仅环境类允许重试并登记。

## 失败处理

| 现象 | 先查 | 处置 |
| --- | --- | --- |
| 断言失败 | 环境桩、数据、实现 | 补桩或修数据。真 bug 改实现，不放宽断言 |
| 覆盖率未达阈值 | 层阈值、分母、分支价值 | 调层阈值或补高价值分支 |
| 用例间歇失败 | flaky 分类 | 按时序、状态、数据、环境修根因 |

## 交付收尾

- 受影响用例全绿：`vitest related --run <改动文件>` 或指定测试文件。
- 交付基线或 CI 再跑全量 `pnpm test` / `vitest run`。
- 确认无只有快照没有行为的用例。
