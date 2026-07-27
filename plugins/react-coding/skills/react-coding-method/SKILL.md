---
name: react-coding-method
description: React 前端编码方法论：feature-based 组织、复杂交互组件实现、状态管理、就近 API、分批编码 + Gate1-2 验证、踩坑返工流程。当前端编码需要方法论指引时使用；规则细节（目录/样式/注释/表格）读项目本地 .claude/rules/react-*.md。
---

# react-coding-method —— React 前端编码方法论

本 skill 只给**方法论与流程**，规则细节（目录组织/样式/注释/表格/设计价值观）读项目本地 `.claude/rules/react-*.md`，不在此复制。

## 一、feature-based 组织

按业务 feature 而非技术类型组织代码：`pages/<feature>/` + `components/<Component>/`，feature 内自含其页面、组件、API、类型。

## 二、复杂交互组件

- **表单**：受控/非受控选择、校验时机、提交防重复
- **表格**：若项目有表格方法论规则（定两头撑中间设底线兜滚动），按之实现列宽与固定列
- **弹窗抽屉**：打开/关闭状态、数据回填、未保存离开二次确认
- **状态流转**：状态机思维，覆盖所有 AC 场景

## 三、状态管理

按项目实际选方案（Umi model / hooks / context），工作空间/项目切换等跨页状态提升，页面内状态就近。

## 四、就近 API

- 页面/组件专属 API 就近放置（`api.ts` + `types.ts`）
- 跨域复用才提升到公共 `services/`
- 不一开始就放公共，避免过早抽象

## 五、分批编码 + Gate

每批改完跑 Gate：

1. **Gate1**：类型检查 + lint（项目对应命令，如 `pnpm type-check` + `pnpm lint`）
2. **Gate2**：若项目有 code-review-graph MCP，`detect_changes` 风险打分；否则人工审 diff

任一 Gate 红即返工。

## 六、踩坑返工

对照 `.claude/rules/known-bad-patterns.md` 前端 section 逐条避坑：
- 禁原生色阶/硬编码 hex/rgb、`style={{color:'#'}}`
- `@reference` 相对路径（非 `@/` 别名）
- scoped CSS 类名/变量项目前缀全拼（非缩写）
- 动态类名用 `cn()`（`twMerge`）
- antd 组件定制走 `classNames`/`styles`（非 `.ant-xxx` 暴力覆盖、非 `!important`）
- Snowflake ID 禁 `Number()`
- 暗色靠 antd 算法，不写死 `dark:`

命中即记、即修。

## 七、提交规范

遵循项目 `CLAUDE.md`（若有）：中文 conventional-commits、禁 AI 署名、子仓库 `git -C`、前端 JSDoc 见 `react-comment.md`。

## 何时读规则文件

本 skill 只给流程。具体规范查 reference + 项目本地 rules：

- **API 放置/设计价值观**（通用）：查本 skill 的 `references/react-api-placement.md` / `react-design-values.md`（纯通用，跨项目适用）。
- **目录组织/样式/注释/表格**（项目专属）：读项目本地 `.claude/rules/react-code-organization.md` / `react-tailwind.md` / `react-comment.md` / `react-table-layout.md`（若有，先确认存在再读，缺失跳过不凭记忆——目录结构/主题/构建工具/表格组件各项目不同）。

不凭记忆，以规则原文为准。
