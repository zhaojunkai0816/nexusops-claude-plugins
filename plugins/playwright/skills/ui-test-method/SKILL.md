---
name: ui-test-method
description: Playwright UI 自动化方法论：稳健选器、web-first 断言、自动等待、用例隔离与稳定性、失败分类。当 UI 自动化需要方法论指引时使用；项目 UI 规则读项目本地 .claude/rules/。
---

# ui-test-method —— Playwright UI 自动化方法论

Playwright UI 自动化的选器、断言、等待、隔离、稳定性与失败分类方法论。供 `ui-tester` agent 与直接写 UI 用例时参照。

## 一、选器优先级

按以下优先级选选择器，从稳健到脆性：

1. **role**（`getByRole`）—— 语义角色，最稳健。
2. **label**（`getByLabel`/`getByText`）—— 可见文本，次稳健。
3. **test-id**（`getByTestId`）—— 显式测试锚点，稳但需业务代码配合加 `data-testid`。
4. **css**（`locator('.cls')`）—— 兜底，仅在前三者不可用时用，选稳定 class。

**禁用**：第 N 个子元素定位（`:nth-child`）、动态生成的 class、xpath 轴定位（`/parent::`）、基于 DOM 位置的选器——这些都是脆性选择器，DOM 一变即失效。

## 二、web-first assertions（禁 fixed sleep）

- 用 `expect(locator).toBeVisible()` / `toBeEnabled()` / `toHaveText()` 等 web-first 断言，Playwright 自动重试到超时。
- **禁** `page.waitForTimeout(ms)` / `sleep` 兜底时序——时序问题靠 web-first 断言或 `waitFor` 事件，不靠固定等待。
- 仅在 web-first 断言无法覆盖的场景（如等待网络响应）用 `waitForResponse` / `waitForLoadState`。

## 三、自动等待

Playwright 的 action 方法（`click`/`fill`/`check` 等）内置自动等待，会等元素可见、可交互、稳定后再操作。**不要**手动 `waitFor` 后再 action——直接 action 让自动等待工作。

## 四、用例隔离

- 每条用例用独立 `BrowserContext`（`test.use({ storageState: ... })` 或新建 context），不共享登录态/cookie。
- 用例间数据隔离：不依赖前一条用例的副作用，每条用例自包含。
- 并行执行友好：用例无隐式顺序依赖。

## 五、稳定性策略

- **flaky 排查根因**：时序（改 web-first 断言）/ 隔离（独立 context）/ 选器（换稳健选器），不靠 `retries` 掩盖。
- **重跑**：仅对环境类 flaky 允许重试，断言/选择器失败不重试。
- **录制回放**：`playwright codegen` 录初稿，再人工稳定化选器与断言，不直接用录制产物。

## 六、失败分类

每条失败用例归入以下三类之一，驱动后续动作：

- **选择器失效**（DOM 结构变 / 选器脆性）→ 修选器，重跑。
- **断言失败**（实际行为与预期不符）→ 报缺陷，**不擅自放宽断言**。
- **环境问题**（服务未起 / 网络 / 超时）→ 报环境，标记重跑。

## 七、何时读项目本地规则

若项目本地 `.claude/rules/` 有 UI 相关规则（如项目专属的选器约定、test-id 命名、组件库选器偏好），**先确认文件存在再读**，缺失则跳过，不凭记忆编造。项目规则优先于本通用方法论。
