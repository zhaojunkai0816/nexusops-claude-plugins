# Changelog

`ui` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 2.1.0 - 2026-12-02

### 文档

- 清理过时文档与失效引用

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- 拆分 story 契约与交付设计，实现叙事移 DESIGN.md

## 2.0.3 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 2.0.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 4 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、红线表双真相源收归 design-lint、机制解释收割 RATIONALE 4 节、v1 未建模范围改事实句式

## 2.0.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 2.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 1.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位
