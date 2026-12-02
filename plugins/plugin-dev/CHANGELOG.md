# Changelog

`plugin-dev` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 4.0.0 - 2026-12-02

### 变更

- refactor(plugin-dev)!: 删除 skill-refine，手术清单并入 skill-design，机检验收并入 skill-judge

## 3.0.2 - 2026-12-02

### 变更

- 按写作风格报告落地编排资产化与祈使句改写

## 3.0.1 - 2026-12-02

### 变更

- 内容精简落地 + 判据沉淀 skill

## 3.0.0 - 2026-12-02

### 变更

- refactor(plugin-dev)!: 收敛为 skill 工艺核心，删自研评测链并合并工程四件套

## 2.1.0 - 2026-12-02

### 变更

- refactor(markdown)!: 引擎下沉 nexusops-plugins md，删除 markdown 插件
- topics 文件名加日期前缀

## 2.0.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 2.0.0 - 2026-11-28

### 新增

- 更名整合官方 plugin-dev 与 skill-creator 为插件工程完全体
