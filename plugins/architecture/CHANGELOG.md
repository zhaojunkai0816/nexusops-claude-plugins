# Changelog

`architecture` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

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
