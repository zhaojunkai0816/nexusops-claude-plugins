# 前端标准共享段（React / Vue / 纯静态）

> harness:project-scaffold 前端 standards 的共享部分：带 OpenAPI 后端的契约接线与 prettier 格式基线。栈差异见 [react.md](react.md) / [vue.md](vue.md) / [vanilla.md](vanilla.md)。

## 契约生成接线

带 OpenAPI 后端的全栈项目必配；纯前端跳过。

- 仓库根 `openapi.json` 快照是前后端契约唯一交付真相（快照导出与门接线查 [java.md](java.md)）；本包只接消费端。
- devDependencies 加 `openapi-typescript`（^7），scripts 加两条（scripts 工作目录在包根，快照在仓库根，包更深时相对路径跟着调）：

```json
"openapi:gen": "openapi-typescript ../openapi.json -o src/api/schema.gen.ts",
"openapi:check": "mkdir -p node_modules/.cache && openapi-typescript ../openapi.json -o node_modules/.cache/schema.check.ts && diff src/api/schema.gen.ts node_modules/.cache/schema.check.ts"
```

- 生成物落顶层共享层 `src/api/schema.gen.ts`（入库，diff 可评审）；项目检查薄入口（Gate2）加契约过期门步骤跑 `openapi:check`。
- 消费纪律（域 `api.ts` type alias 自生成物、禁手写接口镜像、禁逐字段 mapper）查对应栈 `coding-style` 的「就近 API」节。

## 格式基线

照抄即用，全仓唯一一份，子目录不另立：

```js
// prettier.config.mjs
/** @type {import('prettier').Config} */
export default {
  // 单行宽度：80 下换行过碎，100 兼顾可读性与 diff 噪声
  printWidth: 100,
  // 缩进 2 空格，JS/TS 生态一致
  tabWidth: 2,
  // 行尾不写分号，全仓统一，避免两种风格混用
  semi: false,
  // 字符串单引号
  singleQuote: true,
  // 多行结构尾逗号，增删末项只动一行
  trailingComma: 'all',
  // 单参数箭头函数也带括号，后续加参数 / 类型标注不改结构
  arrowParens: 'always',
  // 统一 LF，跨平台协作不产生整文件 diff
  endOfLine: 'lf',
  // Tailwind 类名按官方插件统一排序
  plugins: ['prettier-plugin-tailwindcss'],
};
```
