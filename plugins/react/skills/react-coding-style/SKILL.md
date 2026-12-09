---
name: react-coding-style
description: "本 skill 用于 React 前端编码：写 React 组件、改 hooks 与状态流转、拆分组件、组织 pages/ 目录、表单/表格/弹窗交互、分批编码跑前端 Gate、补 data-testid 锚点。当用户要写或改 React 组件、调整组件结构或状态管理时使用。"
user-invocable: false
paths:
  - "**/*.tsx"
  - "**/*.jsx"
  - "**/*.ts"
  - "**/*.js"
---

# React 前端编码方法论

## 一、组件库判定（编码前先定）

组件库、样式方案、构建框架、表格组件、设计 token 按项目现状 Grep 确认，不假设某套。按序判定，定了再写代码：

1. 组件库：项目已定 antd / MUI / shadcn/ui 等 → 按既有，只选一套，不混用。
2. 项目未定 → shadcn/ui。
3. 基础控件（按钮/输入框/下拉/弹窗/表格/Toast/日期选择）库内有就用，禁手搓。
4. 库缺组件 → 先用 Radix primitives 组合，仍缺再自研并在注释记录理由。

## 二、目录组织

页面统一放 `pages/`，跨页面共享代码放顶层基础设施目录。一个业务域一个页面目录，域内专属组件/API/类型/hook 就近放。

- 项目是 pnpm workspace（根有 `pnpm-workspace.yaml`）→ 先加载 `web:web-workspace` 按其裁定执行（安装 / 依赖方向 / Gate 圈范围），包内部目录仍按本节。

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

- 只有本业务域用 → 留 `pages/<domain>/` 内。
- ≥2 个业务域共用 → 提顶层共享目录。
- 复用事后确认，不预判「以后可能复用」提前放公共。
- 依赖方向单向：页面域只引本域 + 顶层共享。
- 顶层共享禁引 `pages/`。页面域之间不互相 import，需要共享提升到顶层。
- 分层方向由 `eslint-plugin-boundaries` + `import/no-cycle` 在 Gate1 `pnpm lint` 强制。
- 落分层边界 + 参数上限的 lint 基线时必读 [`react-lint-baseline`](references/react-lint-baseline.md)。
- 只写组件、不动 lint 配置时跳过该 reference。
- 目录结构、命名按项目既有模式（Grep `src/` 现状）。
- 文件路由框架沿用其路由目录：Umi `src/pages/`、Next `app/`、Nuxt `pages/`，域名目录就地组织，不另建并行体系。

## 三、复杂交互组件

- 表单：受控/非受控、校验时机（提交时 vs 实时）、提交防重复（loading 态禁用按钮）按组件库既有用法。
- 表格：列宽/固定列/横滚照项目现有列表页写法，不假设某表格库。
- 弹窗/抽屉：覆盖打开/关闭、数据回填、未保存离开二次确认。
- 二次确认/破坏性操作/离开拦截用组件库 Dialog/AlertDialog。
- shadcn 用 `AlertDialog`，antd 用 `Modal.confirm`（经 `<App>` bridge）。
- 禁 `window.confirm/alert/prompt`（不可主题化、与设计系统割裂、按钮文案不可定制）。
- 可交互元素一律加 `data-testid`：按钮、表单控件、表格行、弹窗及其操作按钮、链接、自定义交互控件。
- 命名 `<域>-<元素>`（如 `order-list-row` / `order-submit-btn`），项目已有约定则跟随。
- UI 自动化经 `getByTestId` 依赖它稳定定位，缺锚点只能用脆弱选择器。
- 存量缺失即债：改到哪个组件补全哪个，新增代码不留缺失。
- 组件库吞 testid 的透传坑见 `autotest:pytest-autotest` 的「选器优先级」节。
- 状态流转：状态机思维，覆盖所有 AC 场景（每个状态 + 允许的转移）。

## 四、状态管理

按项目既有用法选方案，不硬塞某套状态管理库。

- 页面内状态就近，提升到全局是例外。
- 跨页状态提升到全局（store/context/model）。

## 五、就近 API

- 页面/组件专属 API 与唯一消费者就近放。
- 1 个消费者放对应目录，≥2 个提公共 `services/`。
- 不一开始就放公共，复用事后确认。
- 具体目录/文件名（`api.ts`+`types.ts` 还是单文件）按项目既有约定。
- 项目接入契约生成（仓库根 `openapi.json` 快照 → `src/api/schema.gen.ts`）时，接口类型 alias 自生成物起友好名，禁手写接口镜像、禁逐字段 mapper：字段同构直接用生成物类型；仅真实形状分叉（单位换算 / 枚举转文案 / 分页结构 / null 三态）在域内转换。无生成接线的项目不适用。

## 六、分批编码 + Gate

每批改完跑 Gate，绿了再下一批，不攒着。任一 Gate 红即返工当前批。

1. Gate1 类型检查 + lint（`pnpm type-check` + `pnpm lint` 等，只查改动面）。
2. Gate2 项目有 code-review-graph MCP 时 `detect_changes` 风险打分。否则人工审 diff。
3. Gate3 单测只跑受影响集（`vitest related --run <改动文件>` 或指定测试文件），全绿才算过。全量只在交付基线/公共契约/影响面不可判时跑，内环不跑 `pnpm build`。
4. 注释门（交付前自查）：
   - 导出函数/hook/组件 props+emits 有 JSDoc（`eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 强制）。
   - 非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖）加原因注释。
   - 无复述代码的零价值注释。
   - 需求追踪号用「内容 + 完整 ID」尾注，禁裸 `AC5` / `§4.1` / 过程语言，测试用例名同适用。
5. 性能影响评估（每批必做）。

### 性能影响评估（每批必做）

每批改动回答四问并留结论，不允许「没想过」：

1. 重渲染放大：改动会不会让高频交互（输入/滚动/拖拽/hover）触发整棵子树重渲染。props/context value 是否每次渲染换新引用。
2. 列表与数据规模：列表会到千条级吗。有无一次拉全量、缺分页、缺虚拟滚动、后端字段全量落地。
3. 请求瀑布：有无父子组件串行取数、循环内请求、可并行却 await 串行、重复请求未去重/缓存。
4. 包体积：是否引入大依赖/整包引入组件库/未按需引入/未路由懒加载。

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 加载 `vercel-react-best-practices:react-best-practices` 按影响分级对照。
- 未装则按通用性能方法处理并标注。
- 批内无法定论 → 列入待确认点，不默认无影响。
- 验证方式：Lighthouse CI / bundle / React Profiler 见 `web:web-performance-testing`。
- 评估必做不等于微优化必做：判定不是热点的，不撒 `useMemo`/`memo`。不做是评估后的结论，不是跳过评估的理由。

> 项目真实 Gate 命令以项目 rules 为准。缺失按 `ainmm:harness-init` 门禁底稿的通用命令形态执行，不凭记忆臆造。涉及交互/样式的改动补可视化验证（分工见该底稿「前端可视化验证」节）。

## 七、踩坑返工

命中即记、即修。

- Snowflake ID 禁 `Number()`：后端 Long 雪花 id 超 JS `Number.MAX_SAFE_INTEGER`（2^53）。
- `Number()` 截断后 id 不匹配，用 string 接收/比较。
- 样式不硬编码：颜色/间距走语义 token（`src/styles/tokens.css` 等）或组件库变量。
- 禁原生色阶/任意值色/裸 `style={{color:'#xxx'}}`（主题/暗色切换失效）。
- 语义 token 层是项目标准：新项目先建 token 层再写组件（`/ainmm:project-new` 前端形态含此项）。
- 存量项目改到即迁，token 文件位置按项目现状。

## 八、提交规范

遵循项目 `AGENTS.md` / `CLAUDE.md`（若有）。commit message 中文 + conventional-commits，子仓库操作 `git -C <repo>`。提交前确认本批已过 Gate3 受影响单测 + 注释门。
