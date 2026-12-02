# Changelog

`multica` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.2.2 - 2026-12-02

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- 按写作风格报告落地编排资产化与祈使句改写

## 0.2.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 0.2.0 - 2026-11-28

### 修复

- 上下文窗口内置模型映射，默认按 1M 推断

### 变更

- feat(agile-dev,refactor,security,rules)!: 编排协议收口到 skill、学习事件末节去重；审查员更名 spec-compliance-reviewer

## 0.1.2 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- 会话自交接归位与硬门强化

## 0.1.1 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 0.1.0 - 2026-11-20

### 新增

- 新增 Multica 平台与接入设计双 skill 插件
