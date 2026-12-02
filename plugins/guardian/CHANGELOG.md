# Changelog

`guardian` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.7.0 - 2026-12-02

### 文档

- 清理过时文档与失效引用

### 变更

- topics 文件名加日期前缀

## 1.6.7 - 2026-12-02

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(host)!: 市场 hook 切到 nexusops-host，删除五套适配器
- 测试结果摘要迁 nexusops-host signal，删除 hook-log 副本

## 1.6.6 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 1.6.5 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.6.4 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、guardian 死链与日志口径事实修正、机制解释收割 RATIONALE 各 1 节；发版 code-quality 1.0.3 / guardian 1.6.4；附带拆分 plugin-development 超长段

## 1.6.2 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.6.1 - 2026-11-25

### 新增

- 交接保留用户原话（发版）

### 修复

- 补主动清理口径——EnterWorktree 收尾调 ExitWorktree，合并后删分支

## 1.6.0 - 2026-11-24

### 新增

- 新增 /guardian:handoff 手动生成交接与续做提示词

### 变更

- 交接 spawn 用例等待 stub 写完再断言，消除竞态

## 1.5.0 - 2026-11-23

### 新增

- 交接机制减重——schema 收窄、Executions 降为按需、预算默认不设上限

## 1.4.0 - 2026-11-23

### 新增

- 交接认领、工作空间租约与执行台账

## 1.3.3 - 2026-11-23

### 修复

- 上下文窗口内置模型映射，默认按 1M 推断

## 1.3.2 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

## 1.3.1 - 2026-11-23

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.3.0 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- 会话自交接归位与硬门强化

## 1.2.2 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

### 文档

- 修正配置载体与水位依赖说明

## 1.2.1 - 2026-11-20

### 新增

- 记录会话改动账本
- 增加跨会话接续摘要
- 首次失败注入首因提示
- 指令加载遥测、知识候选提醒、会话收尾与写冲突提示

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 账本改名为文件改动记录

## 1.2.0 - 2026-11-19

### 变更

- 观测流水按会话×hook 分文件并补 sid

## 1.1.0 - 2026-11-19

### 新增

- 新增 /ainmm:clean 文档生命周期 GC 并合并 ADR 族谱
- 上下文水位交接与原生 worktree 并行

### 修复

- 导出 nexusops-rules env 并清理死变量

### 变更

- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.0.4 - 2026-11-17

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.0.3 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.0.2 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

## 1.0.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.0.0 - 2026-11-17

### 新增

- guardian 过程守卫插件 + 全适配器观测日志埋点与 stdin 模拟测试
