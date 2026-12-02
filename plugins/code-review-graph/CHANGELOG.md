# Changelog

`code-review-graph` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 crg-auto-update 演进而来，早期版本段包含其时期记录。

## 2.0.1 - 2026-12-02

### 文档

- 清理过时文档与失效引用

### 变更

- 按写作风格报告落地编排资产化与祈使句改写

## 2.0.0 - 2026-11-30

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- refactor(mod)!: 收敛 mod 形态——删面板类，ainmm 只留水位与观测采集

## 1.13.6 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.13.5 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.13.4 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 文档

- 正文排版清理，消除仓库自检提醒

## 1.13.3 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.13.2 - 2026-11-20

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.13.1 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.13.0 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式
- 编排 command 交互三件套与 AskUserQuestion 纪律

### 变更

- 交互体验约定落地 5 插件 minor bump

## 1.12.3 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.12.2 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.12.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.12.0 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.11.0 - 2026-11-09

### 修复

- 全链 Windows 兼容——shell 形式调用 + python 解释器解析链 + mod 探测

## 1.10.0 - 2026-11-07

### 新增

- update 入口 command 退役,收敛为 setup/doctor

## 1.9.1 - 2026-11-07

### 新增

- 机器私有信息收口 workspace.local、记忆本地化与生成 rules 瘦身

## 1.9.0 - 2026-11-06

### 变更

- 手动入口回迁 command 形态，skill 只留模型/流程加载

## 1.8.0 - 2026-11-05

### 新增

- command 入口全面退役，9 个编排入口全量迁手动触发 skill

## 1.7.2 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.7.1 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）

## 1.7.0 - 2026-10-22

### 新增

- dev 链 CRG 图谱调用落地修复——权限白名单+deferred 载入+主会话投喂（agile-dev 1.8.0 / code-review-graph 1.7.0 / ainmm 1.14.0）

## 1.6.0 - 2026-10-21

### 新增

- CRG 交互设计升级——带状区自适应工具栏 + 查询结果附着标注 + 输出区强化（1.5.0→1.6.0）

### 修复

- CRG 带状区防双行——谁渲染谁清 + 按钮贴行尾（1.5.0）

## 1.5.0 - 2026-10-21

### 新增

- CRG 面板真机反馈打磨——选择留在面板、反馈不弹 toast、带状区与状态行合一（1.5.0）

## 1.4.0 - 2026-10-21

### 新增

- /crg 面板重设计为多仓状态仪表盘（1.2.0→1.3.0）
- CRG 面板升级交互操作台——按钮直接干活 + 弹窗 + 未接仓一键接入（1.3.0→1.4.0）

## 1.3.0 - 2026-10-21

### 新增

- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.2.0 - 2026-10-21

### 新增

- code-review-graph mod 实时呈现——常驻状态行健康常亮 + /crg 侧栏面板（1.1.0→1.2.0）

## 1.1.0 - 2026-10-21

### 新增

- CLAUDE.md 合并退役——项目指令单真相源 AGENTS.md（裁定 2026-10-21 一律删不留任何形态：独有通用内容并 AGENTS.md 对应段、Claude 专属移 .claude/rules/）；本仓删 CLAUDE.md（漂移差异先行合并）、ainmm update/reorg 改合并退役判定并加 prompt-audit//context 体检建议、pytest 硬编码项目约定引用删除、5 处「项目 CLAUDE.md」措辞双认、README 增消费侧上下文成本控制节并去个人绝对路径——官方文档优化待办 N1/N2/N4/N5 落地
- 引入 mod 形态——code-review-graph 图谱新鲜度守护（自动追平）落地 + mod 知识库与 rule 瘦身

### 变更

- ainmm init 命令改全拼 initialize——防同名命令触发冲突

## 1.0.1 - 2026-10-20

### 新增

- code-review 双 skill 合并重构为中文审查信号库 + 交付链审查收敛联动

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.5.0 - 2026-10-15

### 新增

- CRG 使用手册 skill + ainmm 代码探索规范与接入/补全模块

## 0.4.0 - 2026-09-22

### 新增

- 既有插件 vendor skill 增补 + 撤 6 空插件 marketplace 注册

## 0.3.2 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

### 文档

- 完善MCP使用文档与诊断项，补充repo_root说明

## 0.3.1 - 2026-08-03

### 文档

- doctor/setup 新增 MCP 读取端验证步骤，bump 0.3.1

### 变更

- 重命名 feature-e2e-dev 命令为 start、crg-auto-update 插件为 code-review-graph

## 0.3.0 - 2026-07-28

### 新增

- 实现端到端引擎与e2e-loop飞轮，对齐阿里端到端交付2.0体系
- 改用 git post-commit hook 触发图谱更新,停 daemon

### 变更

- plugin.json 加 $schema + 统一 description 与 marketplace.json
- 批量优化插件描述与文档细节

## 0.2.2 - 2026-07-27

### 修复

- 修 MultiEdit 漏触发/缺 allowed-tools/matcher 等 5 项

## 0.2.1 - 2026-07-27

### 新增

- 加 /crg-update 命令处理配置变更(幂等只补差)

## 0.2.0 - 2026-07-27

### 新增

- 加 /crg-setup /crg-doctor 命令 + session-start 自检

### 变更

- 配置载体改 .env + YAML/Python，弃 frontmatter
- 配置文件改名 code-review-graph.yaml

## 0.1.0 - 2026-07-26

### 新增

- 新增 CRG 图谱自动更新插件
