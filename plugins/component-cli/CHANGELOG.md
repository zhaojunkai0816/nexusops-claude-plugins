# Changelog

`component-cli` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.2.5 - 2026-12-02

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 内容精简落地 + 判据沉淀 skill

## 0.2.4 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 0.2.3 - 2026-11-20

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer
- 移除记忆规则生成并清理规则路径与正文日期

## 0.2.2 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 0.2.1 - 2026-11-18

### 新增

- 版本纪律改为 Unreleased 累积与发版提交锚点

## 0.2.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 0.1.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 0.1.0 - 2026-11-04

### 新增

- 新增组件库知识 CLI 构建方法论插件
