# Changelog

`code-quality` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.0.5 - 2026-12-01

### 文档

- 同步 autotest CLI 命令改名到各插件文档

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(insight)!: code-quality 改调 nexusops-insight，删除 vendored metrics-cli

## 1.0.4 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.0.3 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、guardian 死链与日志口径事实修正、机制解释收割 RATIONALE 各 1 节；发版 code-quality 1.0.3 / guardian 1.6.4；附带拆分 plugin-development 超长段

## 1.0.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality
