---
name: playwright-ui-autotest
description: Playwright UI 自动化方法论：稳健选器（role>label>test-id>css）、web-first 断言（禁 fixed sleep）、自动等待、用例隔离、稳定性与 flaky 排查、失败分类、选器失效自愈（语义锚点、语义重定位、治愈人工复核）、登录页 fresh context、strict mode 多元素匹配、多环境 baseURL 注入与登录态隔离；本地应用验证（with_server.py 前后端多服务器编排、侦察-行动模式、networkidle 陷阱）。当用户要「写 Playwright UI 测试、UI 自动化、选选择器、web-first 断言、用例隔离、flaky 排查、E2E 前端测试、page object、选器失效自愈、语义锚点定位、本地起前后端服务验证页面、联调验证、多环境 UI 测试、切环境跑 E2E、baseURL 配置」，或提到 Playwright、UI 测试、E2E、selector、locator、expect、toBeVisible、networkidle、self-healing 时使用。通用 Playwright 方法论；项目特化（组件库选器偏好、test-id 命名约定、业务 UI 约定）由 agent 运行时 Grep 项目现状。 不要用于：跑起来交互实测出报告（查 webapp-testing:webapp-testing）、浏览器 CLI 直接操作（查 playwright-cli:playwright-cli）、pytest 接口测试（查 autotest:pytest-api-autotest）。（原 ui-test-method）
user-invocable: false
---

# playwright-ui-autotest —— Playwright UI 自动化方法论（原 ui-test-method）

Playwright UI 自动化的选器、断言、等待、隔离、稳定性、失败分类与自愈方法论。通用 Playwright 方法论；项目特化的 UI 约定（组件库选器偏好、test-id 命名、业务页面结构）由 agent 运行时 Grep 项目现有 UI 测试代码确认既有模式，不读项目本地 rules 文件、不凭记忆。

## 一、选器优先级

按以下优先级选选择器，从稳健到脆性：

1. **role**（`getByRole`）—— 语义角色，最稳健。
2. **label**（`getByLabel` / `getByText`）—— 可见文本，次稳健。
3. **test-id**（`getByTestId`）—— 显式测试锚点，稳但需业务代码配合加 `data-testid`。
4. **css**（`locator('.cls')`）—— 兜底，仅在前三者不可用时用，选稳定 class。

**禁用**：第 N 个子元素定位（`:nth-child`）、动态生成的 class、xpath 轴定位（`/parent::`）、基于 DOM 位置的选器——这些都是脆性选择器，DOM 一变即失效。

> **组件库 test-id 透传坑**：部分组件库（如 antd pro-components 的 ProForm）在组件顶层写的 `data-testid` **不会透传到底层 input**（被吞未知 props）。若 testid 定位失效，改用字段稳定 `id`（组件常把字段 id 拼成 `{formName}_{fieldName}`）或 `name` 属性定位；要让 testid 透传需放进 `fieldProps` 而非组件顶层。agent 遇 testid 失效先 Grep 项目组件库是否吞 testid。

## 二、web-first assertions（禁 fixed sleep）

- 用 `expect(locator).toBeVisible()` / `toBeEnabled()` / `toHaveText()` 等 web-first 断言，Playwright 自动重试到超时。
- **禁** `page.waitForTimeout(ms)` / `sleep` 兜底时序——时序问题靠 web-first 断言或 `waitFor` 事件，不靠固定等待。
- 仅在 web-first 断言无法覆盖的场景（如等待网络响应）用 `waitForResponse` / `waitForLoadState`。

## 三、自动等待

Playwright 的 action 方法（`click` / `fill` / `check` 等）内置自动等待，会等元素可见、可交互、稳定后再操作。**不要**手动 `waitFor` 后再 action——直接 action 让自动等待工作。

## 四、用例隔离

- 每条用例用独立 `BrowserContext`（`test.use({ storageState: ... })` 或新建 context），不共享登录态 / cookie。
- 用例间数据隔离：不依赖前一条用例的副作用，每条用例自包含。
- 并行执行友好：用例无隐式顺序依赖。

> **登录页用例必须 fresh context**：测登录页时若带预登录态（共享 storageState）访问 `/login`，表单可能不就绪 / 行为异常。登录页用例显式 `test.use({ storageState: undefined })` 用 fresh context，不带预登录态。

## 五、稳定性策略

- **flaky 排查根因**：时序（改 web-first 断言）/ 隔离（独立 context）/ 选器（换稳健选器），不靠 `retries` 掩盖。
- **重跑**：仅对环境类 flaky 允许重试，断言 / 选择器失败不重试。
- **录制回放**：`playwright codegen` 录初稿，再人工稳定化选器与断言，不直接用录制产物。

## 六、strict mode 多元素匹配

Playwright 默认 strict mode：locator 匹配到**多个**元素时 action 会报错（`strict mode violation`）。

- 期望唯一元素却匹配多个 → 选器不够精确，收紧（加 role / text 限定）。
- 确实要操作多个中的某一个 → `.first()` / `.nth(n)` 显式指定，别让 strict mode 猜。
- 断言多个错误提示是否出现 → 用 `.first()` 或遍历，别直接 `expect(locator).toHaveText()`（多元素报 strict）。

## 七、失败分类

每条失败用例归入以下三类之一，驱动后续动作：

- **选择器失效**（DOM 结构变 / 选器脆性）→ 按自愈路径处理（见 §八：语义重定位 → 候选验证 → 人工复核固化），重跑。
- **断言失败**（实际行为与预期不符）→ 报缺陷，**不擅自放宽断言**。
- **环境问题**（服务未起 / 网络 / 超时）→ 报环境，标记重跑。

## 八、自愈优先（语义锚点 + 失败自愈）

UI 测试的头号维护成本是 DOM 一变选器全红。两半对策：**写**的时候语义与实现分离（为可自愈而写），**修**的时候先语义重定位再动手（自愈优先于手改）。

**写：语义锚点，locator 集中可替换**

- page object / 用例引用目标一律用**业务语义名**（如 `搜索输入框`、`提交订单按钮`），locator 实现集中在 page object 元素区一处定义，用例正文不散落裸 locator——DOM 变了只改实现一处，语义名不动则用例逻辑与断言都不动。
- 每个语义名的 locator 按 §一 优先级选当前最优实现；语义与实现分离后，「修选器」退化为替换实现，不碰断言与流程。

**修：失败先自愈，治愈必复核**

选择器失效类失败按三层走，**不直接红、也不盲改**：

1. **语义重定位**：拿语义名在当前页面找候选——role / label 换同义变体（文案改了试近义词）、test-id 改名前后缀对比、结构化属性（`name` / `placeholder` / `aria-label`）匹配。
2. **候选验证**：候选必须过「行为一致」验——断言上下文内可见可交互、唯一匹配（过 strict mode）；只凭文本相似就认不算数。
3. **人工复核固化**：新 locator 作为**候选**报告（旧选器 → 新选器 + 重定位依据），人工确认后固化回 page object——自愈结果**不静默生效**：文案/结构改动可能是业务变更，该红的测试不能被自愈掩盖。

**边界**：自愈只管「目标还在、找法失效」；语义重定位找不到合理候选 = 目标本身没了，按断言失败 / 产品变更报缺陷，不自愈。自愈不是重试——不靠重跑掩盖失败，每次自愈留「旧 → 新」痕迹待复核。

## 九、本地应用验证（起服务看真实页面）

要起本地前后端服务做联调/可视化验证时——多服务器编排（本插件 `scripts/with_server.py`，插件根 = 本 SKILL.md 上两级目录：`PLUGIN_ROOT="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"`）、侦察-行动模式、**networkidle 前勿查 DOM** 陷阱——见 [local-app-verification.md](references/local-app-verification.md)。脚本当黑盒用：先 `--help`，不读源码防上下文污染。

## 十、UI 轮落点与运行口径

- **多环境**：`baseURL` 从项目同一套环境配置注入（Python `pytest-playwright` 的 `--base-url`；JS `use.baseURL`），`page.goto("/path")` 用相对路径、禁写死域名；登录凭据走账号池、`storageState` 按环境分文件，不跨环境复用；页面 E2E 由 `capabilities.e2e` 门控（`@pytest.mark.requires("e2e")`），受保护环境禁跑写真实业务数据的 E2E。配置纪律见 [environment-config.md](../pytest-api-autotest/references/environment-config.md)。
- **story 级 UI 用例**（PO 模式页面动作）→ `tests/epic_*/feature_*/ui/test_*.py`——目录自动打 `ui` 标（路径打标样板见 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」marker 节）。
- **页面级真 e2e**（从 UI 出发、依赖完整前后端栈）→ `tests/bdd/e2e/` runner（pytestmark = ui + e2e），默认 `-m "not e2e"` 屏蔽，发版/联调窗口显式 `-m e2e` 跑；其 steps 走 pages/ PO，剧本共享 `tests/bdd/features/` 池（写法见 `autotest:pytest-bdd` skill）。
- 目录结构与 marker 五件套（+ `requires` 能力门控）的真相源在同插件 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」，本 skill 不另维护。

## 需求追溯

用例标题 / 注释写全 AC ID（`<STORY-ID>-AC<n>`）——UI 型 AC 必须在 UI 层有引用，`nexusops-rules docs ac` 据此核对层级覆盖。

## 规则来源（项目特化靠 agent Grep 现状）

本 skill 给通用 Playwright 方法论。项目特化的 UI 约定由 agent 运行时 Grep 项目现有 UI 测试代码确认既有模式：

- **组件库选器偏好**（antd / MUI / 自研组件的选器习惯、testid 是否透传）：Grep 项目现有 page object / 用例。
- **test-id 命名约定**、**page object 四层结构**（Page / Flow / Factory / API 等）：Grep 项目现有 UI 测试目录结构。
- **业务页面路由 / 登录态管理**：Grep 项目 globalSetup / storageState 配置。

公共插件不假设项目用某套 UI 框架；项目特化是项目自己的事，agent 运行时看代码现状落地。
