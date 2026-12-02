---
name: playwright-ui-autotest
description: "Playwright UI 自动化测试方法论。当用户要「设计 UI 测试场景、写 Playwright/E2E 测试、必填/长度/格式边界测 UI、选选择器、web-first 断言、用例隔离、flaky 排查、page object、多环境 UI 测试、本地起前后端服务验证页面」时使用。"
user-invocable: false
---

# playwright-ui-autotest —— Playwright UI 自动化一体

## 端到端主线

从 story 到覆盖回填，每步给交接物。只写用例时跳过第 1~4 步，从第 5 步落码。

1. 读 story，逐条 AC 标层（UI / E2E），视觉与交互类 AC 拆成可观察断言。交接：AC 分层表。
2. 扫交互面（页面态 × 角色 × 数据态 × 操作 × 浮层），逐项标 covered / gap / manual / n-a。交接：交互面清单。
3. 字段三方对账（前端规则 × 后端注解 × DB 约束），逐字段判定一致。交接：字段矩阵。
4. 出场景矩阵：输入 AC，输出正向、负向、边界、状态、权限、空载错误、并发防重、导航回退各一行。交接：矩阵表。
5. 用例落码：输入矩阵行，输出 spec 路径与用例名，标题写全 AC ID。交接：spec 文件。
6. 搭工程结构：PO 四层（Page / Flow / Factory / API），locator 只在 Page。交接：目录骨架。
7. 配环境：baseURL 环境注入、账号池、storageState 按角色分文件。交接：环境配置。
8. 运行：只跑受影响 spec，发版与联调才全量 e2e。交接：运行结果与退出码。
9. 失败归三类（选器失效 / 断言失败 / 环境问题），分别走自愈、报缺陷、报环境。交接：三类标签。
10. 选器失效走自愈三层，候选待人工复核，不静默改。交接：旧到新候选单。
11. 覆盖回填：AC 矩阵、交互面清单、字段矩阵三表交叉，缺口进补测队列。交接：覆盖核对表。

## 按任务读

- 写或改用例：按 §一 到 §七 落码。
- 设计 UI 场景：读 [ui-case-design.md](references/ui-case-design.md) 全文。
- 只写用例：不加载 [ui-case-design.md](references/ui-case-design.md) 全文，按矩阵行直接落码。
- 视觉 AC 映射断言：读 [ui-case-design.md](references/ui-case-design.md)「视觉层 AC」节。
- 字段三方对账：读 [对账参考](../pytest-api-autotest/references/field-contract-consistency.md)。
- 搭或改用例工程：读 [ui-structure-rules.md](references/ui-structure-rules.md)。
- 多环境与受保护环境：读 [ui-environment-config.md](references/ui-environment-config.md)。
- 起本地前后端服务联调：读 [local-app-verification.md](references/local-app-verification.md)。
- 按覆盖率补 UI 用例：走 `autotest:autotest-loop` 的 UI 运行时轮。
- 覆盖率缺口归因：读 [ui-case-design.md](references/ui-case-design.md) 第五节。

## 一、选器优先级

优先级 role（`getByRole`）→ label（`getByLabel` / `getByText`）→ test-id（`getByTestId`）→ css 兜底（`locator('.cls')`）。

- 业务组件可交互元素强制带 `data-testid`，前端编码硬标准见 `react:react-coding-method`、`vue:vue-coding-method`。
- 命名 `<domain>-<element>`（如 `order-list-row`），用例里用 `getByTestId('order-list-row')`。
- 禁写 `locator('[data-testid="…"]')` 裸属性选择器：绕过 `testIdAttribute` 配置与转义，改属性名时要全仓搜。

禁用的脆弱定位（DOM 一变即失效）：

- 第 N 个子元素定位（`:nth-child` / `:nth-of-type`）与 `.nth(N)` 位置取元素。
- 动态生成的 class、选择器串内 `${}` 插值（动态 class/id 信号）。
- xpath 定位（`//` 开头 / `xpath=` / 轴）。
- ElementHandle 旧 API（`page.$` / `page.$$` / `$eval` / `$$eval` / `$x`，绕过自动等待）。

### 组件库 test-id 透传坑

ProForm / ProField 这类包装组件，顶层写 `data-testid` 不透传到底层 input。

- 定位失效先 Grep 项目组件库是否吞 testid（pro-components、自研 Form 封装）。
- 首选改法：把 testid 放进 `fieldProps`，随字段属性落到真实 input。
- 例：`<ProFormText name="name" fieldProps={{ 'data-testid': 'order-form-name' }} />`。
- 取不到时退回字段稳定属性：`id`（常拼成 `{formName}_{fieldName}`）或 `name`。
- 兜底例：`locator('#orderForm_name')` 或 `locator('[name="name"]')`，只在这一处兜底。
- 补 testid 是前端债，落到组件层，不在用例里塞 class。

lint 拦截：上述脆弱定位器由 `nexusops-plugins` CLI playwright 栈 lint 拦截，共 6 条，`nexusops-plugins list --stack playwright` 可查。css 兜底定位（`playwright-locator-css-fallback`）为 WARN 提醒。

## 二、断言与等待

- 断言用 `expect(locator)`（`toBeVisible` / `toHaveText` 等），自动重试到超时。
- action 自带等待，禁 `waitForTimeout` / `sleep` 补偿时序，改 web-first 断言或 `waitFor` 事件。
- 等网络响应用 `waitForResponse` / `waitForLoadState`。
- 视觉取证先断言状态：截图前先断言目标状态成立，如截「选中态」先断言已选中，不拿错误状态截图比对。

## 三、用例隔离

- 每条用例独立 `BrowserContext`（`test.use({ storageState: ... })` 或新建 context），不共享登录态与 cookie。
- 用例间数据隔离：每条自建自清，不依赖前一条副作用，写法见 ui-structure-rules.md。
- 登录页用例必须 fresh context：显式 `test.use({ storageState: undefined })`。
- 带预登录态或共享 storageState 访问 `/login` 可能表单不就绪或行为异常。

## 四、稳定性策略

- flaky 先归因再修：时序改 web-first 断言，隔离改独立 context，选器换稳健选器，不靠 `retries` 掩盖。
- 仅环境类 flaky 允许重试，断言与选器失败不重试。
- `playwright codegen` 只录初稿，选器与断言人工稳定化后再用。
- 改动或返工只跑受影响 spec：

```bash
playwright test <spec>
playwright test --grep "<场景>"
playwright test --last-failed
```

- 退出码 0 = 全过，1 = 有用例失败，含重试后仍红。
- 定位调试用单 spec 加 `--headed` 或 trace viewer，不整轮全量重跑。
- 全量 E2E 只在交付基线、发版、跨页面公共改动时跑。
- 虚拟滚动与懒加载列表：用组件库滚动容器 + `scrollIntoViewIfNeeded()` + `expect.poll(...)` 等目标行出现。
- 禁页面整体滚动与 `.nth()` 位置取元素，定位稳定后再跑该 spec 完整场景。

## 五、strict mode 多元素匹配

locator 匹配多个元素时 action 报 `strict mode violation`。

- 期望唯一元素却匹配多个：选器不够精确，加 role 或 text 限定收紧。
- 确实要操作多个中的某一个：`.first()` / `.nth(n)` 显式指定。
- 断言多个错误提示：用 `.first()` 或遍历，直接 `expect(locator).toHaveText()` 会报 strict。

## 六、失败分类

每条失败用例归入三类之一，驱动后续动作：

- 选器失效（DOM 结构变 / 选器脆性）：走 §七 自愈路径，重跑。
- 断言失败（实际行为与预期不符）：报缺陷，不擅自放宽断言。
- 环境问题（服务未起 / 网络 / 超时）：报环境，标记重跑。

## 七、自愈优先（语义锚点 + 失败自愈）

选器失效按自愈处理：语义锚点、locator 集中、先语义重定位后手改。

### 写：语义锚点，locator 集中可替换

- page object 与用例引用目标一律用业务语义名（如 `搜索输入框`、`提交订单按钮`），用例正文不散落裸 locator。
- locator 实现集中在 page object 元素区一处定义，DOM 变了只改实现一处。
- 每个语义名按 §一 优先级选当前最优实现，修选器即替换实现，不碰断言与流程。

### 修：失败先自愈，治愈必复核

选择器失效类失败按三层走，不直接红也不盲改：

1. 语义重定位：拿语义名在当前页面找候选。
   - role / label 换同义变体（文案改了试近义词）、test-id 改名前后缀对比。
   - 结构化属性（`name` / `placeholder` / `aria-label`）匹配。
2. 候选验证：候选必须同时过三条，缺一不算。
   - 可见可交互：`expect(candidate).toBeVisible()` 通过，目标可被 action。
   - 唯一匹配：`expect(candidate).toHaveCount(1)` 通过，不触发 strict violation。
   - 行为一致：对候选执行原动作，看到与原用例相同的副作用（提交 / 跳转 / 行高亮）。
   - 只凭文本相似、DOM 位置相近不算候选。
3. 人工复核固化：新 locator 作为候选报告（旧选器 → 新选器加重定位依据），人工确认后固化回 page object。
   - 自愈结果不静默生效，业务变更不能被自愈掩盖。

边界：自愈只管「目标还在、找法失效」。重定位找不到合理候选即目标本身没了，按断言失败或产品变更报缺陷，不自愈。自愈不是重试，不靠重跑掩盖失败，每次自愈留「旧 → 新」痕迹待复核。

## 八、三层分工（组件单测 / 组件集成 / E2E）

| 层 | 验证对象 | 手段 | 归属 |
| --- | --- | --- | --- |
| 组件/单元 | 组件逻辑、hooks、utils | vitest + jsdom | `web:web-unit-test` |
| 组件集成 | 多组件协作 + mock 网络 | testing-library / CT | 视项目栈 |
| E2E | 真栈页面流程、权限 | Playwright 浏览器 | 本 skill |

- 组件单测的 Vue 细节查 `vue:vue-test`。
- 组件集成形式：少量 testing-library + Playwright Component Testing。
- 判据：断言能否脱离真实浏览器与真后端成立？能则组件单测，必须真栈才成立则 E2E。
- 不用 E2E 验组件内部逻辑，慢且脆。不用组件单测冒充跨页流程。

## 九、运行口径与落点

多环境：

- `baseURL` 环境注入（pytest-playwright `--base-url`，JS `use.baseURL`），禁写死域名。
- `page.goto("/path")` 一律相对路径。
- 登录凭据走账号池，`storageState` 按环境分文件，不跨环境复用。
- 页面 E2E 由能力门控（`@pytest.mark.requires("e2e")` / `@requires:e2e` tag）。
- 受保护环境禁跑写真实业务数据的 E2E。
- 完整规则见 [ui-environment-config.md](references/ui-environment-config.md)。

落点：

- story 级 UI 用例（PO 模式页面动作）落 `tests/epic_*/feature_*/ui/test_*.py`，目录自动打 `ui` 标。
- JS 侧用例落 `tests/e2e/<epic>/<feature>/*.spec.ts`。
- 页面级真 e2e（从 UI 出发、依赖完整前后端栈）落 `tests/bdd/e2e/` runner，pytestmark 为 ui + e2e。
- 默认 `-m "not e2e"` 屏蔽，发版或联调窗口显式 `-m e2e` 跑。
- 其 steps 走 pages/ PO，剧本共享 `tests/bdd/features/` 池，写法见 `autotest:pytest-bdd`。

Python 栈目录与 marker 五件套（含 `requires` 能力门控）真相源在同插件 [structure-rules.md](../pytest-api-autotest/references/structure-rules.md)「三」，路径打标样板同节。JS 侧结构见 [ui-structure-rules.md](references/ui-structure-rules.md)。

## 十、本地应用验证

起本地前后端服务做联调或可视化验证时，读 [local-app-verification.md](references/local-app-verification.md)：

- 多服务器编排用本插件 `scripts/with_server.py`，插件根取本 SKILL.md 上两级目录。
- `PLUGIN_ROOT="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"`
- 侦察-行动模式，`networkidle` 前勿查 DOM。
- 脚本当黑盒用：先 `--help`，不读源码防上下文污染。

## 需求追溯

用例标题与注释写全 AC ID（`<STORY-ID>-AC<n>`），UI/E2E 型 AC 必须在对应层有引用，API 用例引用不能替代。视觉与交互呈现类 AC 逐条映射到断言行，人工验收显式标 manual，不虚标 covered。`nexusops-autotest ac` 据此核对层级覆盖。

## 规则来源（项目特化靠 agent Grep 现状，不读项目本地 rules、不凭记忆）

- 组件库选器偏好（antd / MUI / 自研组件的选器习惯、testid 是否透传）：Grep 项目现有 page object 与用例。
- test-id 命名约定、page object 四层结构（Page / Flow / Factory / API）：Grep 项目现有 UI 测试目录结构。
- 业务页面路由与登录态管理：Grep 项目 globalSetup 与 storageState 配置。
