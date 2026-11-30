# Changelog

`performance` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.5.3 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 0.5.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 2 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、papaparse 导入方式事实修正、机制解释收割 RATIONALE 3 节

## 0.5.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest

## 0.5.0 - 2026-11-26

### 新增

- 新增性能分析与测试双入口

### 文档

- 清单描述补性能分析与测试双入口

## 0.4.3 - 2026-11-24

### 变更

- 清理 agent 描述与项目规范指针句

## 0.4.2 - 2026-11-23

### 文档

- 收口 living 文档墓碑句与跨插件重复表述

## 0.4.1 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移
- 性能测试改为专项活动
- 性能测试专项化同步升版

## 0.4.0 - 2026-11-17

### 新增

- 新增 web 插件收拢跨框架前端公共层

## 0.3.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 0.2.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 0.2.0 - 2026-11-05

### 新增

- 拆分 k6 专项 skill 与通用性能方法论

## 0.1.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 0.1.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5
