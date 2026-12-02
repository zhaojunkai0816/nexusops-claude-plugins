# Changelog

`product-design` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.11.0 - 2026-12-02

### 文档

- 清理过时文档与失效引用

### 变更

- 拆分 story 契约与交付设计，实现叙事移 DESIGN.md

## 1.10.0 - 2026-12-02

### 变更

- harness / eval / memory 检查下沉 nexusops-insight
- 知识库引擎下沉 nexusops-knowledge

## 1.9.14 - 2026-12-02

### 修复

- 栈 hook 启动器安装提示改指 PREREQUISITES，doc 同步新命令

## 1.9.13 - 2026-12-01

### 文档

- 同步 autotest CLI 命令改名到各插件文档

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令

## 1.9.12 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.9.11 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 5 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、机制解释收割 RATIONALE 5 节、双真相源收窄指针、文头统一三键信封

## 1.9.10 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.9.9 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.9.8 - 2026-11-27

### 新增

- 反模式「薄壳 skill / reference 无人点开」与孤儿 reference 机检

## 1.9.7 - 2026-11-24

### 文档

- 需求资产层支持两层/三层两种单源模型

## 1.9.6 - 2026-11-24

### 文档

- 统一需求资产两层单源与机械样板落点

## 1.9.5 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 变更

- 性能测试改为专项活动
- 性能测试专项化同步升版

## 1.9.4 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.9.3 - 2026-11-18

### 新增

- 新增 /ainmm:clean 文档生命周期 GC 并合并 ADR 族谱
- 立文档可读性标准并拆分知识方法论 reference

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.9.2 - 2026-11-17

### 新增

- 规则 ID 全拼化（repo-*）与统一 ignore 豁免

## 1.9.1 - 2026-11-17

### 变更

- originSessionId 取值统一走 nexusops-rules session-id

## 1.9.0 - 2026-11-17

### 新增

- 知识库文头统一三键信封 + 固定英文状态 + ID 全小写

## 1.8.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.7.1 - 2026-11-16

### 变更

- 登记 D21 spec 镜像目录规则并同步消费侧

## 1.7.0 - 2026-11-16

### 新增

- spec 目录镜像 requirements 层级，禁止平铺

## 1.6.0 - 2026-11-16

### 新增

- spec 决策 ID 与代码追溯——D 编号归属两层 spec

## 1.5.0 - 2026-11-16

### 新增

- spec 分两层——story 交付设计必产 + feature 共享基线

## 1.4.1 - 2026-11-16

### 新增

- 需求文档文头统一为 YAML frontmatter

## 1.4.0 - 2026-11-16

### 新增

- 补齐需规 story/feature 粒度判据与评审门

## 1.3.1 - 2026-11-14

### 修复

- 规则原子性判据落地——一条 R 一个可独立失败的谓词，字段约束表一行一个约束维度

## 1.3.0 - 2026-11-14

### 新增

- 字段约束升为需求一等载体——story 增字段约束表，R 编号贯穿契约/DB/测试对账

## 1.2.7 - 2026-11-12

### 新增

- 补 AC/R 粒度与单源规则

## 1.2.6 - 2026-11-12

### 文档

- AC 覆盖矩阵命令切到 nexusops-rules autotest ac（CLI ≥ 2.0.0）

## 1.2.5 - 2026-11-12

### 新增

- 前端测试场景设计与三方契约对账

## 1.2.4 - 2026-11-12

### 新增

- AC 追溯规范——层级标注+层级覆盖核对，接 nexusops-rules docs ac

## 1.2.3 - 2026-11-09

### 修复

- 统一 story 文件名为语义短标识，禁 ID 编号名

## 1.2.2 - 2026-11-09

### 新增

- 机器私有信息收口 workspace.local、记忆本地化与生成 rules 瘦身
- 过期 .gitkeep 占位自动清理（SessionStart/Stop hook）

## 1.2.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.2.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 1.1.1 - 2026-11-04

### 新增

- 需求追踪覆盖前后端——前端注释门加 ID 尾注纪律；ADR/INV 文档定义处与代码引用同串，反搜可直达

## 1.1.0 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 需求追踪标识符体系与码表/注释/OpenAPI 纪律——story 发号带域前缀、AC/R/BR/INV/D 可解析、错误码按限界上下文拆枚举

### 变更

- ainmm init 命令改全拼 initialize——防同名命令触发冲突
- tester 改名 qa 消歧（1.12.0→1.13.0）——security-tester 落位后泛化名不再具体

## 1.0.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.3.4 - 2026-10-16

### 新增

- 评审角色重构与编排命令化，新增 uiux-reviewer（0.13.0）；product-design 判例库去耦（0.3.4）

## 0.3.2 - 2026-09-22

### 新增

- 既有插件 vendor skill 增补 + 撤 6 空插件 marketplace 注册

## 0.3.1 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.3.0 - 2026-08-12

### 变更

- 移除feature-e2e-dev插件，迁移到agile-dev交付命令

## 0.2.0 - 2026-07-30

### 新增

- 实现端到端引擎与e2e-loop飞轮，对齐阿里端到端交付2.0体系

### 文档

- 批量精简各插件与市场的描述文案，新增pytest单元测试skill文档
- 为所有技能文档新增user-invocable: false配置

### 变更

- 批量优化插件描述与文档细节
- 重构插件体系，剥离独立agent转为纯方法论skill集
- 对齐requirements-lifecycle三层体系，更新pm系列skill

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
