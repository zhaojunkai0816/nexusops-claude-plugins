# Changelog

`debug` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.2.2 - 2026-12-02

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 按写作风格报告落地编排资产化与祈使句改写

## 1.2.1 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.2.0 - 2026-11-17

### 新增

- debug 两 case 加难复测（判别力纪律）+ vue 可测试性锚点镜像 case + eval 结果中央归档约定 .claude/eval/

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.1.2 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.1.1 - 2026-11-05

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- marketplace/plugin.json 描述精简为一句话说明

## 1.1.0 - 2026-10-21

### 新增

- B2 always-on 裁剪第一轮（三大户 -707 tok/会话）+ B5 debug eval 试点——java 1921→1400（删 6 个 description「覆盖」内容清单段，本就踩 skill-design 反模式「description 绝不总结内容」+压超长开头，触发词原样保留）、ainmm 1060→919（3 个 command 巨型 description 压半，执行细节归正文）、agile-dev 1023→978（3 个 command 链路枚举压缩）；debug 插件新增 evals 试点两用例（间歇性失败排查/栈帧根因分析，llm criteria + tool_used skill-fired 双评分器，跑的时机由用户定），.gitignore 排除 evals/results/
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.1 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.1.0 - 2026-08-23

### 新增

- 新增 debug 调试方法论插件（0.1.0），清理 README devops 失效引用
