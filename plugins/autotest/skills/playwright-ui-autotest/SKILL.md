---
name: playwright-ui-autotest
description: "Playwright UI 自动化测试方法论。当用户要「设计 UI 测试场景、写 Playwright/E2E 测试、必填/长度/格式边界测 UI、选选择器、web-first 断言、用例隔离、flaky 排查、page object、多环境 UI 测试、本地起前后端服务验证页面」时使用。"
user-invocable: false
---

# playwright-ui-autotest —— Playwright UI 自动化一体

通用 Playwright 方法论，不读项目本地 rules、不凭记忆；项目特化的 UI 约定（组件库选器偏好、test-id 命名、业务页面结构）由 agent 运行时 Grep 项目现有 UI 测试代码确认既有模式。

## 按形态路由

| 你要做什么 | 读什么 |
| --- | --- |
| 设计 UI 测试场景（AC → 交互面 → 场景矩阵 → 用例） | [ui-case-design.md](references/ui-case-design.md) |
| 前端校验、后端注解、DB 约束三方对账（必填/长度/格式/精度） | [field-contract-consistency.md](../pytest-api-autotest/references/field-contract-consistency.md) |
| 写/改 Playwright 用例（选器/断言/等待/隔离/自愈） | 下方 §一~§八 |
| 工程结构（PO 四层、fixtures、数据、mock、并行分片、报告与 trace） | [ui-structure-rules.md](references/ui-structure-rules.md) |
| 多环境、账号池、受保护环境、能力门控 | [ui-environment-config.md](references/ui-environment-config.md) |
| 本地起前后端服务联调、看真实页面 | [local-app-verification.md](references/local-app-verification.md) |
| 按覆盖率缺口补 UI 用例 | `autotest:autotest-loop` 的 UI 运行时轮 + [ui-case-design.md](references/ui-case-design.md) §五 |

## 一、选器优先级

优先级 role（`getByRole`）→ label（`getByLabel` / `getByText`）→ test-id（`getByTestId`）→ css 兜底（`locator('.cls')`）。

- 业务组件可交互元素强制带 `data-testid`（前端编码硬标准：react:react-coding-method、vue:vue-coding-method）。
- 命名 `<domain>-<element>`（如 `order-list-row`），用例里用 `getByTestId('order-list-row')`。
- test-id 细则见 [ui-structure-rules.md](references/ui-structure-rules.md) §六。
- 禁写 `locator('[data-testid="…"]')` 裸属性选择器：绕过 `testIdAttribute` 配置与转义，改属性名时要全仓搜。

禁用的脆弱定位（DOM 一变即失效）：

- 第 N 个子元素定位（`:nth-child` / `:nth-of-type`）与 `.nth(N)` 位置取元素。
- 动态生成的 class、选择器串内 `${}` 插值（动态 class/id 信号）。
- xpath 定位（`//` 开头 / `xpath=` / 轴）。
- ElementHandle 旧 API（`page.$` / `page.$$` / `$eval` / `$$eval` / `$x`，绕过自动等待）。

> 组件库 test-id 透传坑：部分组件库（如 antd pro-components 的 ProForm）在组件顶层写的 `data-testid` 不透传到底层 input。testid 定位失效先 Grep 项目组件库是否吞 testid；失效时改用字段稳定 `id`（常拼成 `{formName}_{fieldName}`）或 `name` 属性定位，透传需放进 `fieldProps`。

> lint 拦截：上述脆弱定位器由 `nexusops-plugins` CLI playwright 栈 lint 拦截（6 条，`nexusops-plugins list --stack playwright`），css 兜底定位（`playwright-locator-css-fallback`）为 WARN 提醒。

## 二、web-first assertions（禁 fixed sleep）

- 用 `expect(locator)` 的 web-first 断言（`toBeVisible` / `toHaveText` 等），自动重试到超时。
- 禁 `page.waitForTimeout(ms)` / `sleep` 兜底时序，时序问题靠 web-first 断言或 `waitFor` 事件。
- 等网络响应用 `waitForResponse` / `waitForLoadState`。
- 视觉取证先断言状态：截图前先断言目标状态成立（截「选中态」先断言已选中），拿错误状态截图比对会把对的样式改坏。

## 三、自动等待

action（`click` / `fill` / `check` 等）内置自动等待，不要再手动 `waitFor` 后再 action。

## 四、用例隔离

- 每条用例独立 `BrowserContext`（`test.use({ storageState: ... })` 或新建 context），不共享登录态 / cookie。
- 用例间数据隔离：每条用例自建自清（见 [ui-structure-rules.md](references/ui-structure-rules.md)），不依赖前一条副作用。

> 登录页用例必须 fresh context：带预登录态（共享 storageState）访问 `/login` 表单可能不就绪或行为异常，显式 `test.use({ storageState: undefined })`。

## 五、稳定性策略

- flaky 先归因再修：时序改 web-first 断言、隔离改独立 context、选器换稳健选器，不靠 `retries` 掩盖。
- 仅环境类 flaky 允许重试，断言与选器失败不重试。
- `playwright codegen` 只录初稿，选器与断言人工稳定化后再用，不直接用录制产物。
- 改动/返工只跑受影响 spec：`playwright test <spec>` / `--grep "<场景>"` / `--last-failed`。
- 定位调试用单 spec 加 `--headed` 或 trace viewer，不用整轮 E2E 全量重跑「再试一次」。
- 全量 E2E 只在交付基线、发版、跨页面公共改动时跑。
- 虚拟滚动 / 懒加载列表：用组件库滚动容器 + `scrollIntoViewIfNeeded()` + `expect.poll(...)` 等目标行出现。
- 禁页面整体滚动与 `.nth()` 位置取元素（此类场景反复调不稳的主因），定位稳定后再跑该 spec 完整场景。

## 六、strict mode 多元素匹配

locator 匹配到多个元素时 action 报 `strict mode violation`：

- 期望唯一元素却匹配多个：选器不够精确，加 role / text 限定收紧。
- 确实要操作多个中的某一个：`.first()` / `.nth(n)` 显式指定。
- 断言多个错误提示：用 `.first()` 或遍历，直接 `expect(locator).toHaveText()` 会报 strict。

## 七、失败分类

每条失败用例归入三类之一，驱动后续动作：

- 选择器失效（DOM 结构变 / 选器脆性）：走 §八自愈路径，重跑。
- 断言失败（实际行为与预期不符）：报缺陷，不擅自放宽断言。
- 环境问题（服务未起 / 网络 / 超时）：报环境，标记重跑。

## 八、自愈优先（语义锚点 + 失败自愈）

DOM 一变选器全红是 UI 测试的头号维护成本。写的时候语义与实现分离（为可自愈而写），修的时候先语义重定位再动手（自愈优先于手改）。

### 写：语义锚点，locator 集中可替换

- page object / 用例引用目标一律用业务语义名（如 `搜索输入框`、`提交订单按钮`），用例正文不散落裸 locator。
- locator 实现集中在 page object 元素区一处定义，DOM 变了只改实现一处，语义名与断言都不动。
- 每个语义名的 locator 按 §一 优先级选当前最优实现，「修选器」即替换实现，不碰断言与流程。

### 修：失败先自愈，治愈必复核

选择器失效类失败按三层走，不直接红也不盲改：

1. 语义重定位：拿语义名在当前页面找候选。
   - role / label 换同义变体（文案改了试近义词）、test-id 改名前后缀对比。
   - 结构化属性（`name` / `placeholder` / `aria-label`）匹配。
2. 候选验证：候选必须过「行为一致」验，断言上下文内可见可交互、唯一匹配（过 strict mode），只凭文本相似不算数。
3. 人工复核固化：新 locator 作为候选报告（旧选器 → 新选器加重定位依据），人工确认后固化回 page object，自愈结果不静默生效，业务变更不能被自愈掩盖。

边界：自愈只管「目标还在、找法失效」，语义重定位找不到合理候选即目标本身没了，按断言失败 / 产品变更报缺陷，不自愈。自愈不是重试，不靠重跑掩盖失败，每次自愈留「旧 → 新」痕迹待复核。

## 九、场景设计（写用例前必做）

1. AC 分层：story 的 AC / R / BR / INV 逐条标适用层（UI / E2E），视觉/交互呈现类 AC 拆成可观察断言点。
2. 交互面清单：页面态 × 角色权限 × 数据态 × 操作 × 浮层，逐项标 covered / manual / n-a。
3. 三方字段对账：前端表单规则 × 后端校验注解 × DB 约束，逐字段判定一致性（[field-contract-consistency.md](../pytest-api-autotest/references/field-contract-consistency.md)）。
4. 场景矩阵：正向 / 负向 / 边界 / 状态流转 / 权限 / 空加载错误 / 并发防重 / 导航回退，每行落成一条用例并写全 AC ID。
5. 覆盖核对：AC 矩阵 + 交互面清单 + 字段矩阵三张表交叉，缺口显式列出，不静默遗漏。

完整方法与模板见 [ui-case-design.md](references/ui-case-design.md)。

## 十、三层分工（组件单测 / 组件集成 / E2E）

| 层 | 验证对象 | 手段 | 归属 |
| --- | --- | --- | --- |
| 组件/单元 | 组件逻辑、hooks/composables、utils、请求拦截器 | vitest + jsdom + testing-library | `web:web-unit-test`（Vue 细节 `vue:vue-test`） |
| 组件集成 | 多组件协作 + mock 网络 | testing-library（少量）/ Playwright Component Testing | 视项目栈，本 skill 只管 E2E |
| E2E | 真栈页面流程、跨页导航、真实接口、权限 | Playwright 浏览器 | 本 skill |

判据：断言能否脱离真实浏览器 + 真后端成立？能 → 组件单测，必须真栈才成立 → E2E。不要用 E2E 验组件内部逻辑（慢且脆），也不要用组件单测冒充跨页流程。

## 十一、运行口径与落点

- 多环境：
  - `baseURL` 环境注入（pytest-playwright `--base-url`，JS `use.baseURL`），禁写死域名。
  - `page.goto("/path")` 一律相对路径。
  - 登录凭据走账号池，`storageState` 按环境分文件，不跨环境复用。
  - 页面 E2E 由能力门控（`@pytest.mark.requires("e2e")` / `@requires:e2e` tag）。
  - 受保护环境禁跑写真实业务数据的 E2E。
  - 完整规则见 [ui-environment-config.md](references/ui-environment-config.md)。
- story 级 UI 用例（PO 模式页面动作）落 `tests/epic_*/feature_*/ui/test_*.py`，目录自动打 `ui` 标。
- JS 侧用例对应 `tests/e2e/<epic>/<feature>/*.spec.ts`。
- 页面级真 e2e（从 UI 出发、依赖完整前后端栈）落 `tests/bdd/e2e/` runner（pytestmark = ui + e2e）。
- 默认 `-m "not e2e"` 屏蔽，发版/联调窗口显式 `-m e2e` 跑。
- 其 steps 走 pages/ PO，剧本共享 `tests/bdd/features/` 池，写法见 `autotest:pytest-bdd`。

Python 栈目录与 marker 五件套（含 `requires` 能力门控）真相源在同插件 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」（路径打标样板同节），JS 侧结构见 [ui-structure-rules.md](references/ui-structure-rules.md)。

## 十二、本地应用验证

要起本地前后端服务做联调/可视化验证时，见 [local-app-verification.md](references/local-app-verification.md)：

- 多服务器编排用本插件 `scripts/with_server.py`，插件根取本 SKILL.md 上两级目录。
- `PLUGIN_ROOT="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"`
- 侦察-行动模式，`networkidle` 前勿查 DOM。
- 脚本当黑盒用：先 `--help`，不读源码防上下文污染。

## 需求追溯

用例标题 / 注释写全 AC ID（`<STORY-ID>-AC<n>`），UI/E2E 型 AC 必须在对应层有引用（API 用例引用不能替代），视觉/交互呈现类 AC 逐条映射到断言行，人工验收显式标 manual 不虚标 covered。`node "${CLAUDE_PLUGIN_ROOT}/bin/autotest-cli.cjs" ac` 据此核对层级覆盖。

## 规则来源（项目特化靠 agent Grep 现状）

- 组件库选器偏好（antd / MUI / 自研组件的选器习惯、testid 是否透传）：Grep 项目现有 page object / 用例。
- test-id 命名约定、page object 四层结构（Page / Flow / Factory / API 等）：Grep 项目现有 UI 测试目录结构。
- 业务页面路由 / 登录态管理：Grep 项目 globalSetup / storageState 配置。
