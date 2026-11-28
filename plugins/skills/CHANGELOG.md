# Changelog

`skills` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 skill-design 演进而来，早期版本段包含其时期记录。

## 1.3.5 - 2026-11-28

### 新增

- 新增反模式二十七 AI 读物禁视觉符号——机检第 5 检 + 三参照插件符号纪律收敛

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 1.3.4 - 2026-11-28

### 新增

- SKILL.md 质量机检三脚本随插件分发（排版四律/跨文件重复/措辞门）

## 1.3.3 - 2026-11-28

### 变更

- skill 必读内容收编正文，排版四律达标，新增 prose-style-check 机检

## 1.3.2 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.3.1 - 2026-11-27

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- 反模式「薄壳 skill / reference 无人点开」与孤儿 reference 机检

## 1.3.0 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.2.2 - 2026-11-20

### 文档

- 收紧 skill description 并补充列表预算方法论

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.2.1 - 2026-11-18

### 新增

- 立文档可读性标准并拆分知识方法论 reference

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.2.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.1.0 - 2026-11-17

### 新增

- qa 拆 qa-designer/auto-tester 落工具层权限 + 编排上下文纪律 + 编排设计参考

## 1.0.0 - 2026-11-17

### 新增

- 新增 skills 插件（设计+评测双 skill），退役 skill-design 插件

## 1.1.1 - 2026-11-05

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- marketplace/plugin.json 描述精简为一句话说明

## 1.1.0 - 2026-10-21

### 新增

- 官方文档优化第一批收尾——B1 claude plugin validate 入提交清单（全形态推广，AGENTS.md+rules checklist，jacoco 实测通过）；B3 栈绑定 23 skill 插 paths frontmatter 限定自动加载（java×16 /**.java、pytest×5+python /**.py、react 四扩展名；pytest-bdd 补 /**.feature 防 Gherkin 漏触发）；B4 skill-design 增 when_to_use 拆分规范 + 官方快照重拷 2026-10-21 版；B6 jacoco 三 skill 改裸命令优先、插件根解析降级（脚本路径仍解析，脚本内已 bin 优先）；B2 全量基线实测入档（java 1921/ainmm 1060/agile-dev 1023 居首，全启用 ~9.2k tok，paths 不减 always-on 注记）
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.0.0 - 2026-10-20

### 新增

- 新增 skill-design 插件——Agent Skill 设计方法论
