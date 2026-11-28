# Changelog

`diagramming` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.2.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 4 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、路由表规模注收归阈值表、边标签词表双写对齐、交付铁律重复句收束

## 0.2.1 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 0.2.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 0.1.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 0.1.0 - 2026-11-10

### 变更

- 拆出 diagramming 通用图格式插件
