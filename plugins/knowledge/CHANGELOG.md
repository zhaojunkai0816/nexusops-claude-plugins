# Changelog

`knowledge` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.3.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.3.0 - 2026-11-28

### 新增

- 产物模板独立成 cp 源 + docs 索引自动刷新——debt/adr/memory 模板抽 references、knowledge 增 PostToolUse hook 写入即刷索引、commit-gate 加 docs index --check 兜底

## 1.2.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 5 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、复述收束、机制解释收割 RATIONALE 12 节

## 1.2.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.2.0 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.1.0 - 2026-11-27

### 新增

- 知识库删 data-model，需求流内容归 product-design，补 audit 入口

### 文档

- 描述补充 audit 入口与职责边界

## 1.0.0 - 2026-11-27

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest
