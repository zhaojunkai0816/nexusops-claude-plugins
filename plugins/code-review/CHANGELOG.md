# Changelog

`code-review` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.16.1 - 2026-12-02

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(insight)!: code-quality 改调 nexusops-insight，删除 vendored metrics-cli
- 内容精简落地 + 判据沉淀 skill

## 1.16.0 - 2026-11-30

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 1.15.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.15.0 - 2026-11-28

### 变更

- feat(agile-dev,refactor,security,rules)!: 编排协议收口到 skill、学习事件末节去重；审查员更名 spec-compliance-reviewer

## 1.14.4 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 1.14.3 - 2026-11-27

### 修复

- 测试质量判据下沉 code-review reference，审查装配按职能分层

## 1.14.2 - 2026-11-25

### 修复

- 评审结论先说人话，禁止摘要裸枚举

## 1.14.1 - 2026-11-24

### 变更

- 清理 agent 描述与项目规范指针句

## 1.14.0 - 2026-11-24

### 新增

- 新增 Go 服务端/CLI/worker 技能插件与 go-developer 交付角色

### 文档

- 更新 1.13.0 CHANGELOG

## 1.13.0 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- 新增 PR/MR 阶段独立审查代理 pr-reviewer

## 1.12.0 - 2026-11-21

### 新增

- 审查证据轴四分（general/convention/spec/module_knowledge）

## 1.11.0 - 2026-11-21

### 新增

- 审查角度补工程卫生信号组，小 diff 档可维护性改常驻

## 1.10.0 - 2026-11-20

### 新增

- 新增多角度并行审查入口 review command 与单角度审查 agent

## 1.9.5 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.9.4 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.9.3 - 2026-11-18

### 新增

- 收口派生现状文档并统一技术债 ID

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.9.2 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.9.1 - 2026-11-18

### 修复

- 构造器注入口径改为强制，注入规范措辞统一

## 1.9.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.8.0 - 2026-11-13

### 新增

- 站内文件引用改用可跳转相对链接

## 1.7.1 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.7.0 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.6.1 - 2026-11-10

### 新增

- 知识库新增技术债台账与 DEBT 代码标记闭环

## 1.6.0 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.5.4 - 2026-11-10

### 新增

- 新增架构理解与可视化方法论插件

## 1.5.3 - 2026-11-06

### 新增

- 新增 Java 注释门标准并接入交付链

## 1.5.2 - 2026-11-06

### 新增

- 度量工具接入审查与补测链，安装说明改团队镜像

## 1.5.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.5.0 - 2026-11-04

### 新增

- python 插件升级为 FastAPI 服务端规范集并新增 python-developer 交付角色——python 2.0.0 七 skill（quality-gates 工程四道闸 ruff/mypy strict/pytest+coverage/import-linter+uv 锁与依赖门禁/Gate1-4/black 迁移、coding-method 类型优先与 FastAPI 分层落位与 30+ 陷阱、api-design pydantic 边界模型与统一错误结构、data-access SQLAlchemy 2.0 事务与 Alembic、async-runtime 禁同步阻塞与 timeout/TaskGroup、testing fixture 分层与事务回滚/契约测试、observability logging+structlog/trace_id/脱敏），原 python-formatting 并入 quality-gatse 的 legacy-black-migration；agile-dev 1.22.0 新增 python-developer 角色并接线 dev --stack python / director / architect / general-agent / qa / code-reviewer；project 1.7.0 新增 references/python.md 工程骨架标准；ainmm 1.22.0 initialize 按 FastAPI 填 Python Gate 与 python-pitfalls；code-review 1.5.0 新增 python-backend-review 审查信号；新增 ADR 固化仅覆盖 FastAPI 的裁定

## 1.4.1 - 2026-11-04

### 修复

- 外部开源借鉴引用退出描述只留 README——ainmm/code-review/lucide-icons/modern-web-app/webapp-testing 五插件 description 去「借鉴/衍生自/复制自」归属字样（描述是触发面，归属是纯污染；出处均已在各自插件 README 保留），known-bad-patterns 反模式十二边界同步收紧（借鉴引用只放插件 README，description 不写），五插件 bump（ainmm 1.21.0→1.21.1 / code-review 1.4.0→1.4.1 / lucide-icons·modern-web-app 0.1.0→0.1.1 / webapp-testing 1.0.0→1.0.1）

## 1.4.0 - 2026-11-03

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 质量度量 CLI 工具族集成——unclebob 四库外置安装不 vendor，autotest:quality-metrics 新 skill（安装布局真相源/调用速查/分数解读行动映射，已装则用未装不阻塞）+ 补测 ROI 叠 CRAP 权重/审查度量增强/tdd 变异检查工具化三处接线 + project:new·update 初始化齐备检查步（三库+同级+.metrics/ gitignore），根 README 挂外置工具族致谢节，uml-viewer 暂不接入（autotest 1.5.0 / tdd 1.1.0 / code-review 1.4.0 / project 1.6.0）

## 1.3.0 - 2026-10-29

### 修复

- 生成文档引用项目内文件一律相对路径——跨机器不再死链（agile-dev 1.16.0 / ainmm 1.18.0 / code-review 1.3.0）

## 1.2.1 - 2026-10-24

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- 新增控制流结构与分支密度方法论——三轴复杂度预算+五手法 ref+J19/J20 lint 规则（1.3.0→1.4.0）

## 1.2.0 - 2026-10-21

### 新增

- CLAUDE.md 合并退役——项目指令单真相源 AGENTS.md（裁定 2026-10-21 一律删不留任何形态：独有通用内容并 AGENTS.md 对应段、Claude 专属移 .claude/rules/）；本仓删 CLAUDE.md（漂移差异先行合并）、ainmm update/reorg 改合并退役判定并加 prompt-audit//context 体检建议、pytest 硬编码项目约定引用删除、5 处「项目 CLAUDE.md」措辞双认、README 增消费侧上下文成本控制节并去个人绝对路径——官方文档优化待办 N1/N2/N4/N5 落地
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.1.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.1.0 - 2026-10-20

### 新增

- code-review 双 skill 合并重构为中文审查信号库 + 交付链审查收敛联动

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.5.0 - 2026-10-15

### 新增

- 新增 Web 应用交互实测插件（0.1.0）；code-review 补按规模分诊审查深度（0.5.0）

## 0.4.0 - 2026-10-12

### 新增

- method skill 增深挖确认/审查后写回两节 + code-review-skill vendor 瘦身 17.4k→2.3k 行

## 0.3.0 - 2026-09-22

### 新增

- 既有插件 vendor skill 增补 + 撤 6 空插件 marketplace 注册

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.2.0 - 2026-08-12

### 新增

- 实现端到端引擎与e2e-loop飞轮，对齐阿里端到端交付2.0体系

### 文档

- 批量精简各插件与市场的描述文案，新增pytest单元测试skill文档
- 为所有技能文档新增user-invocable: false配置

### 变更

- 重构插件体系，剥离独立agent转为纯方法论skill集
- 移除feature-e2e-dev插件，迁移到agile-dev交付命令

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
