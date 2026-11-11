# vue 插件

Vue 前端编码方法论 skill + PostToolUse 红线 lint hook。跨项目通用（Vue 3 组合式 API 基线，规则真相源在本插件 reference，不读项目本地 rules）。

> **技术栈基线：Vue 3.5 + 组合式 API + Pinia 4 + Vite 8 + TypeScript 6。** Vue 2 / options API / Vuex 只做迁移指引（新代码不写、改到即迁）；本插件不为 Vue 2 提供双轨支持。

## 组成

- **skills/**：vue skill 矩阵——`vue-coding-method` 主方法论（+ `vue-pitfalls` / `vue-gates` reference；注释门由项目 `eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制）+ 专项四件套：`vue-standards`（编码规范：SFC 结构/命名/目录骨架/路由组织/ESLint/注释）、`vue-state-management`（Pinia setup store/storeToRefs/$patch/Vuex 存量迁移）、`vue-performance`（v-if vs v-show/computed 拆分/虚拟滚动/懒加载/shallowRef）、`vue-test`（Vitest + @vue/test-utils）。语义类规范（组合式 API 写法、组件拆分、状态选型、目录组织（views/ + 共享层）……）靠 skill。
- **每批性能影响评估（硬约束）**：`vue-coding-method` 的「性能影响评估」节——渲染放大 / 列表与数据规模 / 请求与响应式开销 / 包体积与加载四问必做并留结论；判定为「有」加载 `vue-performance` 逐条对照。量化验证（Lighthouse CI / bundle / Vue DevTools）查 `performance:web-performance-testing`。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.vue` / `.ts` / `.css` 后自动跑机械可查的死规则：B 红线把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒经 `additionalContext` 注入。规则在 `hooks/scripts/lint.py`（Python 引擎 + `RULES` 注册表），依赖 python3/python/py 解析链；**Claude Code 与 ZCode 共用 PostToolUse**（ZCode 侧红线降级 additionalContext，检查结果不丢）。**格式化/通用 lint 归 L2 项目门禁（eslint + prettier + eslint-plugin-jsdoc）；本 hook 只做项目约定与快速投影；Uncle Bob 三件套等度量归 `autotest:quality-metrics`（L3 周期跑）**，分层见 [docs/references/lint-rules.md](../../docs/references/lint-rules.md)。
- **Stop 收尾复查 + 状态与失败模式**：Stop hook（`hooks/scripts/vue-stop-review.py`）轮次结束时对 git 工作区未提交改动（含未跟踪文件）跑同一套引擎——有 B 红线 → `decision: block` 续跑一轮修复（`stop_hook_active` 护栏 + ZCode 连续 3 次续跑上限双防循环，复查器自身失败静默不锁会话）；仅 W → additionalContext。每次 hook 运行原子写状态 `.claude/hook-status/vue-post-lint.json` / `vue-stop-review.json`（文件名含插件与 hook，本机文件建议项目 gitignore，直接查看）。`VUE_LINT_FAILURE_MODE=open|strict`（project.local，默认 open=引擎基础设施异常静默放行；strict 给明确原因后按工具语义拦截；**命中规则的拦截不受此开关影响**）。生成物 `.min.js/.min.css/.map` 不审。

## lint 规则（lint.py 注册表）

| 规则 ID | 码 | 规则 |
| --- | --- | --- |
| vue-snowflake-number | V01 | Snowflake ID 禁 `Number()`/`parseInt()`（19 位超 2^53 丢精度），id 直接当字符串用；`Number(width)` 等非 id 变量不误报 |
| vue-hardcoded-color | V02 | 硬编码色值（**B 红线**）：css 与 .vue（template 内联 + style 段）剥 `/* */` 注释与 `var(--xxx, 兜底)` 后查 hex/rgb，token 定义行（`--foo: #…`）与 `styles/` 目录、.vue `<script>` 段（色板常量）豁免；语义 token 层是项目标准，未建先建 |

规则 ID 全局唯一（`vue-<规则名>`），输出与代码注释都用它；实现见 `hooks/scripts/lint.py` 的 `rule_v*` 函数与 `RULES` 注册表；全量登记见 [docs/references/lint-rules.md](../../docs/references/lint-rules.md)。短码 Vxx 只作插件内索引。

规则分两档：**B 红线**（exit 2 → stderr，Claude 当场修）/ **W 提醒**（additionalContext 注入，Claude 知悉可酌情处理）。判据同 react 插件——**B 用于确定性标准**（token/ID 精度等，缺 token 层就建、存量改到即迁）；**W 只用于检测本身是启发式、B 会必然误报**的规则，不因「项目现状/存量面大」降档。本插件当前规则全部为 B。

> 起步最小集 2 条（react 的 8 条是 nexusops react 项目实战攒出来的，Vue 零实战不预发明规则）；首个 Vue 项目实战暴露痛点后按 react 模式扩充（如 scoped css 前缀、EP 静态方法等候选）。

## 新增规则

在 `hooks/scripts/lint.py` 写 `rule_<name>(path, lines, text)` 函数（docstring 写清：检什么/为什么/怎么修），再到 `RULES` 加一行：

```python
Rule("vue-<规则名>", "V<NN>", "B", (".css",), rule_<name>)
```

同步三处：规则函数、`RULES` 注册表、[docs/references/lint-rules.md](../../docs/references/lint-rules.md) 登记表；加一条 pytest 用例锁误报边界。不需要新增文件，引擎自动发现。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/vue-lint.sh <file.vue|.ts|.css | dir>
```

退出码 0=干净或仅提醒（W）、1=有红线（B）违规；输出 `file:line: [规则 ID] 提示`。目录递归自动跳过 `node_modules/` / `.nuxt/` / `dist/` 等。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——红线（B 档）反馈经 PostToolUse exit 2 送 stderr、提醒（W 档）经 `hookSpecificOutput.additionalContext` 注入，均非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。

## 与其他插件分工

- **react 插件**：React 栈编码方法论 + lint（`.tsx/.ts/.css`）——本插件管 Vue 栈（`.vue/.ts/.css`）；`.ts` 重叠按项目启用哪套插件定，不双装混用。
- **ui-ux-pro-max**：UI/UX 设计知识查询——设计归它，Vue 编码归本插件。
- **antd 插件（对照组）**：ant-design 官方 CLI 收录（离线知识快照，纯 CLI、不注册常驻 MCP）。**Element Plus 无官方对等物（无官方 CLI/MCP，社区 element-plus-mcp 等非官方、LLM 组件生成器性质非知识快照），故不做 EP 独立收录插件**——EP 高频陷阱（按需导入/ElMessage 上下文/暗色 css-vars/value-format/.el- 定制）进 vue-pitfalls 的「Element Plus（项目用 EP 时适用）」节；API 写不准查官方文档站。演进路径：EP 官方日后出 CLI/MCP，按 antd 同模式收录。
