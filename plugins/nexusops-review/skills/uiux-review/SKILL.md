---
name: uiux-review
description: Review frontend code (React/antd/Tailwind) against the project's own .claude/rules/react-*.md. Use when the user asks to review UI/UX, frontend code quality, Tailwind/antd compliance, table layout, or before committing frontend changes. Triggers on phrases like "审查前端", "uiux 审查", "review frontend", "审一下这个页面/组件", "看看样式合不合规".
argument-hint: "[文件或目录路径，缺省则审 git diff 改动]"
allowed-tools: Read, Glob, Grep, Bash, Write
---

# uiux-review —— 前端代码规则审查

对前端代码（`.tsx`/`.ts`/`.css`/`.less`）逐条核对项目本地 `.claude/rules/react-*.md`，输出分级报告。**规则真相源是项目内的规则文件，本 skill 不复制规则内容**——两边项目（nexusops devops / test-ledger）各自的 `.claude/rules/` 是真相源，一套 skill 装两边都生效，规则各自演进不漂移。

## 一、确定审查范围

1. 若用户给了路径（文件或目录），审查该范围。
2. 若未给路径，fallback 到 git diff 改动：
   ```bash
   git diff --name-only --diff-filter=ACMR HEAD 2>/dev/null | grep -E '\.(tsx?|css|less)$' || true
   ```
   无改动则告知用户「无改动，请指定路径或先改代码」并结束。
3. 只审前端文件：`.tsx`/`.ts`/`.css`/`.less`。排除 `.umi*`/`node_modules`/`dist`/生成物（见 react-code-organization §九）。

## 二、定位并读取项目规则文件

规则文件在项目根 `.claude/rules/`。**先确认存在再读**，缺失的跳过（不同项目规则集可能不同）：

- `react-design-values.md` —— 设计价值观（色彩是信号、状态不只靠颜色、等宽数据签名）
- `react-tailwind.md` —— 样式实现（语义 token、`@reference` 相对路径、`nexusops-` 前缀、`@layer`）
- `react-table-layout.md` —— 表格方法论（定两头撑中间设底线兜滚动、grow 列、actionsWidth）
- `react-code-organization.md` —— 目录/命名/import 分组/文件内部组织
- `react-api-placement.md` —— API 就近优先公共提升
- `react-comment.md` —— 注释（解释为什么、禁行尾、JSDoc 多行）

用 Read 工具读存在的那些。**不要**凭记忆审——以项目当前规则文件原文为准（规则会演进）。

## 三、逐条核对（按规则文件顺序，每文件扫）

对审查范围内每个文件，按读到的规则逐条检查。核心核对点（规则文件里有更完整的，以此为准）：

**react-design-values**
- 色彩是否只编码状态/优先级/选中/品牌（非装饰）
- 状态是否「点+字+色」三件套，不只靠颜色
- 机器数据（编码/时间/Snowflake ID/HTTP 码/耗时）是否 `font-mono`

**react-tailwind**
- 是否有原生色阶（`bg-blue-500`/`text-gray-800`）、硬编码 hex/rgb、`style={{color:'#'}}`
- `@reference` 是否相对路径（非 `@/` 别名）
- scoped CSS 类名/变量是否 `nexusops-` 前缀全拼（禁 `nx-`/`nt-` 缩写）
- 动态类名是否用 `cn()`（`twMerge`）
- antd 组件定制是否走 `classNames`/`styles`（非 `.ant-xxx` 暴力覆盖、非 `!important`）
- 是否写死 `dark:bg-gray-900`（暗色应靠 antd 算法）

**react-table-layout**（仅 `.tsx` 含表格列定义时）
- 首列钉左、末列（操作）钉右；操作列宽用 `actionsWidth(...)`
- 主内容列设为 `growDataIndex`；每列有数字 `width` 或常量
- 宽度优先走 `columnWidth.ts` 常量
- grow 列是否误加 `responsive`（grow 列隐藏后无人吸收剩余空间）

**react-code-organization**
- `pages/` 目录 kebab、`components/` 目录 Pascal
- import 五组分组 + 组内字母序 + `import type` 隔离类型
- 组件文件内部顺序：import → docstring → 常量 → 类型 → 子组件 → 主组件 → export
- 大组件（>200 行 / 多 state+effect）是否拆子组件/抽 Hook
- 页面专属 API/类型/常量是否就近放页面目录（非提前提升 `src/services`）

**react-api-placement**
- 单消费者 API 是否放页面/组件 `api.ts`+`types.ts`（非堆 `src/services`）
- 是否预创建「未来可能复用」的公共 service

**react-comment**
- 是否有行尾注释 `code // xxx`
- 文件/函数级是否单行 `/** */`（应多行）
- 注释是否复述代码字面（应解释为什么）
- 裸 `TODO`/`FIXME` 无说明

## 四、输出报告

### 对话输出（分级 markdown）

```
## 前端审查报告：<范围>

审查文件：<n> 个 | 规则文件：react-*.md（已读 m 个）

### ❌ 违反（必须修）
- **<file:line>** 违反 `react-tailwind §1`：`bg-blue-500` 用了原生色阶
  → 改 `bg-primary`（语义 token，绑定 antd 变量）
- ...

### ⚠️ 待确认（建议修）
- **<file:line>** `react-code-organization §五`：组件 >200 行未拆子组件
  → 建议抽 `<XxxSection />` 子组件或 `useXxx` Hook

### ✅ 通过
- react-design-values：状态展示均三件套，机器数据 font-mono ✓
- ...

### 汇总
❌ <a> 项违反 | ⚠️ <b> 项待确认 | ✅ 通过
```

### 落档报告

写到 **项目根** `.claude/review-reports/<时间戳>-uiux-<范围名>.md`（项目内，跟项目走；若 `.claude/review-reports/` 不存在则创建）。时间戳用 `date +%Y%m%d-%H%M%S` 取（一次审查一个文件）。

落档报告内容 = 对话输出的完整版 + 顶部元数据：

```
---
type: uiux-review
timestamp: <时间戳>
scope: <审查范围>
files: <文件列表>
rules: <读到的规则文件>
---

<对话输出的完整报告>
```

落档后在对话里给摘要 + 落档路径，让用户可追溯。

## 五、约束

- **只读**：审查只读代码与规则，不修改被审文件（修是用户的事）。
- **规则缺失处理**：若项目 `.claude/rules/react-*.md` 一个都没有，告知「未找到前端规则文件，本 skill 依赖项目本地规则」并结束——**不凭 skill 自带记忆审**，避免规则漂移。
- **不做主观美学评价**：只对照规则文件可验证的条目，不评「这个配色不好看」。
- **不扫生成物**：`.umi*`/`node_modules`/`dist` 跳过。
