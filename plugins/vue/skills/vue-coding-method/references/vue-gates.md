# Vue 前端验证门禁（Gate 参考）

> vue-coding-method 的 Gate reference：前端编码每批改完**跑什么、什么算过**。每条给命令形态 + 通过标准。

> 方法论（Gate0-4 是什么、怎么判）见 `ainmm:ainmm-norms` 的 `references/verification-gates.md`；本文件只给该栈的完整命令形态 + 前端可视化验证。**项目特化**（真实命令、构建框架、UI 库）由 `ainmm:initialize` 填实到项目 `.claude/rules/verification-gates.md`——**该文件存在则读、缺失则跳过**（按本文件通用命令形态执行，不凭记忆臆造、不擅自新建项目 rules），本文件不绑具体项目。

> 关联：编码方法论（views/ 页面目录 / 组合式 API / 状态管理 / 就近 API）见 SKILL 正文；踩坑见 [vue-pitfalls.md](vue-pitfalls.md)。

## Gate 1 — 类型 + lint

最低门槛：类型正确 + 代码规范。前端把类型检查和 lint 分开跑。

| 目标 | 命令（按项目实际包管理器/模块路径替换） | 通过标准 |
| --- | --- | --- |
| 类型检查 | `pnpm type-check`（内部应为 `vue-tsc --noEmit`，或 `npm`/`yarn`，按项目实际） | vue-tsc 零错（tsc 不解析 .vue，必须 vue-tsc） |
| lint | `pnpm lint`（或 `npx eslint .`，按项目实际） | eslint 零错（`lint:fix` 自动修） |

## Gate 2 — 架构 / 约束

views/ 页面目录与顶层共享分层合规、样式/API 放置合规、可交互元素 `data-testid` 锚点合规（缺失即补，强制标准）、不违反踩坑清单（[vue-pitfalls.md](vue-pitfalls.md)）。

| 手段 | 用法 | 关注 |
| --- | --- | --- |
| **code-review-graph** `detect_changes` | 改完后跑，看风险打分 + 受影响组件/流 | 组件边界是否越权、状态管理是否合理 |
| 分层边界机器门（`eslint-plugin-boundaries` + `import/no-cycle`，落了基线的项目） | 随 Gate1 `pnpm lint` 一并跑（配置见 `vue:vue-standards` 的 lint-baseline 边界基线节），无新增命令 | `views/` 域间互引、共享层反向引 `views/`、参数 >4、循环依赖零命中 |
| 组织自检 | 对照 SKILL 正文（views/ 页面目录 / 就近 API / 状态管理） | 目录组织、API 放置、状态提升位置 |
| 踩坑对照 | 逐条核对 [vue-pitfalls.md](vue-pitfalls.md) | 响应性丢失、v-for key、watch 深浅、Snowflake 禁 `Number()`、EP 定制走 css vars |

## 前端可视化验证（交互确认）

需要前端 `dev` 起 + 后端在跑。**起服务的编排**（单/多服务器启停 + 端口就绪等待）用 `autotest:playwright-ui-autotest` 的 `scripts/with_server.py`（先 `--help` 当黑盒用）；验证时先等 `networkidle` 再查 DOM。**优先用浏览器工具走真实交互**（项目内 `/playwright-cli`、Playwright MCP / chrome-devtools MCP，按项目实际可用工具），确认：

- 主题切换无样式塌陷（若项目多主题/暗色——EP 项目重点看 `--el-*` 变量链是否跟随）
- 表格宽屏填满不滚、窄屏横滚且首末列固定（按项目表格组件实际）
- 状态展示「点+字+色」三件套，不只靠颜色
- 路由切换后无残留定时器副作用（控制台无卸载后告警）

### 页面查看工具分工（别混用）

| 工具 | 是什么 | 何时用 |
| --- | --- | --- |
| **CLI 驱动浏览器**（如 `/playwright-cli`） | 项目内 skill，终端 CLI 连续操作（open/snapshot/click/type/eval/console/requests） | **日常页面查看 / 交互探查 / 抓 state·cookie·控制台·网络** —— 默认首选 |
| **Playwright MCP**（`.mcp.json` `playwright`） | MCP 工具调用式单次交互（`browser_*`） | 工具调用形式（workflow/subagent 里）、单次截图/快照 |
| **独立 Playwright 测试仓**（持久化 UI 回归） | 独立 repo 存**长期跑**的 UI 回归用例（四层映射 + storageState） | 写要沉淀成回归用例的、跨重跑的 |

> 一句话：**临时看页面用 CLI、工具调用式单次用 MCP、要沉淀成回归用例进独立测试仓**。三者不互斥，按场景选；别用测试仓做一次性查看，也别开 CLI 去跑要持久化的回归。项目实际工具集：`.claude/rules/verification-gates.md` 存在则读、缺失则跳过。

## Gate 3 — 单元测试（受影响优先）

**作用域默认只跑受影响集**（改动对应测试 + 被改符号的调用方测试），全量须有触发条件（交付基线/公共契约/影响面不可判/CI）；无触发条件的全量不算 Gate3 证据。

| 目标 | 命令（按项目实际包管理器替换） | 通过标准 |
| --- | --- | --- |
| 相关测试（每批默认） | `pnpm exec vitest related --run <改动文件...>` | 受影响测试全绿 |
| 指定测试文件 | `pnpm exec vitest run <测试文件...>` | 指定测试全绿 |
| 返工收敛 | `pnpm exec vitest run <失败测试文件>` | 失败 + 受影响用例全绿 |
| 前端全量（例外） | `pnpm test:run` / `pnpm exec vitest run` | 全绿；证据须写全量触发条件 |

> `pnpm build` / `npm run build` **不是 Gate3 内环命令**：它属于交付基线/部署前/CI，一次交付跑一次；内环类型检查用 `vue-tsc --noEmit`（Gate1）。
> `vitest run --changed` 只跑改动过的测试文件，不覆盖被改动代码影响的测试文件，不能替代 `vitest related`。

## 注释门（交付前自查）

人工对照（无命令），本批新增/改动代码逐项过：

| 检查项 | 通过标准 |
| --- | --- |
| 导出函数 / composable | 有 JSDoc（`@param`/`@returns`）；`eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制 |
| 组件 props / emits | 每项一行说明，组件头一段职责说明 |
| 非直觉机制（单飞/去重/竞态/幂等/防御兜底/时序依赖） | 该处有「为什么」注释 |
| 需求追踪号 | 非显然业务规则 / 交互约束有「内容 + 完整 ID」尾注；无裸 `AC5` / `§4.1` / 过程语言 |
| 复述代码的零价值注释 | 无（`// 设置 loading` 这类删掉） |

> 三层粒度与必覆盖对象全表见 `vue:vue-standards` 第七节（硬基线，不随项目漂移）；风格样例（有无分节注释等）Grep 项目现状。

## 前端默认最小验证集

- 纯前端改动：Gate1（`type-check` + `lint`，只查改动面）→ Gate2（`detect_changes` + 组织自检）→ Gate3（受影响单测）→ 注释门自检 → 涉及交互/样式则补可视化验证
- 全量单测 / `pnpm build` 属交付基线或 CI，不在每批/每次返工跑
- 任一 Gate 红即返工当前批，不进下一批（分批编码纪律见 SKILL 正文）
