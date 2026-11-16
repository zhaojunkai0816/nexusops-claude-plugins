---
name: react-coding-method
description: React 前端编码通用方法论：目录组织（pages/ 页面 + 顶层共享）、复杂交互组件实现、状态管理、就近 API、分批编码 + Gate1-3 验证（含注释门）、踩坑返工流程。当用户要「写 React 组件、组织前端代码目录、pages 目录、表单/表格/弹窗交互组件、状态管理、API 放哪、前端分批编码、前端 Gate、React 踩坑」，或提到 React 编码、前端方法论、组件拆分、就近原则、组件可测试性（data-testid）时使用。本 skill 只给框架级方法论；样式体系（Tailwind/CSS Modules/styled-components）、UI 组件库（antd/MUI/shadcn）、构建框架（Umi/Next.js/Vite）、表格组件、设计 token 等项目特化技术选型由 agent 运行时 Grep 项目现状按既有模式写，不假设项目用某套。 不要用于：组件组合模式（查 vercel-composition-patterns:composition-patterns）、性能优化（查 vercel-react-best-practices:react-best-practices）、UI/UX 设计与设计知识（查 ui-ux-pro-max）、样式/组件库/构建框架选型（agent Grep 项目现状，不假设）。
user-invocable: false
paths:
  - "**/*.tsx"
  - "**/*.jsx"
  - "**/*.ts"
  - "**/*.js"
---

# react-coding-method —— React 前端编码方法论

本 skill 只给**框架级通用方法论**。项目特化的技术选型（UI 组件库、样式方案、构建框架、表格组件、设计 token、主题策略）各项目不同——agent 运行时 Grep 项目现有代码确认既有模式，按项目现状写，不假设项目用某套，不读项目本地 rules 文件。

## 一、目录组织（pages/ 页面 + 顶层共享）

页面统一放 `pages/`，跨页面共享的代码放顶层基础设施目录。一个业务域一个页面目录，域内专属的组件/API/类型/hook 就近放。

```
src/
├── api/ · components/ · hooks/ · layouts/ · router/ · stores/ · styles/ · types/ · utils/   # 顶层共享层
└── pages/
    └── order/
        ├── OrderList.tsx
        ├── components/       # 仅本域页面使用的组件
        ├── api.ts            # 仅本域使用的请求
        ├── hooks.ts          # 仅本域使用的逻辑
        └── types.ts          # 仅本域使用的类型
```

- 判定口诀：**只有本业务域用 → 留 `pages/<domain>/` 内；≥2 个业务域共用 → 提顶层共享目录。** 复用是事后确认的，不预判「以后可能复用」而提前放公共。
- 目录结构、命名约定按项目既有模式（Grep 项目 `src/` 现状）；Umi `src/pages/`、Next `app/`、Nuxt `pages/` 等文件路由框架沿用其路由目录，域名目录就地组织，不另建并行体系。

## 二、复杂交互组件

- **组件库先选型**：项目已定 antd / MUI / shadcn/ui 等按既有；**未确定 → shadcn/ui**。**禁止手搓基础控件**（按钮/输入框/下拉/弹窗/表格/Toast/日期选择），库缺组件先用 Radix primitives 组合，仍缺再自研并在注释记录理由；组件库只选一套，不混用。
- **表单**：受控/非受控选择、校验时机（提交时 vs 实时）、提交防重复（loading 态禁用按钮）。组件库的表单 API（如 antd Form / react-hook-form）按项目既有用法。
- **表格**：列宽/固定列/横滚的取舍按项目表格组件（若有）既有模式——Grep 项目现有列表页怎么写列宽、固定列，照办。不假设项目用某表格库。
- **弹窗/抽屉**：打开/关闭状态、数据回填、未保存离开二次确认。**二次确认/破坏性操作/离开拦截一律用组件库 Dialog/AlertDialog**（shadcn `AlertDialog`；antd `Modal.confirm` 经 `<App>` bridge）；**禁 `window.confirm/alert/prompt`**——原生弹窗不可主题化、与设计系统割裂，且按钮文案不可定制。
- **可测试性锚点（data-testid，强制标准）**：业务组件的**可交互元素一律加 `data-testid`**（按钮、表单控件、表格行、弹窗及其操作按钮、链接、自定义交互控件），命名 `<域>-<元素>`（如 `order-list-row` / `order-submit-btn`），项目已有约定则跟随——UI 自动化经 `getByTestId` 依赖它做稳定定位，缺锚点测试只能退化用脆弱选择器。**存量缺失即债**：改到哪个组件就补全哪个（改到即迁），新增代码不留缺失。组件库吞 testid 的透传坑见 `autotest:playwright-ui-autotest` §一。
- **状态流转**：状态机思维，覆盖所有 AC 场景（每个状态 + 允许的转移）。

## 三、状态管理

按项目实际选方案（Grep 项目既有用法）：跨页状态提升到全局（store/context/model），页面内状态就近。不硬塞某套状态管理库。

- 判定口诀：**这个状态谁用？只本页 → 就近；跨页 → 提升。** 状态就近优先，提升是例外。

## 四、就近 API（colocation）

页面/组件专属 API 就近放置（与它的唯一消费者放一起），跨域复用才提升到公共 `services/`。

- 1 个消费者 → 放对应目录；≥2 个 → 提公共。
- 不一开始就放公共，避免过早抽象（复用是事后确认的）。
- 具体目录/文件名（`api.ts`+`types.ts` 还是单文件）按项目既有约定。

## 五、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着：

1. **Gate1**：类型检查 + lint（项目对应命令，如 `pnpm type-check` + `pnpm lint`，只查改动面）
2. **Gate2**：若项目有 code-review-graph MCP，`detect_changes` 风险打分；否则人工审 diff
3. **Gate3 单测**：只跑受影响集（`vitest related --run <改动文件>` 或指定测试文件），全绿才算过；全量只在交付基线/公共契约/影响面不可判时跑。命令形态见 [`references/react-gates.md`](references/react-gates.md)，内环不跑 `pnpm build`
4. **注释门（交付前自查）**：导出函数/hook/组件 props+emits 有 JSDoc（`eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制，评审只查语义）；非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）有「为什么」注释；无复述代码的零价值注释；需求追踪号用「内容 + 完整 ID」尾注（禁裸 `AC5` / `§4.1` / 过程语言）
5. **性能影响评估（每批必做，不可跳过）**：见本节末。

任一 Gate 红即返工当前批——攒着改到最后一起验证，定位成本指数级上升。

### 性能影响评估（每批必做）

性能不是「页面卡了才管」的可选项。每批改动都必须回答四问并留结论，不允许「没想过」：

1. **重渲染放大**：这次改动会不会让高频交互（输入/滚动/拖拽/hover）触发整棵子树重渲染？props/context value 是否每次渲染都换新引用？
2. **列表与数据规模**：渲染的列表会到千条级吗？有无一次拉全量、缺分页、缺虚拟滚动、后端返回字段全量落地？
3. **请求瀑布**：有无父子组件串行取数、循环内请求、可并行却 await 串行、重复请求未去重/缓存？
4. **包体积**：是否引入大依赖/整包引入组件库/未按需引入/未路由懒加载？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 加载 `vercel-react-best-practices:react-best-practices` 按影响分级逐条对照；若未装，按通用性能方法处理并如实标注。
- 批内无法定论 → 列入待确认点，交付时给出验证方式（Lighthouse CI / bundle / React Profiler 见 `performance:web-performance-testing`），不得默认无影响。
- **评估必做 ≠ 微优化必做**：判定不是热点的，不撒 `useMemo`/`memo`（无度量支撑的微优化徒增复杂度）；但「不做」是评估后的结论，不是跳过评估的理由。

> 完整命令形态、可视化验证（页面查看工具分工）见 [`references/react-gates.md`](references/react-gates.md)。若项目存在 `.claude/rules/verification-gates.md`（ainmm:initialize 填实）则以其中真实命令为准；**缺失则跳过**，按 react-gates.md 的通用命令形态执行，不凭记忆臆造。

## 六、踩坑返工（通用 React 陷阱）

编码中即时对照通用 React 陷阱，命中即记、即修：

- **Snowflake ID 禁 `Number()`**：后端 Long 雪花 id 超 JS `Number.MAX_SAFE_INTEGER`（2^53），前端 `Number()` 截断后 id 不匹配——用 string 接收/比较。
- **key 稳定唯一**：列表 `map` 渲染用稳定 id 做 key，禁用数组 index（顺序变 / 增删时 React 复用错乱）。
- **useEffect 依赖完整**：依赖数组列全用到的响应式值；漏依赖致闭包读到旧值。Effect 里读 state/props 多半该改用事件处理函数或把逻辑挪对地方。
- **派生状态别复制进 state**：能从 props/state 算出来的值不另存 state（`useState` 存派生值会脱同步）——直接算或在 useMemo 算。
- **条件渲染别返回 undefined**：`{cond && <Comp/>}` 的 `cond` 是 `0`/`''` 会渲染 falsy 值，用 `cond ? <Comp/> : null` 或 `!!cond &&`。
- **事件处理函数稳定**：传给子组件的回调用 useCallback 或模块级定义，禁每次渲染新建（致子组件无谓重渲染 / useEffect 依赖抖动）。
- **样式不硬编码（硬标准）**：颜色/间距一律走语义 token（`src/styles/tokens.css` 等）或组件库变量，禁原生色阶/任意值色/裸 `style={{color:'#xxx'}}`（项目主题/暗色切换失效）。**语义 token 层是项目标准**：新项目先建 token 层再写组件（`project:new` 前端形态含此项），存量项目改到即迁；具体 token 文件位置按项目现状（Grep 确认）。

> 项目特化的样式反模式（如某组件库的 `.ant-xxx` 暴力覆盖、`!important`、scoped CSS 前缀）由 agent 运行时 Grep 项目现有样式规范/代码现状确认；本 skill 只讲框架级通用的。更细的栈级陷阱（Tailwind/antd/reset.css/数据精度/Vitest+jsdom 等）见 [`references/react-pitfalls.md`](references/react-pitfalls.md)。

## 七、提交规范

遵循项目 `AGENTS.md`/`CLAUDE.md`（若有）：commit message 中文 + conventional-commits、禁 AI 署名 trailer、子仓库操作 `git -C <repo>`；提交前确认本批已过 Gate3 受影响单测 + 注释门。

## 规则来源（项目特化靠 agent Grep 现状）

本 skill 给框架级通用方法论。项目特化的规范由 agent 运行时 Grep 项目现有代码确认既有模式，按现状写：

- **样式体系**（Tailwind / CSS Modules / styled-components / 原生 CSS）、**UI 组件库**（antd / MUI / shadcn / 自研）、**主题/暗色**、**设计 token**：Grep 项目 `src/` 现有样式写法、`ConfigProvider`/主题配置、token 定义。
- **表格组件**及列宽/固定列模式：Grep 项目现有列表页。
- **构建框架**目录约定（Umi / Next.js / Vite）：Grep 项目 `src/` 目录结构 + 路由配置。
- **注释规范**：注释门三项是硬基线，不随项目漂移；JSDoc 风格样例（有无分节注释等）Grep 项目现有用法；**测试文件同适用**：用例名 / 注释带完整需求 ID（禁裸 `AC5` / `§4.1` / 过程语言）。
- **API 放置/类型组织**：Grep 项目现有 `api.ts`/`services/` 组织。

公共插件不假设项目用某套技术选型；项目特化是项目自己的事，agent 运行时看代码现状落地，不是 skill 的事。
