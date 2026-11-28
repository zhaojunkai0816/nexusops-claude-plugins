# Changelog

`lucide-icons` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.2.2 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 0.2.1 - 2026-11-20

### 文档

- 收紧 skill description 并补充列表预算方法论

## 0.2.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 0.1.2 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 0.1.1 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清

### 修复

- 外部开源借鉴引用退出描述只留 README——ainmm/code-review/lucide-icons/modern-web-app/webapp-testing 五插件 description 去「借鉴/衍生自/复制自」归属字样（描述是触发面，归属是纯污染；出处均已在各自插件 README 保留），known-bad-patterns 反模式十二边界同步收紧（借鉴引用只放插件 README，description 不写），五插件 bump（ainmm 1.21.0→1.21.1 / code-review 1.4.0→1.4.1 / lucide-icons·modern-web-app 0.1.0→0.1.1 / webapp-testing 1.0.0→1.0.1）

## 0.1.0 - 2026-10-19

### 修复

- 全量 1.0.0 误连带收录插件回退——收录版本跟上游走不随我方里程碑

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.0 - 2026-10-15

### 新增

- 收录 lucide-icons 与 modern-web-app 插件（复制适配自 CodeBuddy cb_teams marketplace，0.1.0）
