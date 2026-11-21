# Changelog

`a11y` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 未发布

### 变更
- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.0.3 - 2026-11-18

### 文档
- 全量正文治理，524 处可读性 ERROR 清零

## 1.0.2 - 2026-11-05

### 新增
- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- marketplace/plugin.json 描述精简为一句话说明

## 1.0.1 - 2026-10-20

### 变更
- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 新增
- 收录 chrome-devtools-mcp 官方 MCP 插件（1.9.0）；立「引用优先自家收录版」规范 + agile-dev 裸名引用修复

### 变更
- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.1 - 2026-10-16

### 新增
- accessibility-specialist 并入 uiux-reviewer 双模式（0.14.0）；立「skill 引用方向单向」硬规范（a11y 0.1.1 / incident 0.1.2）

## 0.1.0 - 2026-10-15

### 修复
- 修正 hooks-and-reporting 跨 skill 链接层级

### 变更
- a11y-audit-method 从 agile-dev 提取为独立插件
