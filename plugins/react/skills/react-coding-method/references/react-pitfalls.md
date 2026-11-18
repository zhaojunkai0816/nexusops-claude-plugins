# React / 前端陷阱清单

> react-coding-method skill 的踩坑 reference：AI 写前端易踩的陷阱（React 19 / antd v6 / Tailwind v4）。每条 `❌ 错误 → ✅ 正确 → 为什么`。
> 通用（去项目特化）：项目专属（特定主题/组件/前缀/约定）不在本文件，agent 运行时 Grep 项目现状按既有模式写。
> 关联：前端编码方法论（pages/ 页面目录 / 复杂交互组件 / 状态管理 / 就近 API / 分批编码 + Gate）见 `react:react-coding-method` SKILL 正文。
> 本文件是跨项目公共陷阱骨架，项目专属陷阱由 `ainmm:initialize` 探索代码库提取填实到项目 `.claude/rules/known-bad-patterns.md`，不在此。

## 组件库

### 禁止手搓基础组件
- ❌ 裸 `<div>` + CSS 拼按钮/输入框/下拉/弹窗/表格/Toast/日期选择
- ✅ 用项目既有组件库；**未确定 → shadcn/ui**（`pnpm dlx shadcn@latest add <component>`，源码落 `src/components/ui/`），库缺组件先用 Radix primitives 组合，仍缺再自研并注释记录理由
- **为什么**：手搓控件缺可访问性、键盘交互、焦点管理与样式一致性，维护成本远高于引入库；组件库只选一套，不与 antd/MUI 混用。

### 禁原生浏览器弹窗
- ❌ `window.confirm('确定删除？')` / `alert()` / `prompt()` ——包括未保存离开的 `beforeunload`/route guard 里用原生 confirm
- ✅ 组件库确认弹窗：shadcn `AlertDialog`（`pnpm dlx shadcn@latest add alert-dialog`）/ antd `Modal.confirm`（经 `<App>` bridge）；确认按钮写具体动作（「删除笔记」非「确定」），破坏性操作配 danger 色，异步操作给按钮 loading + 防重复点击
- **为什么**：原生弹窗不受设计令牌控制（暗色/圆角/字体全脱节），按钮文案与焦点/键盘行为不可定制，是 UI 一致性最显眼的破口；它也不属于「组件库只选一套」的体系内控件。

## 样式 / Tailwind

### 禁原生色阶与硬编码色值
- ❌ `bg-blue-500` / `text-[#fff]` / `style={{ color: '#1677ff' }}` / `.css` 里 `#xxxxxx`
- ✅ 语义 token：`bg-primary` / `text-fg` / `border-line` / `rounded-lg`
- **为什么**：色值必须经 ConfigProvider 扩 antd seed，Tailwind 只负责 `var(--ant-*, 兜底)` 绑定。详见 `react:react-coding-method`。

### 布局尺寸少硬编码 px,优先走 token(WARN 提醒档,不强制)
- ❌ `padding: 12px 16px` / `width: calc(100% - 12px)` / `font-size: 14px`(布局间距/尺寸/字号裸 px)
- ✅ 走 spacing/尺寸 token(Tailwind spacing scale / 项目尺寸变量);token 定义行(`--x-h: 320px`)本身就是 px,合法
- **为什么**:px 合法场景多(1px 边框、box-shadow 偏移、媒体查询),且 token 体系未必有对应值——机械层无法区分合法 px 与硬编码。所以布局 px 是 **WARN 提醒档**(hook 走 `additionalContext` 注入,Claude 知悉可酌情处理),硬编码色值才是 ERROR 拦截档(exit 2 强制修)。规则本:`ts-hardcoded-px-css`(ts 栈跨框架规则,`--stack react` 自动并入;白名单属性法,豁免 1px/0px、`--` 定义行、`styles/`)。

### `@reference` 不能用 `@/` 别名
- ❌ `@reference "@/styles/tailwind.css";`
- ✅ `@reference "../../styles/tailwind.css";`（相对路径）
- **为什么**：`@tailwindcss/postcss` 在 PostCSS 层自己解析路径，不走 webpack/tsconfig 的 `@/` 别名。写了会报 `Can't resolve '@/styles/...'`，dev server 起不来。改 CSS 报旧错先清 webpack 缓存。

### scoped CSS 必须项目命名空间前缀全拼
- ❌ `.nx-table-host { }` / `--dt-body-h: 320px;`（缩写前缀，难检索、易撞名）
- ✅ `.<项目前缀>-table-host { }` / `--<项目前缀>-table-body-h: 320px;`（示例按项目实际前缀全拼，如 `myapp-`）
- **为什么**：产品级命名空间，全拼便于全局检索、避免与 antd/Tailwind 类名相撞。组件角色用单段（`table` 不叠成 `<项目前缀>-table`）。详见 `react:react-coding-method`。

## antd

### 静态方法必须走 `<App>` bridge
- ❌ 直接 `message.success('ok')` / `Modal.confirm({...})`（静态方法）
- ✅ `<App>` 包裹根 + `App.useApp()` 拿 `message`/`modal` 实例
- **为什么**：静态方法注入未分层样式，压过 `@layer antd`，弹窗后铃铛变小不恢复。全项目静态调用已批量转完、`tsc` 零错，别再引入新的静态调用。

### 诊断：首进页面样式错乱（按钮/输入文字变黑）
- 根因：Umi 自动 import 的 `antd/dist/reset.css` **未分层**，压过 `@layer antd`
- 修：确认 reset.css 已被 alias 置空；**先查未分层 reset，再查 state**，别反向

## 数据精度

### Snowflake ID 禁 `Number()`
- ❌ `Number(id)` / `parseInt(id)`（19 位丢精度）
- ✅ id 类型 `string | number`，直接当字符串用
- **为什么**：超 `2^53`，`Number()` 截断成错误值。后端 Long 已 String 序列化，前端直接当字符串。

## 测试

### Vitest + jsdom：hook 测试崩溃「TextEncoder instanceof Uint8Array」
- ❌ `pnpm test:run` 跑 hook 测试（import `@umijs/max` 等经 esbuild 转换的模块）报 `Invariant violation: "new TextEncoder().encode("") instanceof Uint8Array" is incorrectly false`，套件整体挂掉、零用例跑
- ✅ `tests/setup.ts` 用 Node 原生 `TextEncoder`/`TextDecoder` 覆盖 jsdom 注入版：
  ```ts
  import { TextDecoder, TextEncoder } from 'node:util';
  globalThis.TextEncoder = TextEncoder as unknown as typeof globalThis.TextEncoder;
  globalThis.TextDecoder = TextDecoder as unknown as typeof globalThis.TextDecoder;
  ```
- **为什么**：jsdom 29 注入的 `TextEncoder` 返回的 `Uint8Array` 与 jsdom 的 `Uint8Array` 构造器不一致，esbuild 依赖该 invariant 崩溃。纯函数测试不 import 经 esbuild 的模块故不暴露，hook 测试一 import `@umijs/max` 即触发。Node 原生 `util.TextEncoder` 返回全局 `Uint8Array` 实例，invariant 成立。这是 vitest + jsdom 29 + 任何经 esbuild 的模块（umi/webpack 链产物）的通用陷阱，不限于本项目。
