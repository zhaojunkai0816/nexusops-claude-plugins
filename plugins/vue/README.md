# vue 插件

Vue 前端编码方法论 skill + PostToolUse 红线 lint hook。跨项目通用（Vue 3 组合式 API 基线，规则真相源在本插件 reference，不读项目本地 rules）。

> **技术栈基线：Vue 3.5 + 组合式 API + Pinia 4 + Vite 8 + TypeScript 6。** Vue 2 / options API / Vuex 只做迁移指引（新代码不写、改到即迁）；本插件不为 Vue 2 提供双轨支持。

## 组成

- **skills/**：vue skill 矩阵——
  - `vue-coding-method`：主方法论（+ `vue-pitfalls` / `vue-gates` reference；注释门由项目 `eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制）。
  - `vue-standards`：编码规范（SFC 结构/命名/目录骨架/路由组织/ESLint/注释），含 lint-baseline 边界基线（`eslint-plugin-boundaries` + `import/no-cycle` + `max-params` 机械强制依赖方向与参数上限）。
  - `vue-state-management`：Pinia setup store/storeToRefs/$patch/Vuex 存量迁移。
  - `vue-performance`：v-if vs v-show/computed 拆分/虚拟滚动/懒加载/shallowRef。
  - `vue-test`：Vitest + @vue/test-utils。
- 语义类规范（组合式 API 写法、组件拆分、状态选型、目录组织 views/ + 共享层……）靠 skill。
- **每批性能影响评估（硬约束）**：`vue-coding-method` 的「性能影响评估」节——渲染放大 / 列表与数据规模 / 请求与响应式开销 / 包体积与加载四问必做并留结论；判定为「有」加载 `vue-performance` 逐条对照。量化验证（Lighthouse CI / bundle / Vue DevTools）查 `web:web-performance-testing`。
- **Stop 收尾复查 + 状态与失败模式**：Stop hook（`hooks/scripts/vue-stop-review.sh`）轮次结束时对 git 工作区未提交改动（含未跟踪文件）跑同一套引擎——有 ERROR 拦截 → `decision: block` 续跑一轮修复（`stop_hook_active` 护栏 + ZCode 连续 3 次续跑上限双防循环，复查器自身失败静默不锁会话）；仅 WARN 不拦（W 已由 PostToolUse 对改动文件报过，Stop 不重复，工作区长期 dirty 也不刷屏）
- **SessionStart 健康探测 + 测试伴随提醒**：会话启动探测 nexusops-rules CLI / Node 是否就绪（缺失经 additionalContext 一次性提示，门禁不假绿）；PostToolUse 改实现文件而本会话未动测试时提醒补测（W、会话内一次、非阻塞）。

## 来源

- 分层方向机器门与参数上限基线的实践参考：阿里技术《[AI 写代码越来越快，谁来守住章法？](https://mp.weixin.qq.com/s/jwPPuBWg6J9mu89rBXAXrQ)》（2026-11-17，源自 Uncle Bob 直播及其开源工具族）。

## lint 规则（实现在 nexusops-rules CLI）

vue 栈当前无专属规则；跨框架通用规则（雪花 ID / CSS 硬编码色值 / 内联 style / 硬编码 px，ts 栈 4 条）在独立 CLI 仓的 `ts` 栈，`--stack vue` 时自动并入：`nexusops-rules list --stack vue` / `explain <规则ID>`；
台账见 CLI 仓 [`docs/rules/ts/`](https://codeup.aliyun.com/nexusops/ai/nexusops-rules-cli/tree/dev/docs/rules/ts)。
手动全量：`nexusops-rules lint --stack vue <路径>`。

## 手动全量扫描

```bash
nexusops-rules lint --stack vue <file.vue|.ts|.css | dir>
```

退出码 0=干净或仅提醒（WARN）、1=有红线（ERROR）违规；输出 `file:line: [规则 ID] 提示`。目录递归自动跳过 `node_modules/` / `.nuxt/` / `dist/` 等。gitignored 文件默认仍在枚举面内（构建产物留在工作区时单栈跑会拉进噪声）；加 `--respect-gitignore`（CLI ≥ 1.2.0）按 `.gitignore` 过滤。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——红线（ERROR 档）反馈经 PostToolUse exit 2 送 stderr、提醒（WARN 档）经 `hookSpecificOutput.additionalContext` 注入，均非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。

## 与其他插件分工

- **react 插件**：React 栈编码方法论 + lint（`.tsx/.ts/.css`）——本插件管 Vue 栈（`.vue/.ts/.css`）；`.ts` 重叠按项目启用哪套插件定，不双装混用。
- **ui-ux-pro-max**：UI/UX 设计知识查询——设计归它，Vue 编码归本插件。
- **antd 插件（对照组）**：ant-design 官方 CLI 收录（离线知识快照，纯 CLI、不注册常驻 MCP）。**Element Plus 无官方对等物（无官方 CLI/MCP，社区 element-plus-mcp 等非官方、LLM 组件生成器性质非知识快照），故不做 EP 独立收录插件**——EP 高频陷阱（按需导入/ElMessage 上下文/暗色 css-vars/value-format/.el- 定制）进 vue-pitfalls 的「Element Plus（项目用 EP 时适用）」节；API 写不准查官方文档站。演进路径：EP 官方日后出 CLI/MCP，按 antd 同模式收录。
