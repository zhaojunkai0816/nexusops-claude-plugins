# Changelog

`jacoco` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 autotest-loop 演进而来，早期版本段包含其时期记录。

## 1.4.2 - 2026-12-02

### 文档

- 清理过时文档与失效引用

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- refactor(mod)!: 收敛 mod 形态——删面板类，ainmm 只留水位与观测采集
- 按写作风格报告落地编排资产化与祈使句改写

## 1.4.1 - 2026-11-28

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.4.0 - 2026-11-17

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.3.1 - 2026-11-05

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- marketplace/plugin.json 描述精简为一句话说明

## 1.3.0 - 2026-10-23

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合

## 1.2.0 - 2026-10-22

### 新增

- jacoco 1.2.0 覆盖率驾驶舱——mod 型只读报表面板（/jacoco-loop）

## 1.1.0 - 2026-10-21

### 新增

- 官方文档优化第一批收尾——B1 claude plugin validate 入提交清单（全形态推广，AGENTS.md+rules checklist，jacoco 实测通过）；B3 栈绑定 23 skill 插 paths frontmatter 限定自动加载（java×16 /**.java、pytest×5+python /**.py、react 四扩展名；pytest-bdd 补 /**.feature 防 Gherkin 漏触发）；B4 skill-design 增 when_to_use 拆分规范 + 官方快照重拷 2026-10-21 版；B6 jacoco 三 skill 改裸命令优先、插件根解析降级（脚本路径仍解析，脚本内已 bin 优先）；B2 全量基线实测入档（java 1921/ainmm 1060/agile-dev 1023 居首，全启用 ~9.2k tok，paths 不减 always-on 注记）
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.0.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.7.0 - 2026-10-15

### 变更

- autotest-loop 插件并入 jacoco 为 skill jacoco-autotest-loop（0.7.0）

## 0.6.3 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.6.2 - 2026-08-28

### 文档

- 补齐安装与四档采集 skill，去掉项目绑冒烟脚本

## 0.6.1 - 2026-08-28

### 新增

- 完整脚手架 config/rounds 与 CLI 封装

## 0.6.0 - 2026-08-28

### 新增

- 插件内置 nexusops-jacoco.jar 并在 test-ledger 冒烟

## 0.5.0 - 2026-08-28

### 新增

- 本地 jacoco CLI 驱动补测方法论；精简 jacoco skill

## 0.4.0 - 2026-08-28

### 新增

- 同步 CLI 场景 skill 并对齐 Node MCP

### 变更

- 清理 junit/单测引用，jacoco 纯覆盖率不指向测试写法

## 0.3.0 - 2026-08-12

### 变更

- junit 插件并入 java 插件，junit skill 归入 java:junit

## 0.2.0 - 2026-08-11

### 新增

- 新增jacoco-cli skill并完善插件能力

### 文档

- 更新JaCoCo相关文档中Gate3的说明
- 为所有技能文档新增user-invocable: false配置

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
