# Changelog

`mysql` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 2.1.4 - 2026-12-02

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 按写作风格报告落地编排资产化与祈使句改写

## 2.1.3 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 2.1.2 - 2026-11-17

### 新增

- 新增本地组件引用目标存在校验

## 2.1.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 2.1.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 2.0.0 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.1.2 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.1.1 - 2026-11-05

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- marketplace/plugin.json 描述精简为一句话说明

## 1.1.0 - 2026-10-21

### 新增

- yuque/mysql 迁官方 userConfig（1.1.0）+ B2 长尾第二轮——yuque/mysql plugin.json 声明 userConfig（token/password sensitive 进安全存储、host/port/database 带默认）+ .mcp.json env 切 ${user_config.*} 引用，validate 双过，README 配置节重写（存量 .env 用户面板重配一次；mysql 高级项仍进程环境透传），plugin-config.md 例子同步；ainmm norms/observation/self-improving 与 agile-dev product-reviewer/uiux-reviewer/product-spec-reviewer 六条 description 压机制枚举——ainmm 累计 1060→872（-18%）、agile-dev 1023→950（-7%），B8 全量关单、B2 长尾收官

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.0 - 2026-10-15

### 新增

- MySQL MCP 接入插件，插件级 .mcp.json 注册 mysql_mcp_server（0.1.0）
