---
name: web-performance-testing
description: 前端性能量化验证：Lighthouse CI 指标门（LCP/CLS/TBT/性能分）、bundle 体积门、Core Web Vitals 实验室与真实用户数据分工、React Profiler / Vue DevTools 运行时取证、大列表与交互卡顿定位。当用户要「前端性能测试、Lighthouse CI、Core Web Vitals、首屏优化验证、LCP 超标、包体积门禁、bundle 分析、React Profiler、Vue DevTools 性能、列表卡顿定位」时使用。不要用于：前端编码层性能优化怎么写（查 vue:vue-performance / vercel-react-best-practices:react-best-practices）、接口/服务压测（查 performance:performance-testing）、浏览器底层调试与内存快照（查 chrome-devtools-mcp）、后端性能。
user-invocable: false
---

# web-performance-testing —— 前端性能怎么量化验证

本 skill 管前端性能的**取证与门禁**：加载指标、运行时渲染、包体积。编码层怎么写才快归各栈性能 coding skill。

## 一、指标与阈值

| 指标 | 好 | 需改进 | 差 | 说明 |
| --- | --- | --- | --- | --- |
| LCP | ≤ 2.5s | 2.5–4s | > 4s | 最大内容绘制，首屏核心 |
| INP | ≤ 200ms | 200–500ms | > 500ms | 交互响应 |
| CLS | ≤ 0.1 | 0.1–0.25 | > 0.25 | 布局偏移 |
| TBT | ≤ 200ms | 200–600ms | > 600ms | 主线程阻塞，实验室替代 INP |
| JS Bundle（gzip） | < 200KB | 200–500KB | > 500KB | 主包体积 |

阈值优先来自 spec/需求；没有时用上表基线，不自行放宽。

## 二、Lighthouse CI 指标门

```json
{
  "ci": {
    "collect": { "numberOfRuns": 3, "url": ["http://localhost:3000/"] },
    "assert": {
      "assertions": {
        "categories:performance": ["error", { "minScore": 0.9 }],
        "largest-contentful-paint": ["error", { "maxNumericValue": 2500 }],
        "cumulative-layout-shift": ["error", { "maxNumericValue": 0.1 }],
        "total-blocking-time": ["error", { "maxNumericValue": 300 }]
      }
    }
  }
}
```

- 跑 3 次取中位数，单次波动不据此判红。
- 固定设备模拟与网络档位（移动端 4G 常用），环境变了数字不可比。
- 实验室数据用于门禁（可复现）；真实用户指标（RUM）用于发现门禁没覆盖的场景，两者不互相替代。
- 接入 CI：`npx @lhci/cli autorun`，断言失败退出码非 0。

## 三、bundle 体积门

- 构建后看产物体积：Vite `build --report`、webpack-bundle-analyzer、或 `size-limit` 配阈值。
- 门加在 CI 构建步骤，体积超阈值直接失败；不做「先合再优化」。
- 看增量而非总量：本次 diff 引入的依赖是否值这个体积，整包引入改按需引入。

## 四、运行时取证

### React

- **React Profiler**（DevTools）：录制交互，看哪些组件重渲染、每次渲染耗时、为什么渲染（props/state/context 变化）。
- 高频交互（输入/滚动/拖拽）单独录；只看总时长会漏掉「单个组件每次渲染都重算」的问题。
- 怀疑无谓重渲染时，用 `why-did-you-render` 定位 props/context 引用变化来源（仅开发环境启用）。

### Vue

- **Vue DevTools Performance**：录制渲染/更新，看组件渲染耗时与更新次数。
- 大列表用虚拟滚动前后对比同一交互的渲染耗时；`ref` 深层响应式追踪大对象时，对比 `shallowRef`/`markRaw` 的开销差异。
- 浏览器 Performance 面板看主线程长任务（> 50ms）与布局抖动。

### 内存与泄漏

- Chrome DevTools Memory 堆快照对比（操作前后各一次，看分离 DOM/监听器是否持续增长）。
- 长时间停留页面（列表滚动/弹窗反复开关）后看内存是否回落。
- 更底层的浏览器取证（Performance 面板、堆快照、LCP 拆解）查 `chrome-devtools-mcp`。

## 五、判过与产物

- 有目标：上表指标与 bundle 阈值全部达标。
- 无目标：先跑一次建立基线，后续不比基线退化 > 10%。
- 结果必须带：构建版本、设备/网络模拟、页面 URL、运行次数；缺一项不可比。
- 报告落 `.claude/specs/<specId>/performance/`（过程产物）；长期基线（Lighthouse JSON / bundle 体积记录）进项目 `performance/baselines/`。
- 工具不可用或页面起不来 → 如实标「未做前端性能验证 + 原因」，不拿本地单次截图冒充门禁结果。

## 红线

- **禁**单次 Lighthouse 结果当门禁结论（至少 3 次取中位数）。
- **禁**不同设备/网络档位/构建版本之间直接比较。
- **禁**只看总分不看指标项——性能分 90 但 LCP 4s 仍是不合格。
- **禁**把 bundle 总量当唯一依据，必须看本次改动引入的增量。
