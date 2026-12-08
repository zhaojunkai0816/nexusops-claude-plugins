# web 插件

跨框架前端公共能力插件：**框架无关（React / Vue / vanilla 通用）**的前端测试与性能验证。框架/生态专属写法留在 react / vue 插件，测试执行与补测闭环归 autotest，跨栈性能方法论归 performance。

## 三个 skill

| Skill | 管什么 |
| --- | --- |
| `web-unit-test`（hidden） | 前端组件/单元测试方法论（Vitest + Testing Library）：组件/单元/E2E 分层判定、纯函数·hook·组件交互三种范式、断言纪律、mock 边界、覆盖率采集与阈值、AC 追溯、jsdom 环境坑 |
| `web-performance-testing`（hidden） | 前端性能量化验证：Lighthouse CI 指标门（LCP/CLS/TBT/性能分）、bundle 体积门、Core Web Vitals 实验室与真实用户数据分工、React Profiler / Vue DevTools 运行时取证、大列表与交互卡顿定位 |
| `web-workspace`（hidden） | 前端多包 workspace（pnpm workspace / packages/*）编码纪律：形态判定（根兼应用 / apps+packages）、根级安装、workspace:* 依赖方向、source/built 包选型、Gate 按包圈范围 |

## 分工边界

- **本插件**：跨框架前端公共知识——测试怎么写（方法论）、性能怎么取证（量化验证）、多包 workspace 工程裁定。
- **框架写法细节**：Vue 生态 `vue:vue-test`（@vue/test-utils mount/stubs/emitted）/ `vue:vue-performance`；React 编码层性能 `vercel-react-best-practices:react-best-practices`；框架编码方法论 `react:react-coding-method` / `vue:vue-coding-method`。
- **测试执行与闭环**：`autotest` 插件——pytest 接口/单测、Playwright UI 自动化（含 Python pytest-playwright）、autotest-loop 覆盖率补测闭环、质量度量。
- **跨栈性能**：`performance` 插件——负载测试方法论与 k6 专项；前端性能的判定口径与产物落点仍以 `performance:performance-testing` 为真相源。
- **设计系统与 UI 设计**：`ui` 插件——设计令牌/设计红线、UI 设计规格、UI 状态契约、a11y 审查。
- **设计知识**：`ui-ux-pro-max`（设计数据库）、`frontend-design`（设计美学）；浏览器底层取证 `chrome-devtools-mcp`。

## 依赖

- 前端测试：项目内 `vitest` + `@testing-library/react`（或 `@vue/test-utils`）+ `jsdom`。
- 前端性能：`npm i -D @lhci/cli`；bundle 分析用 `size-limit` 或构建器自带 report。
- Node ≥ 18，CI 命令经 `npx` 调用（`npx @lhci/cli autorun` / `npx size-limit`）。

## 目录

```
web/
├── .claude-plugin/plugin.json
└── skills/
    ├── web-unit-test/SKILL.md
    ├── web-performance-testing/SKILL.md
    └── web-workspace/SKILL.md
```
