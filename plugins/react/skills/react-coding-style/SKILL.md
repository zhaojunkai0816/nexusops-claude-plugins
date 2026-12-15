---
name: react-coding-style
description: "React 前端编码方法论。当用户写或改 React / Next.js 组件、拆组件、组织 pages/ 目录、写 hooks 与状态流转、做表单/表格/弹窗交互、补 data-testid 或分批跑前端 Gate 时加载；提到 React 19、shadcn/ui、antd 时也加载。"
user-invocable: false
paths:
  - "**/*.tsx"
  - "**/*.jsx"
  - "**/*.ts"
  - "**/*.js"
---

# React 前端编码方法论

开工先按项目现状确认组件库、样式方案、构建框架、表格组件和设计 token，用 Grep 读 `src/` 与 `package.json` 定，不假设项目用某一套。

## 目录组织

页面统一放在 `pages/`，跨页面共享的代码放顶层基础设施目录；一个业务域对应一个页面目录，域内专属的组件、API、类型和 hook 就近放。

```text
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

- 只有本业务域用到的代码留在 `pages/<domain>/` 内；两个以上业务域共用才提到顶层共享目录。
- 复用在事后确认，不因为「以后可能复用」就提前放进公共层。
- 依赖方向单向：页面域只能引用本域和顶层共享。顶层共享禁引用 `pages/`，页面域之间也不互相 import，需要共享就提升到顶层。
- 分层方向（页面域到顶层共享）和参数上限（参数超过 4 个收拢成参数对象）由 `eslint-plugin-boundaries` 和 `import/no-cycle` 在类型检查加 lint 阶段强制；lint 配置按项目现状落地，本 skill 只写判据，不复制配置。
- 目录结构和命名跟随项目既有模式，用 Grep 读 `src/` 现状决定。
- 项目用文件路由（Umi `src/pages/`、Next `app/`、Nuxt `pages/`）时，页面放进框架的路由目录，域名目录就地组织，不另建一套并行的 `pages/`。
- 项目是 pnpm workspace（根有 `pnpm-workspace.yaml`）时，先加载 `web:web-workspace` 按其裁定处理安装、依赖方向和 Gate 圈范围，包内部目录仍按本节。

## 复杂交互组件

- 表单的受控与非受控、校验时机（提交时还是实时）和提交防重复（提交中禁用按钮）按项目组件库的既有用法写。
- 表格的列宽、固定列和横向滚动照项目现有列表页的写法，不假设项目用某个表格库。
- 弹窗和抽屉要覆盖打开与关闭、数据回填，以及未保存时离开的二次确认。
- 二次确认、破坏性操作和离开拦截用组件库的 Dialog 或 AlertDialog：shadcn 用 `AlertDialog`，antd 用 `Modal.confirm`（经 `<App>` bridge）。
- 可交互元素一律加 `data-testid`，范围包括按钮、表单控件、表格行、弹窗及其操作按钮、链接和自定义交互控件。命名用 `<域>-<元素>`，例如 `order-list-row`、`order-submit-btn`；项目已有约定则跟随项目。
- UI 自动化依赖 `getByTestId` 靠它稳定定位，缺锚点就只能退回脆弱选择器。
- 存量组件缺 `data-testid` 即视为债，改到哪个补哪个，新增代码不留缺失。
- 组件库吞掉 `data-testid` 时，按 `autotest:pytest-autotest` 的「选器优先级」处理。
- 交互涉及多个状态时按状态机思维设计，覆盖所有 AC 场景：每个状态，以及状态之间允许的转移。

## 状态管理

按项目既有方案选状态管理库，不硬塞某一套。状态就近放在用到它的组件里，跨页共享才提升到全局（store、context 或 model）。

## 就近 API

页面或组件专属的 API 和它的唯一消费者放在一起。只有一个消费者时放对应目录，两个以上复用再提到公共 `services/`。具体的目录与文件划分（`api.ts` 加 `types.ts` 还是单文件）按项目既有约定。

项目接入 OpenAPI 契约生成（仓库根 `openapi.json` 快照生成 `src/api/schema.gen.ts`）时，接口类型 alias 从生成物起友好名，禁手写接口镜像，禁逐字段 mapper：字段结构一致就直接用生成物类型，只有真实形状分叉（单位换算、枚举转文案、分页结构、null 三态）才在域内转换。没有生成接线的项目不适用这条。

## 分批编码与 Gate

每批改完跑一遍 Gate，绿了再进下一批，不攒到最后；任一 Gate 红了就当场返工当前批。

1. 类型检查和 lint（如 `pnpm type-check` 加 `pnpm lint`），只查改动面。
2. 风险打分：项目接了 code-review-graph MCP 时用 `detect_changes` 对变更打风险分，否则人工审 diff。
3. 受影响单测：只跑受影响集（`vitest related --run <改动文件>` 或指定测试文件），全绿才算过。全量单测只在交付基线、公共契约或影响面不可判断时跑，内环不跑 `pnpm build`。
4. 注释门，交付前自查：
   - 导出的函数、hook、组件、类有 JSDoc 与描述（`eslint-plugin-jsdoc` 在 lint 里强制存在性）。
   - 语义写一处：props / emits 的说明放类型定义的字段注释，函数 JSDoc 不再逐项 `@param`；其他参数标签按需写，描述只写签名看不出的边界。
   - 单飞、去重、竞态、幂等、防御兜底、时序依赖这类非直觉机制，加注释写明原因。
   - 不复述代码的零价值注释；模块头与组件函数首句不重复同一句。
   - 需求追踪号写成「规则内容加完整 ID」的尾注，禁裸 `AC5`、`§4.1` 和过程语言，测试用例名同样适用。
5. 做性能影响评估（见下）。

### 性能影响评估（每批必做）

每批改动回答下面四个问题并留下结论，不允许「没想过」：

1. 重渲染放大：改动会不会让高频交互（输入、滚动、拖拽、hover）触发整棵子树重渲染；props 和 context value 是否每次渲染都换新引用。
2. 列表与数据规模：列表会不会到千条级；有没有一次拉全量、缺分页、缺虚拟滚动、后端字段全量落地。
3. 请求瀑布：有没有父子组件串行取数、循环内请求、本可并行却 await 串行、重复请求未去重或缓存。
4. 包体积：有没有引入大依赖、整包引入组件库、未按需引入、未做路由懒加载。

结论写成下面三态之一并放进本批输出：`性能影响：无（理由）`、`有（已按 X 处理）`、`待确认（原因加待测点）`。

- 判定为「有」时，加载 `vercel-react-best-practices:react-best-practices` 按影响分级逐条对照；未安装时按通用性能方法处理并在输出里标注。
- 批内无法定论的，列入待确认点并给出验证方式，不默认无影响。
- 验证工具（Lighthouse CI、bundle 分析、React Profiler）加载 `web:web-performance-testing`。
- 评估必做不等于微优化必做：判定不是热点的，不要撒 `useMemo` 或 `memo`。「不做」是评估后的结论，不是跳过评估的理由。

> 项目真实的 Gate 命令以项目 rules 为准。缺失时按通用命令形态（类型检查、lint、受影响单测）执行，不凭记忆臆造。涉及交互或样式的改动，补一次渲染后的可视化验证。
