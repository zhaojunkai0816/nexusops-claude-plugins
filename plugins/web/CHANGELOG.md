# Changelog

`web` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 2.0.3 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 2.0.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 2 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、跨插件死链改指针、§脆引用改节名、机制解释收割 RATIONALE 2 节

## 2.0.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 2.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位

## 1.1.0 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.0.2 - 2026-11-26

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 文档

- 修复正文排版提醒并同步性能产物落点

## 1.0.1 - 2026-11-20

### 文档

- 收紧 skill description 并补充列表预算方法论

## 1.0.0 - 2026-11-17

### 新增

- 新增 web 插件收拢跨框架前端公共层
