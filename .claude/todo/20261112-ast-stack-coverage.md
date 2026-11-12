# nexusops-rules CLI：AST 技术栈覆盖缺口

> 2026-11-12 记录，未动代码。盘点对象：`nexusops-rules-cli` 仓当前 AST 能力面。
> 规则实现与台账归 CLI 仓（`src/rules/`、`docs/rules/`、`docs/architecture/rule-engine.md`）；本文件只留本仓侧待办与边界。

## 一、现状盘点

- AST 运行时：web-tree-sitter（WASM），见 CLI 仓 `docs/decisions/adr-20261111-ast-runtime-web-tree-sitter.md`。
- 可用语法：**仅 `java` / `python`**（`src/ast/parser.ts` 的 `KNOWN_LANGUAGES`；构建期 `scripts/copy-grammars.mjs` 只拷这两个 wasm）。
- 规则总量 72 条，声明 `ast:` 的 **14 条**：java 8 + pytest 6。
- 其余规则走「遮罩文本 + 正则」；AST 不可用时所有 AST 规则自动回退正则（双路设计，现行为正确）。

| 栈 | 规则数 | AST 规则 | 语法可加载 | 说明 |
| --- | --- | --- | --- | --- |
| java | 24 | 8 | 是 | J06、J11、J15、J16、J18、J19、J20、J25；其余 16 条正则 |
| pytest | 15 | 6 | 是（python） | P01/P02/P03、P08、P11、P13 |
| react | 8 | 0 | 否 | 全部 `maskTs` / `stripCssComments` 正则 |
| vue | 2 | 0 | 否 | 全部正则 |
| ts | 0 | — | 否 | 空栈（注册入口占位） |
| node | 0 | — | 否 | 空栈（注册入口占位） |
| python | 0 | — | 是 | 空栈——语法已打包但无规则 |
| commit / project / version | 23 | — | — | 非源码规则，不需要 AST |

## 二、缺口清单（按 ROI 排序）

1. **TS/TSX 语法缺失**——react 8 条全在正则层。JSX 结构、import 来源、组件调用等跨行/嵌套判定正则天然误报漏报；ts 栈同时没有语法基建。候选：tree-sitter-typescript + tree-sitter-tsx，或换 ts-morph（带类型）。
2. **Vue SFC 语法缺失**——只能剥注释逐行看 `<template>/<script>/<style>`，模板绑定、指令、作用域判不了。候选：tree-sitter-vue 或 `@vue/compiler-sfc`。
3. **Python 后端栈零规则**——tree-sitter-python 已随包分发，但只服务 pytest 栈；python 栈（FastAPI 分层 / 依赖注入 / Pydantic 用法）无任何规则。
4. **Java AST 覆盖不完整（8/24）**——J01–J05、J08、J09、J10、J12、J13、J14、J17、J21–J24 仍正则；其中 J22 MyBatis `${}`（括号配平文本扫描）、J09/J10 注释门、J12/J13 命名类收益最大。
5. **非源码文件类型无 AST**——MyBatis Mapper XML、Flyway SQL、YAML/JSON 配置、shell 全文本扫描；标签归属、SQL 拼接、迁移顺序类规则只能做投影。
6. **无语义层（符号表 / 类型解析 / 跨文件）**——tree-sitter 只给语法树。跨文件调用、组件使用、接口契约漂移这类规则当前 AST 做不到，属能力边界。

## 三、接入一处语法语言的最小改动面

> **2026-11-12 完成**：已接 `typescript` + `tsx` 两语法（rules-cli 提交 40af7b1，v0.19.0）——四点清单执行 + parser 3 用例（含 tsx/typescript 区分性断言）+ rule-engine.md/AGENTS.md 同步 + ADR 体积论据状态注记；依赖零变更（tree-sitter-wasms 0.1.13 已含目标 wasm）；包体积 +4.53 MiB 已披露于 CHANGELOG。缺口 #2 vue（tree-sitter-vue 在 wasms 包内可用）、#3 python 栈规则、#4 java AST 扩面为后续独立批（含 react 规则 AST 化批），路由记 CLI 仓 decisions.md 20261112 组「延后项」。

新增语言按 CLI 仓 `docs/architecture/rule-engine.md`「扩展点」同步四处：

- [x] `src/types.ts` 的 `AstLanguage` 联合类型加语言（+`typescript`/`tsx`）。
- [x] `src/ast/parser.ts` 的 `KNOWN_LANGUAGES` 加语言。
- [x] `scripts/copy-grammars.mjs` 拷贝列表加 wasm。
- [x] `package.json` 对应 grammar 依赖（**确认模式**：tree-sitter-wasms 0.1.13 已含，零依赖变更）。

规则侧纪律不变：

- [x] AST 规则必须保留正则 fallback 双路（只少进不退）——复核维持，本批未动规则。
- [x] 每条规则「命中 + 豁免/边界」成对用例，AST 规则补 fallback 路径用例——复核维持。
- [x] 规则四处同步——复核维持（本批零规则变更，manifest/台账未动）。

## 四、明确不在本 CLI 做

- 跨文件语义分析（调用链、影响面、类型归属）——归 code-review-graph 图谱 / ts-morph 类带类型解析器，不进规则 CLI。
- 格式化 / 通用 lint（eslint、prettier、ruff、stylelint）——L2 项目原生门禁已覆盖，不重复进 hook。
- 长时测量（crapper / mutator / dryer、Lighthouse、k6）——归 `autotest:quality-metrics` 与项目 Gate。