# Changelog

`architecture` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.5.0 - 2026-12-02

### 变更

- 删除文件清单型索引，hook 文档收敛为生命周期总览

## 0.4.5 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 0.4.4 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 0.4.3 - 2026-11-28

### 修复

- 收口裁定落地——整改档位四档统一、影响登记回正文、全局架构篇移配方、c4 自查收窄

## 0.4.2 - 2026-11-28

### 新增

- 全 11 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、双真相源收窄、机制解释收割 RATIONALE

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 0.4.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 0.4.0 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest
- feat(agile-dev,refactor,security,rules)!: 编排协议收口到 skill、学习事件末节去重；审查员更名 spec-compliance-reviewer

## 0.3.2 - 2026-11-18

### 新增

- 收口派生现状文档并统一技术债 ID

## 0.3.1 - 2026-11-17

### 修复

- 架构文档生产收口到 architecture 方法论入口

## 0.3.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 0.2.2 - 2026-11-12

### 新增

- 知识保鲜协议与漂移检测、模块知识卡片组、知识干预命令
- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 0.2.1 - 2026-11-10

### 新增

- 知识库新增技术债台账与 DEBT 代码标记闭环

## 0.2.0 - 2026-11-10

### 变更

- 拆出 diagramming 通用图格式插件

## 0.1.0 - 2026-11-10

### 新增

- 新增架构理解与可视化方法论插件
