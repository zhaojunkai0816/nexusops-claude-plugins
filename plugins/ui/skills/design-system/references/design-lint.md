# 设计红线 lint 基线

> 设计规格里的硬约束分三类：可 lint / 可测试 / 只能评审。可 lint 的必须落成项目 eslint error；只写进 `DESIGN.md` 或 `known-bad-patterns.md` 等于没有门。
> 规则是项目级资产（绑定该项目选定的组件库、图标层、设计语言），不进团队通用规则集；通用技术红线仍归 `nexusops-plugins`。

## 可 lint 的设计红线

| 约束 | 规则形态 |
| --- | --- |
| 禁用非选定组件库（如 antd） | `no-restricted-imports` |
| 图标只走项目图标层 | `no-restricted-imports` |
| 禁 Tailwind 原生色阶 / 任意值色 | `no-restricted-syntax`（JSX className） |
| 禁令牌外 hex / rgb 字面量 | `no-restricted-syntax`（Literal / TemplateElement） |
| 禁原生 `confirm/alert/prompt` | `no-restricted-syntax`（CallExpression） |
| 禁整页跳转（`window.location.*`） | `no-restricted-syntax`（Assignment / CallExpression） |
| 项目设计语言（圆角控件 / 发丝边框等） | `no-restricted-syntax` 类名白黑名单 |

## React flat config 片段

项目根新建 `eslint.design-rules.mjs`，只导出规则数组（照抄即用，按项目组件库 / 图标层改文案与路径）：

```js
// eslint.design-rules.mjs —— 项目设计红线（由项目维护）。
// 只导出规则数组，不导出拼好的 config 块：flat config 里同一文件命中多个块时，
// 后写块会整条覆盖先写块的 no-restricted-syntax / no-restricted-imports；
// 设计红线必须与架构红线在同一个配置块里合并声明（骨架 eslint.config.js 已按此接线）。
const NATIVE_PALETTE =
  'Literal[value=/(?:^|\\s)(?:(?:[a-z-]+|\\[[^\\]]+\\]):)*(?:bg|text|border|ring|outline|fill|stroke|from|via|to)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-(?:50|100|200|300|400|500|600|700|800|900|950)(?:\\s|$)/]'
const ARBITRARY_COLOR =
  'Literal[value=/(?:^|\\s)(?:(?:[a-z-]+|\\[[^\\]]+\\]):)*(?:bg|text|border|ring|outline|fill|stroke)-\\[[^\\]]*(?:#|rgba?\\(|hsla?\\(|oklch\\()/]'
const HEX_LITERAL = 'Literal[value=/#[0-9a-fA-F]{3,8}\\b/]'
const TEMPLATE_HEX = 'TemplateElement[value.raw=/#[0-9a-fA-F]{3,8}\\b/]'

/** 页面层导入红线：禁非选定组件库与直引图标库。 */
export const DESIGN_IMPORT_PATTERNS = [
  {
    group: ['antd', 'antd/*'],
    message: '项目组件库为 shadcn/ui；基础控件走 src/components/ui，不引 antd。',
  },
  {
    group: ['lucide-react', 'lucide-react/*'],
    message: '图标统一走项目图标层（src/components/icons），不直接引图标库。',
  },
]

/** 页面层设计红线语法规则（颜色 + 原生弹窗 + 整页跳转）。 */
export const DESIGN_SYNTAX_RULES = [
  { selector: NATIVE_PALETTE, message: '禁 Tailwind 原生色阶；用语义 token 类（bg-primary / text-ink）。' },
  { selector: ARBITRARY_COLOR, message: '禁任意值颜色；用语义 token 类。' },
  { selector: HEX_LITERAL, message: '禁硬编码色值；用生成的 designTokens 或语义 class。' },
  { selector: TEMPLATE_HEX, message: '禁硬编码色值；用生成的 designTokens 或语义 class。' },
  { selector: "CallExpression[callee.name='confirm']", message: '禁原生 confirm；用组件库 AlertDialog。' },
  { selector: "CallExpression[callee.name='alert']", message: '禁原生 alert；用组件库 Dialog / Toast。' },
  { selector: "CallExpression[callee.name='prompt']", message: '禁原生 prompt；用组件库 Dialog + 表单。' },
  {
    selector: "CallExpression[callee.object.name='window'][callee.property.name='confirm']",
    message: '禁原生 confirm；用组件库 AlertDialog。',
  },
  {
    selector: "AssignmentExpression[left.object.name='window'][left.property.name='location']",
    message: '禁整页跳转；用路由导航（router.push / <Link>）。',
  },
  {
    selector:
      "AssignmentExpression[left.object.object.name='window'][left.object.property.name='location'][left.property.name='href']",
    message: '禁整页跳转；用路由导航（router.push / <Link>）。',
  },
  {
    selector:
      "CallExpression[callee.object.object.name='window'][callee.object.property.name='location'][callee.property.name='assign']",
    message: '禁整页跳转；用路由导航（router.push / <Link>）。',
  },
  {
    selector:
      "CallExpression[callee.object.object.name='window'][callee.object.property.name='location'][callee.property.name='replace']",
    message: '禁整页跳转；用路由导航（router.push / <Link>）。',
  },
]
```

在 `eslint.config.js` 里与架构红线合并进同一块（骨架 `eslint.config.js` 已按此接线）：

```js
import { DESIGN_IMPORT_PATTERNS, DESIGN_SYNTAX_RULES } from './eslint.design-rules.mjs'

{
  files: ['src/**/*.{ts,tsx}'],
  ignores: ['src/styles/generated/**', 'src/components/ui/**', 'src/**/*.test.{ts,tsx}'],
  rules: {
    'no-restricted-imports': [
      'error',
      { patterns: [...DESIGN_IMPORT_PATTERNS /* , 架构红线 patterns */] },
    ],
    'no-restricted-syntax': [
      'error',
      ...DESIGN_SYNTAX_RULES,
      // ...架构红线 selectors
    ],
  },
}
```

- `ignores` 必须排除 `src/styles/generated/**`（生成物允许含裸值）、测试文件（快照 / 固定值）与 UI 基础组件层。
- flat config 同规则「后写覆盖先写」：设计红线与架构红线都命中 `no-restricted-syntax` / `no-restricted-imports` 时必须在同一配置块合并数组，分块声明会让先写的那组静默失效。
- 组件库不是 antd 的项目删掉 antd 规则，换成实际禁用的库。
- 图标层路径按项目实际改。
- 规则命中即门禁红。
- 禁以 eslint-disable 局部绕过设计红线，误报改选择器作用域。

## Vue / 纯前端适配

- 同一组约束在 Vue 模板里走 `eslint-plugin-vue` 的模板 AST，选择器形态不同。
- 至少先落 `no-restricted-imports` 与 `<script>` 层规则。
- 纯前端（vanilla）无 JSX，落 `no-restricted-imports` + `Literal[value=/#[0-9a-fA-F]{3,8}\\b/]`（JS）与样式文件检查。
- 模板内联样式 / 类名的规则按框架 AST 重写，不照抄 React 选择器。

## 项目设计语言规则（B 类）

视觉语言如果可判（圆角控件、整页跳转、发丝边框、单一强调色），用类名白黑名单落规则：

```js
{
  selector: "Literal[value=/(?:^|\\s)rounded-(?:lg|xl|2xl|3xl)(?:\\s|$)/]",
  message: '控件圆角只用 rounded-md / rounded-sm；大圆角仅限容器。',
}
```

这类规则因项目而异，写在 `eslint.design-rules.mjs` 并注释设计依据。不进团队通用规则集。

## 门禁接线

- `pnpm lint` 已包含本配置。
- `--max-warnings=0` 可选，设计红线一律 error，不设 warn。
- pre-commit / CI 与 `nexusops-plugins lint` 并行跑：前者管项目设计红线，后者管跨项目技术红线。
- 新增设计约束时同步加规则。
- 规则与设计规格不一致时先改规格再改规则。

## 红线

- 禁设计红线只写文档不落 eslint，文档不是门。
- 禁把项目设计规则加进 `nexusops-plugins` 通用规则集，它绑定单个项目的选型。
- 禁手改生成的令牌文件。
- 禁在设计规则里放行整个文件（用 ignores 精确圈生成物 / 测试）。
