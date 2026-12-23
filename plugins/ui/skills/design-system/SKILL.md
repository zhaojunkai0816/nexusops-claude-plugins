---
name: design-system
description: "前端设计系统标准：设计令牌单一真相（根 design-tokens.json）、生成物漂移门、设计红线 eslint。当用户要「设计令牌、design tokens、主题变量、令牌漂移、设计红线、eslint 设计规则、DESIGN.md 与代码不一致、前端设计系统接入」时使用。"
user-invocable: false
---

# design-system —— 前端设计系统标准

## 接入设计令牌（四步）

1. 在项目根建 `design-tokens.json`，作为令牌唯一真相源。
   - 名称用 kebab-case 语义名（`primary` / `on-primary` / `canvas`），不用色值名（如 `blue-500`）。
   - 主题切换只换 JSON 值再重新生成，语义名让组件引用保持不动。
   - 按 colors / typography / rounded / spacing / layout / density / components 分层。
   - `layout` 放页面级宽度与容器（`page-max` / `form` / `reading` / `detail`）。
   - `density` 放产品密度（表行 / 表头 / 单元格 / 控件高度）。
   - 组件用 `{colors.primary}` 这类跨键引用基础令牌，不重复写裸值。
   - `DESIGN.md` 只留视觉母题 / 方向 / preset 锚 / 版式骨架决策，不复制令牌值。
   - 预设卡（`ui-style-presets`）与参考板只作视觉值来源：选定值一律写进 `design-tokens.json`，由本 skill 生成消费产物，不把令牌值写进 `DESIGN.md`。
   - 版式骨架写页面宽度、列表形态、页头形态与密度档位；数值落 `layout` / `density` 组。
   - 结构与必填键在决策点读 [references/design-tokens.md](references/design-tokens.md)。
2. 拷脚本到项目 `scripts/design-tokens.mjs`。
   - 源：`${CLAUDE_PLUGIN_ROOT}/skills/design-system/scripts/design-tokens.mjs`。
   - 拷进项目后自包含，CI 不依赖插件安装。
   - `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位。
   - 模式：`**/ui/skills/design-system/scripts/design-tokens.mjs`。
3. 在 `package.json` 加两个脚本。
   ```json
   "tokens:generate": "node scripts/design-tokens.mjs generate --tokens design-tokens.json --out src/styles/generated",
   "tokens:check": "node scripts/design-tokens.mjs check --tokens design-tokens.json --out src/styles/generated"
   ```
4. 跑 `node scripts/design-tokens.mjs validate --tokens design-tokens.json`，失败先修 JSON。
   - 再跑 `pnpm tokens:generate`，产出 CSS 主题变量与 TS 常量。
   - 全局 CSS 的手写令牌块换成 import 生成物。
   - 生成物入库，clone 后无需先生成，CI 只跑 check 不写盘。
   - lint 阶段跑 `pnpm tokens:check`，生成物与 JSON 不一致即 exit 1。
   - 改令牌唯一流程：改 JSON → `pnpm tokens:generate` → 跟进受影响组件 → JSON 与生成物一起提交。

## 设计红线进 eslint

设计约束分三类：可 lint / 可测试 / 只能评审。可 lint 的必须落项目 eslint 门（项目特有红线进 `eslint.design-rules.mjs`；shadcn/ui 项目的组件使用规则走 `@shadcn/lint`），只写文档等于没有门。

- 布局拓扑（外层卡、居中限宽、页头行数、行高与控件高）默认归「只能评审」：写进版式骨架，评审用截图与参考板对照，不要硬塞进 ESLint。
- `tokens:check` 只报生成物漂移，不报版式；别把它当版式门。

- 禁组件 / 样式 / `DESIGN.md` 出现令牌裸值。裸值绕过漂移门，主题切换时漏改。
- 禁非选定组件库、禁绕过项目图标层。混用两套库会带来不一致的 props、a11y 与主题行为。
- 禁原生 `confirm/alert/prompt` 与整页跳转。原生交互破坏组件库的焦点管理与路由状态。
- shadcn/ui 项目：组件重塑、任意值、内联样式、未声明 token、未知类等设计系统规则用 `@shadcn/lint`（与 `better-tailwindcss` 分工、原生组件 token 映射、`cn` 边界见 [references/design-lint.md](references/design-lint.md)）；应用侧与组件库侧档位相反，接入片段与渐进升档同读该文件。
- 规则接入 `eslint.config.js`，命中即门禁红。误报改选择器作用域，不用 eslint-disable 绕过。

约束分类表、React flat config / Vue 模板适配片段、门禁接线在决策点读 [references/design-lint.md](references/design-lint.md)。

## 设计资产现状识别（bootstrap）

开始设计任务前先识别项目已有设计资产，缺什么按任务规模决定是否补，不强制：

- 读 `PRODUCT.md`、`DESIGN.md`、`design-tokens.json`、组件库与页面现状，已有就沿用，不重复初始化。
- 缺 `PRODUCT.md`：问 1 到 3 个产品问题后补，不臆造产品定位。
- 缺 `DESIGN.md` 且有既有 UI：新项目或已有好基线时提炼视觉系统入文档；重设计不做提炼，改用现状评审结论 + 参考板。
- 全新项目还没有 UI：跳过文档提炼，直接从设计规格开始。
- 缺视觉锚：选预设卡或视觉方向法；产品内版式的密度与结构按参考板与骨架决策，不继承营销卡 Layout；选定值落 `design-tokens.json`，`DESIGN.md` 记 `preset:` 锚与版式决策。
- 已装 `impeccable` 时可按其 init / document / critique / audit 执行；引擎或技能不可用时按本节继续并如实标注，不阻断任务。

## 存量迁移

- 有 DESIGN.md 令牌 frontmatter、无根 JSON：把令牌值搬进 JSON，DESIGN.md 只留叙述与 `preset:` 锚。
- 搬法读 [references/design-tokens.md](references/design-tokens.md)。
- 已有组件库：不重复造基础组件，令牌与红线对齐现有库。
- 没有设计系统也没有 DESIGN.md 令牌：从现有组件反推。
  - Grep className / 内联样式 / 主题文件，取实际色值与字号。
  - 先落最小 colors + typography，再逐步补全。
- 无主题切换需求：单主题也走 JSON 单一真相，不把值写死在组件里。
- 项目 `scripts/design-tokens.mjs` 已存在：与插件现行版本逐字比对，不同默认覆盖，它是机械件。
- 项目无 `eslint.design-rules.mjs` 时落项目规则。
- 规则形态读 [references/design-lint.md](references/design-lint.md)。
- 规则接入 `eslint.config.js`。
- 存量违规按「改到即迁」处理，不为存量一次性开 eslint-disable。
- prettier 唯一性：同目录同时有 `.prettierrc` 与 `prettier.config.mjs`。
  - `.prettierrc` 优先，Tailwind 插件静默失效，确认后删 `.prettierrc`。
- 存量迁移逐页回归，不一次全量替换。

## 异常与降级

- `validate` 失败：按报错修 JSON 后再生成，不带着非法结构往下走。
- `tokens:check` exit 1：先重跑 `pnpm tokens:generate`。仍红说明有人手改生成物或漏提交 JSON 变更。
- Monorepo：根 JSON 唯一，每个前端各自生成到自己的 `src/styles/generated/`，前端各自跑一次 check。
- 生成物手改会被下次生成覆盖且 check 必红，改令牌只走 JSON。
