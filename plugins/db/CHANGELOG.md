# Changelog

`db` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.5.2 - 2026-12-02

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 内容精简落地 + 判据沉淀 skill

## 1.5.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.5.0 - 2026-11-27

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- 知识库删 data-model，需求流内容归 product-design，补 audit 入口

## 1.4.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.3.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.3.0 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 1.2.0 - 2026-10-31

### 新增

- 表命名前缀=归属域能力名——禁 sys_ 杂项抽屉进 schema 设计规范（1.1.1→1.2.0）

## 1.1.1 - 2026-10-20

### 变更

- 产出物拆分改为信号触发档位制——不预设规模、默认最粗够用档、升档零成本

## 1.1.0 - 2026-10-20

### 新增

- 数据模型产出组织规范——按业务域拆分+知识工程分层+空库不预铺迁移体系

## 1.0.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.0 - 2026-08-23

### 新增

- 新增数据库设计与迁移插件（0.1.0）
