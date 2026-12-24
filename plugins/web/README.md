# web 插件

跨框架前端公共能力插件：**框架无关（React / Vue / vanilla 通用）**的前端测试与性能验证。

## 三个 skill

| Skill | 管什么 |
| --- | --- |
| `web-unit-test`（hidden） | 前端组件/单元测试方法论（Vitest + Testing Library）：组件/单元/E2E 分层判定、纯函数·hook·组件交互三种范式、断言纪律、mock 边界、覆盖率采集与阈值、AC 追溯、jsdom 环境坑 |
| `web-performance-testing`（hidden） | 前端性能量化验证：Lighthouse CI 指标门（LCP/CLS/TBT/性能分）、bundle 体积门、Core Web Vitals 实验室与真实用户数据分工、React Profiler / Vue DevTools 运行时取证、大列表与交互卡顿定位 |
| `web-workspace`（hidden） | 前端多包 workspace（pnpm workspace / packages/*）编码纪律：形态判定（根兼应用 / apps+packages）、根级安装、workspace:* 依赖方向、source/built 包选型、Gate 按包圈范围 |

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
