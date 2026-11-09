# vue 插件

Vue 前端编码方法论 skill + PostToolUse 红线 lint hook。跨项目通用（Vue 3 组合式 API 基线，规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：vue skill 矩阵——`vue-coding-method` 主方法论（+ `vue-pitfalls` / `vue-gates` reference；注释门由项目 `eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制）+ 专项四件套：`vue-standards`（编码规范：SFC 结构/命名/目录骨架/路由组织/ESLint/注释）、`vue-state-management`（Pinia setup store/storeToRefs/$patch/Vuex 存量）、`vue-performance`（v-if vs v-show/computed 拆分/虚拟滚动/懒加载/shallowRef）、`vue-test`（Vitest + @vue/test-utils）。语义类规范（组合式 API 写法、组件拆分、状态选型、目录组织（views/ + 共享层）……）靠 skill。
- **每批性能影响评估（硬约束）**：`vue-coding-method` 的「性能影响评估」节——渲染放大 / 列表与数据规模 / 请求与响应式开销 / 包体积与加载四问必做并留结论；判定为「有」加载 `vue-performance` 逐条对照。量化验证（Lighthouse CI / bundle / Vue DevTools）查 `performance:web-performance-testing`。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.vue` / `.ts` / `.css` 后自动跑机械可查的死规则，按档分流：B 红线违规把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒违规经 `additionalContext` 注入（Claude 知悉，不强制修）。依赖 python3/python/py 任一在 PATH（解释器解析链，跨平台；Windows 需 Git for Windows 供 Git Bash），全缺静默跳过。

## lint 规则（rules/ 一规则一文件）

| 码 | 规则 |
| --- | --- |
| V01 | Snowflake ID 禁 `Number()`/`parseInt()`（19 位超 2^53 丢精度），id 直接当字符串用；`Number(width)` 等非 id 变量不误报 |
| V02 | 硬编码色值（**W 提醒档**）：css 与 .vue（template 内联 + style 段）剥 `/* */` 注释与 `var(--xxx, 兜底)` 后查 hex/rgb，token 定义行（`--foo: #…`）与 `styles/` 目录、.vue `<script>` 段（色板常量）豁免 |

规则分两档：**B 红线**（exit 2 → stderr，Claude 当场修）/ **W 提醒**（additionalContext 注入，Claude 知悉可酌情处理）。判据同 react 插件——误报面大、依赖项目现状（token 层是否建立）的规则用 W；确定性高的才用 B。

> 起步最小集 2 条（react 的 8 条是 nexusops react 项目实战攒出来的，Vue 零实战不预发明规则）；首个 Vue 项目实战暴露痛点后按 react 模式扩充（如 scoped css 前缀、EP 静态方法等候选）。

## 新增规则

往 `hooks/scripts/rules/` 丢一个脚本，文件名建议 `<规则码>-<slug>.sh`（`_` 前缀不参与发现），遵循契约：

- 入参：待检文件路径
- 输出：命中行 `<行号>\t<规则码>\t<提示>\t<档位>`（第 4 列档位 `B`=红线 / `W`=提醒，缺省 B；无命中无输出）
- 恒 `exit 0`
- awk 内**禁用户函数**（macOS bwk awk 用户函数进拼接表达式会 SIGSEGV 静默失效，见仓库 memory）

总入口 `vue-lint.sh` 自动发现并聚合，零改动。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/vue-lint.sh <file.vue|.ts|.css | dir>
```

退出码 0=干净或仅提醒（W）、1=有红线（B）违规；输出 `file:line: [Vxx] 提示`。目录递归自动跳过 `node_modules/` / `.nuxt/` / `dist/` 等。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——红线（B 档）反馈经 PostToolUse exit 2 送 stderr、提醒（W 档）经 `hookSpecificOutput.additionalContext` 注入，均非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。

## 与其他插件分工

- **react 插件**：React 栈编码方法论 + lint（`.tsx/.ts/.css`）——本插件管 Vue 栈（`.vue/.ts/.css`）；`.ts` 重叠按项目启用哪套插件定，不双装混用。
- **ui-ux-pro-max**：UI/UX 设计知识查询——设计归它，Vue 编码归本插件。
- **antd 插件（对照组）**：ant-design 官方 CLI 收录（离线知识快照 + 官方 MCP）。**Element Plus 无官方对等物（无官方 CLI/MCP，社区 element-plus-mcp 等非官方、LLM 组件生成器性质非知识快照），故不做 EP 独立收录插件**——EP 高频陷阱（按需导入/ElMessage 上下文/暗色 css-vars/value-format/.el- 定制）进 vue-pitfalls 的「Element Plus（项目用 EP 时适用）」节；API 写不准查官方文档站。演进路径：EP 官方日后出 CLI/MCP，按 antd 同模式收录。
