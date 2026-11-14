# Playwright 工程结构规则（目录 / PO 四层 / fixtures / 数据 / mock / 报告）

> UI 测试的维护成本一半来自结构：用例里散落裸 locator、测试数据靠手工、登录态复制粘贴、报告没留证。本文件给 Playwright 工程的落点与分层纪律；场景设计见 [ui-case-design.md](ui-case-design.md)，选器/断言/等待纪律见 SKILL.md。

## 一、目录组织（跟项目框架约定，无约定用默认骨架）

```text
tests/e2e/
├── pages/                  # Page Object：locator + 页面动作
│   ├── login.page.ts
│   └── order-list.page.ts
├── flows/                  # Flow Object：跨页面业务步骤
│   └── create-order.flow.ts
├── fixtures/               # 自定义 fixture：auth / data / cleanup
│   └── index.ts
├── data/                   # Factory：测试数据构建（纯函数）
│   └── order.factory.ts
├── api/                    # API 客户端：用接口准备数据（不经 UI）
│   └── order.api.ts
├── <epic>/<feature>/       # 用例按需求层级镜像
│   └── order-create.spec.ts
└── setup/                  # global setup / storageState
    └── auth.setup.ts
```

- **用例目录镜像需求层级**（epic / feature），与后端 `tests/epic_*/feature_*/` 同构；项目已有 E2E 目录则跟随现状，不另起一套。
- 单元/组件测试不混放（归 `autotest:frontend-unit-test` 的 vitest 目录）。
- Python 栈（pytest-playwright）复用后端 [structure-rules.md](../../pytest-api-autotest/references/structure-rules.md)「三」的目录与 marker 约定，PO/Flow/Factory/API 四层概念一一对应。

## 二、Page Object 四层（语义与实现分离）

| 层 | 职责 | 禁止 |
| --- | --- | --- |
| **Page** | 页面语义 locator（只读属性）+ 页面级动作（`fillSearch` / `submit`） | 断言业务规则、跨页流程 |
| **Flow** | 跨页面/跨组件业务步骤编排（登录 → 建单 → 校验） | 裸 locator、直接 `page` 操作 |
| **Factory** | 纯数据构建，合法基线 + 覆盖参数，无副作用 | 网络、浏览器、读写文件 |
| **API** | 用接口准备/清理数据（不走 UI） | 用于「测 UI」——API 只做前置与后置 |

- **locator 集中在 Page 层**：用例正文只消费语义名（`orderPage.searchInput`），DOM 变了只改 Page 一处；用例与断言不动（自愈前提，见 SKILL.md §八）。
- **Factory 基线 + 篡改**：`buildOrder({ status: 'paid' })` 默认全合法，只传要变的字段——与后端 Factory 同思路。
- **数据准备走 API 不走 UI**：用 UI 造前置数据会把「造数据失败」混进「被测流程失败」；纯 UI 流程（如注册链路）例外，需在用例注释说明。
- 清理放 fixture teardown，用例内 `try/finally` 兜底；不依赖全局种子数据。

## 三、Fixtures 与隔离

- **登录态**：`auth.setup.ts` 登录一次生成 `storageState`，按角色分文件（`storageState.admin.json` / `user.json`）；用例按角色 `test.use({ storageState })`。登录页用例显式 `storageState: undefined`（fresh context）。
- **数据隔离**：每条用例自建自清；唯一值带时间戳/随机后缀，防并行撞车；不依赖前一条用例副作用。
- **清理**：数据清理 fixture 统一 teardown，失败也执行；清理失败只告警不掩盖用例结果。
- **并行**：用例无隐式顺序；`workers` / 分片配置在 `playwright.config.ts`，不靠 `--workers=1` 苟且。
- **角色矩阵**：权限类用例按角色参数化（管理员 / 普通用户 / 未登录），storageState 对号入座。

## 四、Playwright 配置基线

```ts
// playwright.config.ts —— 形态按项目现状，以下为必含项
export default defineConfig({
  testDir: './tests/e2e',
  use: {
    baseURL: process.env.E2E_BASE_URL,        // 禁写死域名；按环境注入
    trace: 'retain-on-failure',               // 失败留证
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    actionTimeout: 15_000,
  },
  retries: process.env.CI ? 1 : 0,            // 仅环境类 flaky；断言失败不重试
  reporter: [['html', { open: 'never' }], ['junit', { outputFile: 'reports/junit.xml' }]],
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['iPhone 13'] } },   // 有响应式 AC 才开
  ],
})
```

- **`baseURL` 只从环境注入**，用例一律相对路径 `page.goto('/orders')`；多环境见 [ui-environment-config.md](ui-environment-config.md)。
- **重试只给环境类**：`retries` 不是 flaky 解药，断言/选器失败要修根因（SKILL.md §五）。
- **报告三件套**：HTML 报告 + JUnit XML（CI 消费）+ 失败 trace/screenshot/video；产物路径进 `.gitignore`，CI 作 artifact 上传。
- **sharding**：大量用例用 `--shard=i/N` 水平拆分，不靠单机堆超时。

## 五、网络策略（mock 边界）

- **不 mock 自己的后端**：E2E 的价值就是真栈；mock 掉被测后端 = 测了个页面壳。
- 允许 mock / 拦截的场景：第三方服务（支付、地图、短信）、故障注入（500/超时/慢响应验错误态）、跨环境不可达依赖。
- 等待网络用 `waitForResponse`，不用固定 sleep；断言以 UI 终态为准，不以响应体为准。
- 接口造数走 `api/` 层真实调用（非 mock），失败时用例如实报环境问题。

## 六、选择器与可测试性约定

- 优先 role / label；交互元素强制带 `data-testid`（前端编码硬标准），命名 `<domain>-<element>`（如 `order-list-row`），项目已有约定则跟随；page object / 用例里用 `getByTestId()` 取用，禁 `locator('[data-testid="…"]')` 裸属性选择器。
- 组件库吞 `data-testid` 时用稳定 `id` / `name`（SKILL.md §一注释）。
- **缺锚点即补**：交互元素缺 `data-testid` 是前端债——落码时直接补到组件上（改到即迁），不为测试塞无用 class。

## 七、Tag / 分层运行

| tag / marker | 用途 | 默认 |
| --- | --- | --- |
| `@smoke` | 核心链路冒烟 | PR 必跑 |
| `@e2e` | 完整前后端栈的页面流程 | 默认屏蔽，发版/联调窗口跑 |
| `@ui` | UI 层用例（PO 动作） | 按批次跑 |
| `@requires:e2e` | 依赖真栈能力门控 | 能力缺失自动 skip |
| `@flaky-env` | 已知环境类不稳定 | 允许重试，需登记原因 |

- 受保护环境禁跑写真实业务数据的 E2E（见 [ui-environment-config.md](ui-environment-config.md)）。
- 用例标题/注释写全 AC ID，tag 与 AC 层标注一致。

## 八、反例 / 正例

- ❌ 用例里 `page.locator('.ant-btn-primary').nth(2).click()`。
  ✅ Page 层语义 locator `orderPage.confirmButton`，实现集中一处。
- ❌ 用 UI 登录 + UI 建 10 条数据再测列表。
  ✅ API 建数据 + storageState 登录，UI 只测被测流程。
- ❌ 失败只留一张控制台日志，没有 trace。
  ✅ trace/screenshot/video 失败留证，CI artifact 可下载。
- ❌ 断言失败就加 `retries: 3`。
  ✅ 分类根因：选器/时序/隔离，修根因。
- ❌ mock 掉后端接口让用例稳定。
  ✅ 真栈跑；只对第三方与故障注入用 route。

## Checklist（搭/改用例工程时）

- [ ] 目录镜像 epic/feature，PO/Flow/Factory/API 四层齐，locator 只在 Page。
- [ ] 数据自建自清、唯一后缀、不依赖前例副作用；前置数据走 API。
- [ ] 登录态按角色 storageState，登录页 fresh context。
- [ ] baseURL 环境注入、用例相对路径；无写死域名。
- [ ] trace / screenshot / video 失败留证，HTML + JUnit 报告进 CI artifact。
- [ ] 不 mock 自有后端；错误态用故障注入。
- [ ] tag/marker 分层，e2e 默认屏蔽，受保护环境禁写。
