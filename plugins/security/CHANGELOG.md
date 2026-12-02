# Changelog

`security` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.15.5 - 2026-12-02

### 修复

- 栈 hook 启动器安装提示改指 PREREQUISITES，doc 同步新命令

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(host)!: 市场 hook 切到 nexusops-host，删除五套适配器

## 1.15.4 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 1.15.3 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.15.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 4 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、〇标题改前置节、不算战果三重真相源收束、双索引合并、机制解释收割 RATIONALE 9 节

## 1.15.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.15.0 - 2026-11-28

### 变更

- feat(agile-dev,refactor,security,rules)!: 编排协议收口到 skill、学习事件末节去重；审查员更名 spec-compliance-reviewer

## 1.14.5 - 2026-11-25

### 修复

- 评审结论先说人话，禁止摘要裸枚举

## 1.14.4 - 2026-11-24

### 文档

- 更新 1.14.3 CHANGELOG

### 变更

- 清理 agent 描述与项目规范指针句

## 1.14.3 - 2026-11-23

### 文档

- 移除不存在的 REVIEW.md 审查指引引用

## 1.14.2 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

### 文档

- 收口 living 文档墓碑句与跨插件重复表述

## 1.14.1 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.14.0 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.13.5 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.13.4 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.13.3 - 2026-11-20

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 用 if 过滤无关 Bash 与栈 lint 触发
- 瘦身 Stop 与 SessionStart 重复探测

## 1.13.2 - 2026-11-19

### 修复

- 导出 nexusops-rules env 并清理死变量

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer
- 观测流水按会话×hook 分文件并补 sid

## 1.13.1 - 2026-11-18

### 新增

- 统一产出物落点，报告收进 .claude/reports/<插件>/

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.13.0 - 2026-11-18

### 变更

- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.11.2 - 2026-11-17

### 新增

- 规则 ID 全拼化（repo-*）与统一 ignore 豁免

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.11.1 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.11.0 - 2026-11-17

### 新增

- 编排 command 交互三件套与 AskUserQuestion 纪律

### 变更

- 交互体验约定落地 5 插件 minor bump

## 1.10.1 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

## 1.10.0 - 2026-11-17

### 新增

- 参数上限与分层依赖确定性门，门禁输出补规则闭环指针

## 1.9.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.9.0 - 2026-11-17

### 新增

- 新增授权渗透/安全审查入口，安全核验角色迁入 security

## 1.8.0 - 2026-11-17

### 新增

- Git 门禁接入受保护分支推送策略（G20）

## 1.7.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.6.0 - 2026-11-17

### 新增

- guardian 过程守卫插件 + 全适配器观测日志埋点与 stdin 模拟测试

## 1.5.0 - 2026-11-15

### 新增

- 补齐 AI 执行幻觉的确定性兜底——门禁健康探测/测试伴随提醒/仓库自检

## 1.4.2 - 2026-11-13

### 文档

- 凭据门禁补充项目级豁免配置说明并升版 1.4.2

## 1.4.1 - 2026-11-11

### 变更

- 清理 hook 适配器死代码与 hook-status 运行时残留

## 1.4.0 - 2026-11-11

### 修复

- hook 状态落点归 git 仓库根，时间改本地可读格式

### 变更

- feat(plugins)!: hooks 全部接入 nexusops-rules CLI，Python 引擎退役

## 1.3.0 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.2.1 - 2026-11-05

### 新增

- 新增 security-tester 安全测试角色 + backend-security-coder 改名 security-developer（1.11.0→1.12.0）
- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- marketplace/plugin.json 描述精简为一句话说明

## 1.2.0 - 2026-10-28

### 新增

- 新增授权渗透测试能力；backend-security-coder 归队 agile-dev

## 1.1.0 - 2026-10-23

### 新增

- 新增 frontend-anti-tamper skill——前端反调试与反爬防护方法论（1.0.0→1.1.0）

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.0 - 2026-08-23

### 新增

- 新增后端安全编码插件（0.1.0）
