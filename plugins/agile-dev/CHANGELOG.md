# Changelog

`agile-dev` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 4.3.1 - 2026-12-02

### 变更

- 按写作风格报告落地编排资产化与祈使句改写

## 4.3.0 - 2026-12-02

### 变更

- 拆分 story 契约与交付设计，实现叙事移 DESIGN.md

## 4.2.0 - 2026-12-02

### 新增

- 新增交付卡结构机检 hook

### 变更

- 删除文件清单型索引，hook 文档收敛为生命周期总览

## 4.1.0 - 2026-12-02

### 变更

- 知识库引擎下沉 nexusops-knowledge

## 4.0.2 - 2026-12-02

### 修复

- 栈 hook 启动器安装提示改指 PREREQUISITES，doc 同步新命令

## 4.0.1 - 2026-12-01

### 文档

- 同步 autotest CLI 命令改名到各插件文档

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(host)!: 市场 hook 切到 nexusops-host，删除五套适配器
- feat(insight)!: code-quality 改调 nexusops-insight，删除 vendored metrics-cli

## 4.0.0 - 2026-11-30

### 变更

- refactor(mod)!: 收敛 mod 形态——删面板类，ainmm 只留水位与观测采集

## 3.5.2 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 3.5.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 3.5.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 3.4.2 - 2026-11-28

### 变更

- 发版 3.4.2——全 2 skill 内容深审与格式收敛（内容已随并行提交入库：E/A/R 手术、粗体破折号清零、stack-loading-map 五节重号修复、机制解释收割 RATIONALE 3 节）

## 3.4.1 - 2026-11-28

### 文档

- 观测归平台、介入留 mod 的方向裁定 + mod 路线改道

## 3.4.0 - 2026-11-28

### 新增

- mod 指挥台总览——全部交付列表点行跳卡 + /agile-panel <id> 直达 + 返工轮次显示

### 修复

- changelog 生成器裁条目尾随空白——历史提交消息带尾空格过不了 md-format 门禁

## 3.3.0 - 2026-11-28

### 新增

- mod 交付指挥台 V0——/agile-panel 观察台

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 3.2.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 3.2.0 - 2026-11-28

### 变更

- feat(agile-dev,refactor,security,rules)!: 编排协议收口到 skill、学习事件末节去重；审查员更名 spec-compliance-reviewer

## 3.1.0 - 2026-11-27

### 新增

- 交付流纪律收进 agile-delivery-flow skill

## 3.0.1 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 3.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 2.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位

## 1.72.2 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.72.1 - 2026-11-27

### 修复

- 测试质量判据下沉 code-review reference，审查装配按职能分层

## 1.72.0 - 2026-11-27

### 新增

- 知识库删 data-model，需求流内容归 product-design，补 audit 入口

## 1.71.0 - 2026-11-27

### 新增

- 架构师与收尾增加知识产出对账

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest

## 1.70.1 - 2026-11-27

### 修复

- 注释审查按改动面触发并补知识库镜像清单

## 1.70.0 - 2026-11-27

### 新增

- 新增文档与知识库审查角色并接入收尾门

### 文档

- 清单描述与角色清单补文档与知识库审查角色

## 1.69.1 - 2026-11-26

### 新增

- 新增 Maven 配置项目化与依赖治理 skill

### 文档

- 修复正文排版提醒并同步性能产物落点

## 1.69.0 - 2026-11-26

### 新增

- 新增 /refactor:specs 存量逆向需规入口

## 1.68.4 - 2026-11-25

### 修复

- 评审结论先说人话，禁止摘要裸枚举

## 1.68.3 - 2026-11-25

### 新增

- 补记上下文预算、Gate 日志口径与交接原话（发版）

## 1.68.2 - 2026-11-25

### 修复

- 补主动清理口径——EnterWorktree 收尾调 ExitWorktree，合并后删分支

## 1.68.1 - 2026-11-24

### 修复

- TASKS 随交付卡入库；修正 ainmm 技术债模板与生成索引口径

## 1.68.0 - 2026-11-24

### 修复

- TASKS 与 review patch 归入交付卡目录

## 1.67.2 - 2026-11-24

### 修复

- 清理旧 AI 署名口径

## 1.67.1 - 2026-11-24

### 变更

- 清理 agent 描述与项目规范指针句

## 1.67.0 - 2026-11-24

### 新增

- 新增 Go 服务端/CLI/worker 技能插件与 go-developer 交付角色

## 1.66.5 - 2026-11-24

### 新增

- 交付工作空间固定名 md 统一大写并补 ainmm update 旧名迁移

## 1.66.4 - 2026-11-24

### 新增

- 借鉴全周期需求工作流——环境预检/接缝验证/出处类型/反糊弄纪律

## 1.66.3 - 2026-11-23

### 新增

- 交接认领、工作空间租约与执行台账

### 文档

- 正文排版清理，消除仓库自检提醒

## 1.66.2 - 2026-11-23

### 文档

- 收口 living 文档墓碑句与跨插件重复表述

## 1.66.1 - 2026-11-23

### 修复

- 移除 debug/incident 装配引用

## 1.66.0 - 2026-11-23

### 变更

- 性能测试改为专项活动
- 性能测试专项化同步升版

## 1.65.1 - 2026-11-23

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

### 变更

- Gate 术语收口同步升版

## 1.65.0 - 2026-11-23

### 变更

- 测试设计与变异门方法论收口到 autotest

## 1.64.0 - 2026-11-23

### 新增

- 新增结果锚点与结果变异门

## 1.63.0 - 2026-11-23

### 新增

- 新增 per-feature UI 状态契约与编码前校验门

## 1.62.0 - 2026-11-23

### 新增

- 新增 P0 anti-slop 视觉门与 7 套风格族资源

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

## 1.61.1 - 2026-11-23

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.61.0 - 2026-11-23

### 新增

- 基线收口自动 push 纪律 + 并行调度术语说人话
- 会话自交接归位与硬门强化

### 修复

- 撤销基线自动 push——链路内零 push

### 文档

- 并行 worktree 基线可见前提——worktree.baseRef 设 head

## 1.60.0 - 2026-11-21

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- director 并行性分析前置与 worktree 并行质量纪律

## 1.59.0 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.58.5 - 2026-11-20

### 变更

- 简化项目上下文加载描述

## 1.58.4 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.58.3 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.58.2 - 2026-11-20

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 用 if 过滤无关 Bash 与栈 lint 触发
- 瘦身 Stop 与 SessionStart 重复探测

## 1.58.1 - 2026-11-19

### 变更

- 观测流水按会话×hook 分文件并补 sid

## 1.58.0 - 2026-11-19

### 新增

- 上下文水位交接与原生 worktree 并行

### 修复

- 导出 nexusops-rules env 并清理死变量

## 1.57.0 - 2026-11-19

### 修复

- 交付工作空间收进 .claude/delivery

## 1.56.0 - 2026-11-18

### 新增

- 统一交付工作空间与决策台账

## 1.55.0 - 2026-11-18

### 新增

- 设计令牌单一真相与设计红线 lint 化

## 1.54.2 - 2026-11-18

### 新增

- 收口派生现状文档并统一技术债 ID

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.54.1 - 2026-11-18

### 新增

- 立文档可读性标准并拆分知识方法论 reference

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.54.0 - 2026-11-18

### 变更

- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.53.0 - 2026-11-18

### 新增

- 新增需求基线门，禁止任务清单顶替定稿需规

## 1.52.1 - 2026-11-17

### 修复

- 架构文档生产收口到 architecture 方法论入口

## 1.52.0 - 2026-11-17

### 新增

- 新增 Gate6 AC 样例变异门与敏感单元自审确认

## 1.51.2 - 2026-11-17

### 新增

- 规则 ID 全拼化（repo-*）与统一 ignore 豁免

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.51.1 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.51.0 - 2026-11-17

### 新增

- 编排 command 交互三件套与 AskUserQuestion 纪律

### 变更

- 交互体验约定落地 5 插件 minor bump

## 1.50.1 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

## 1.50.0 - 2026-11-17

### 新增

- 参数上限与分层依赖确定性门，门禁输出补规则闭环指针

## 1.49.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.49.0 - 2026-11-17

### 新增

- 新增授权渗透/安全审查入口，安全核验角色迁入 security

## 1.48.2 - 2026-11-17

### 新增

- 新增 web 插件收拢跨框架前端公共层

## 1.48.1 - 2026-11-17

### 修复

- 单测口径对齐 Boot 4.1 的 JUnit 6

### 文档

- 清除 living 文档墓碑句——dev 入口/design 目录退役注记改为现状表述

## 1.48.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.47.0 - 2026-11-17

### 新增

- qa 拆 qa-designer/auto-tester 落工具层权限 + 编排上下文纪律 + 编排设计参考

## 1.46.0 - 2026-11-17

### 新增

- guardian 过程守卫插件 + 全适配器观测日志埋点与 stdin 模拟测试

## 1.45.0 - 2026-11-17

### 新增

- 验收定稿聚合业务链路覆盖矩阵落 feature 基线 + 基线生命周期

## 1.44.0 - 2026-11-16

### 新增

- spec 目录镜像 requirements 层级，禁止平铺

## 1.43.0 - 2026-11-16

### 新增

- spec 决策 ID 与代码追溯——D 编号归属两层 spec

## 1.42.0 - 2026-11-16

### 新增

- spec 分两层——story 交付设计必产 + feature 共享基线

## 1.41.0 - 2026-11-16

### 新增

- 测试按受影响集跑，禁止小修全量重跑

## 1.40.0 - 2026-11-16

### 新增

- 测试设计前移为交付链环节

## 1.39.2 - 2026-11-16

### 新增

- Java 注释门去掉 @author/@date

## 1.39.1 - 2026-11-16

### 新增

- 需求文档文头统一为 YAML frontmatter

## 1.39.0 - 2026-11-16

### 新增

- 门控三态与交付汇总事实重验——SKIP 不等于 PASS，补 wip(uncertain) 中间态

## 1.38.0 - 2026-11-16

### 新增

- 补齐需规 story/feature 粒度判据与评审门

## 1.37.0 - 2026-11-15

### 新增

- 注释规范升级——C4 访问器豁免、S5 扩展 @Operation、新增 S7，登记 J29 注释门投影
- 补齐 AI 执行幻觉的确定性兜底——门禁健康探测/测试伴随提醒/仓库自检

## 1.36.1 - 2026-11-14

### 修复

- 规则原子性判据落地——一条 R 一个可独立失败的谓词，字段约束表一行一个约束维度

## 1.36.0 - 2026-11-14

### 新增

- 字段约束升为需求一等载体——story 增字段约束表，R 编号贯穿契约/DB/测试对账

## 1.35.0 - 2026-11-14

### 新增

- 新插件收录 84 品牌风格预设卡并接线 agile-dev UI 链

## 1.34.0 - 2026-11-13

### 新增

- 站内文件引用改用可跳转相对链接

## 1.33.3 - 2026-11-12

### 新增

- 补 AC/R 粒度与单源规则

## 1.33.2 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.33.1 - 2026-11-12

### 文档

- 待办与技术债记录格式对齐——详情四节、还完即删、台账只做索引

## 1.33.0 - 2026-11-12

### 文档

- quick 收尾补文档同步与固定收尾步骤

## 1.32.2 - 2026-11-12

### 文档

- AC 覆盖矩阵命令切到 nexusops-rules autotest ac（CLI ≥ 2.0.0）

## 1.32.1 - 2026-11-12

### 新增

- 前端测试场景设计与三方契约对账

## 1.32.0 - 2026-11-12

### 新增

- AC 追溯规范——层级标注+层级覆盖核对，接 nexusops-rules docs ac

## 1.31.1 - 2026-11-11

### 变更

- 清理 hook 适配器死代码与 hook-status 运行时残留

## 1.31.0 - 2026-11-11

### 新增

- 知识保鲜协议与漂移检测、模块知识卡片组、知识干预命令

### 修复

- hook 状态落点归 git 仓库根，时间改本地可读格式

### 变更

- feat(plugins)!: hooks 全部接入 nexusops-rules CLI，Python 引擎退役

## 1.30.0 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.29.2 - 2026-11-10

### 新增

- 知识库新增技术债台账与 DEBT 代码标记闭环

## 1.29.1 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.29.0 - 2026-11-10

### 新增

- 新增 /agile-dev:ui 设计入口，impeccable 默认参与 bootstrap
- 大批量任务按依赖波次并行并支持跨会话续接

## 1.28.8 - 2026-11-10

### 新增

- 新增架构理解与可视化方法论插件

## 1.28.7 - 2026-11-10

### 新增

- 收录设计迭代与检测 skill 并接入设计/前端 agent

## 1.28.6 - 2026-11-10

### 修复

- 收紧 DDD 四件套与 converter 判据

## 1.28.5 - 2026-11-10

### 新增

- 设计/评审补全浮层与确认交互，禁原生浏览器弹窗

## 1.28.4 - 2026-11-09

### 修复

- 统一 story 文件名为语义短标识，禁 ID 编号名

## 1.28.3 - 2026-11-07

### 新增

- 机器私有信息收口 workspace.local、记忆本地化与生成 rules 瘦身

## 1.28.2 - 2026-11-06

### 新增

- 新增 Java 注释门标准并接入交付链

## 1.28.1 - 2026-11-06

### 新增

- 度量工具接入审查与补测链，安装说明改团队镜像

## 1.28.0 - 2026-11-06

### 变更

- 手动入口回迁 command 形态，skill 只留模型/流程加载

## 1.27.0 - 2026-11-06

### 新增

- 新增 quick 轻量直做入口与节点×栈加载表

## 1.26.0 - 2026-11-05

### 新增

- dev 入口退役并入 director，新增大批量拆分与最小提交纪律

## 1.25.0 - 2026-11-05

### 新增

- command 入口全面退役，9 个编排入口全量迁手动触发 skill

## 1.24.3 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.24.2 - 2026-11-05

### 新增

- 前端目录规范改为 views/pages + 顶层共享，新增反模式十六

## 1.24.1 - 2026-11-04

### 新增

- 委派待确认点主会话逐条决策收账 + update 补齐文档文头/标识符/过程产物对账

## 1.24.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 1.23.3 - 2026-11-04

### 新增

- 测试代码纳入需求追踪——JUnit/Pytest/BDD/Vitest 用例带完整 ID；Python 注释纪律补齐

## 1.23.2 - 2026-11-04

### 新增

- 需求追踪覆盖前后端——前端注释门加 ID 尾注纪律；ADR/INV 文档定义处与代码引用同串，反搜可直达

## 1.23.1 - 2026-11-04

### 文档

- todo 文件命名统一日期前置——.claude/todo/<YYYYMMDD>-<slug>.md；根 TODO.md 与会话 todo 载体分工写清

## 1.23.0 - 2026-11-04

### 新增

- 需求追踪标识符体系与码表/注释/OpenAPI 纪律——story 发号带域前缀、AC/R/BR/INV/D 可解析、错误码按限界上下文拆枚举

## 1.22.1 - 2026-11-04

### 新增

- 交付链决策与风险由主会话逐条收账

### 文档

- Python 工具链改为强制 uv + ruff——撤销中立/推荐口径，python/autotest/project 三插件统一强制（禁新项目 poetry/pip/black/isort/flake8，存量必须迁移、迁移期只作临时过渡）；project:new/update 增加强制校验与『不设保留偏离』红线；python-testing 工具链小节与测试目录 per-file-ignores 同步；autotest 1.5.1→1.6.0

## 1.22.0 - 2026-11-04

### 新增

- python 插件升级为 FastAPI 服务端规范集并新增 python-developer 交付角色——python 2.0.0 七 skill（quality-gates 工程四道闸 ruff/mypy strict/pytest+coverage/import-linter+uv 锁与依赖门禁/Gate1-4/black 迁移、coding-method 类型优先与 FastAPI 分层落位与 30+ 陷阱、api-design pydantic 边界模型与统一错误结构、data-access SQLAlchemy 2.0 事务与 Alembic、async-runtime 禁同步阻塞与 timeout/TaskGroup、testing fixture 分层与事务回滚/契约测试、observability logging+structlog/trace_id/脱敏），原 python-formatting 并入 quality-gatse 的 legacy-black-migration；agile-dev 1.22.0 新增 python-developer 角色并接线 dev --stack python / director / architect / general-agent / qa / code-reviewer；project 1.7.0 新增 references/python.md 工程骨架标准；ainmm 1.22.0 initialize 按 FastAPI 填 Python Gate 与 python-pitfalls；code-review 1.5.0 新增 python-backend-review 审查信号；新增 ADR 固化仅覆盖 FastAPI 的裁定

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）

## 1.21.3 - 2026-11-04

### 新增

- devops 部署规范双架构与镜像源纪律对齐实战——架构敏感镜像变量 ${VAR:?} 守卫+部署脚本 uname -m 解析注入取代 :- 兜底（.env 禁配 *_IMAGE 行）/buildx 交叉构建模板（多平台必须 --push 禁 --load）/禁 Docker Hub 裸名与 # syntax= 指令/QEMU 静默降级识别与验证，Java·前端 Dockerfile 基础镜像 ARG 注入+alpine/pnpm musl 原生绑定补装，compose 模板镜像行改守卫形态，双架构触发词进双 SKILL description + 三开发 agent 接线摘要同步（devops 1.0.2→1.0.3 / agile-dev 1.21.2→1.21.3）

## 1.21.2 - 2026-11-04

### 新增

- 知识库载体重划三裁定——执行清单定根 TODO.md（任务清单/开发顺序禁落 docs/ 知识目录，specId 批次任务仍走工作空间）/ decisions 只收已拍板裁定（背景+被否备选判据，不收计划·状态·业务规则）/ 组三 design 退役（机制详设并入 architecture/<子系统>/<主题>.md 蓝图，新增 ui/ 前端呈现）+ update 对账新增 design 迁移与执行清单误放迁移提议 + ADR adr-20261104-todo-carrier-design-retire-ui + content-carriers 执行清单行（ainmm 1.20.1→1.21.0 / agile-dev 1.21.1→1.21.2）

## 1.21.1 - 2026-11-03

### 修复

- 知识库 ADR 改日期制命名 adr-YYYYMMDD-slug 不按序编号

## 1.21.0 - 2026-11-03

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 知识库产物落地三防线——载体分流禁单体大杂烩/文件名内容语义禁里程碑标签/退役仪式加正向沉淀对账（agile-dev 1.20.0→1.21.0 / ainmm 1.19.0→1.20.0）

## 1.20.0 - 2026-11-02

### 新增

- 知识库产物生命周期规约——spec 自包含详细设计/flows 触发校准/知识库准入三判据/待确认收纳工作空间/退役仪式 + 取舍理由去向分账不设决策分组 + update 落点约定形态对账（agile-dev 1.19.0→1.20.0 / ainmm 1.18.1→1.19.0）

## 1.19.0 - 2026-11-02

### 新增

- skill 交付链接线补全——java 专项/文档注解/前端防护进装配清单 + 审查门触达面对照 + 反模式十一接线检查（agile-dev 1.18.0→1.19.0 / java 1.9.0→1.9.1）

## 1.18.0 - 2026-10-30

### 新增

- DDD web→biz 签名口径 + converter 第一选择 + DTO 归位总表落进 skill（java 1.7.0→1.8.0 / agile-dev 1.17.0→1.18.0）

## 1.17.0 - 2026-10-30

### 新增

- 接口测试字段校验对账硬性化——注解→用例矩阵三态禁静默遗漏（autotest 1.3.0 / agile-dev 1.17.0）

## 1.16.0 - 2026-10-29

### 修复

- 生成文档引用项目内文件一律相对路径——跨机器不再死链（agile-dev 1.16.0 / ainmm 1.18.0 / code-review 1.3.0）

## 1.15.0 - 2026-10-29

### 新增

- 知识沉淀判断接进 agent 层——报告固定末节「学习事件候选」+命令收尾两路汇总（1.14.0→1.15.0）

## 1.14.0 - 2026-10-29

### 新增

- 现场清理/UI 测试自愈/观测上下文水位/director 升格判据（agile-dev 1.14.0 / autotest 1.2.0 / ainmm 1.17.0）

## 1.13.0 - 2026-10-29

### 变更

- tester 改名 qa 消歧（1.12.0→1.13.0）——security-tester 落位后泛化名不再具体

## 1.12.0 - 2026-10-29

### 新增

- 新增 security-tester 安全测试角色 + backend-security-coder 改名 security-developer（1.11.0→1.12.0）

## 1.11.0 - 2026-10-28

### 新增

- 新增授权渗透测试能力；backend-security-coder 归队 agile-dev

## 1.10.1 - 2026-10-24

### 修复

- 依赖清单 pytest→autotest——pytest 能力已整合进 autotest 插件，死依赖致加载报缺插件（1.10.0→1.10.1）

## 1.10.0 - 2026-10-23

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- autotest 整合优化收尾 + agile-dev tester 一体补测接入 autotest 体系（1.9.0→1.10.0）

## 1.9.0 - 2026-10-23

### 新增

- dev/director 增 --test 测试补全——tester 类型分层补测设计+general-agent 落码+tester 复核（1.8.0→1.9.0）

## 1.8.0 - 2026-10-22

### 新增

- dev 链 CRG 图谱调用落地修复——权限白名单+deferred 载入+主会话投喂（agile-dev 1.8.0 / code-review-graph 1.7.0 / ainmm 1.14.0）

## 1.7.0 - 2026-10-22

### 新增

- 三交付命令收尾统一挂知识沉淀判断——Self-Improving 五类学习事件+重复操作识别（1.6.0→1.7.0）

## 1.6.0 - 2026-10-22

### 新增

- vue 插件扩编 skill 矩阵——standards/state-management/performance/test 专项四件套 + 主 skill 挂专项指针 + pitfalls 补 8 条（storeToRefs/v-if vs v-show/immediate/懒加载/虚拟滚动/:deep/$patch 等）+ vue-developer 加载策略对齐（1.0.0→1.1.0）
- ainmm 观测加项目任务注册台账与 token 三维归集（1.10.0→1.11.0）
- design 链定稿需规改 epic-feature-story 三层产出（1.5.0→1.6.0）

### 文档

- lifeguard 需求文档 v2.2（spike 定案）+ 三 epic design.md 退役（锚点折叠入 _index）

## 1.5.0 - 2026-10-21

### 新增

- 技术-spec 必产落盘 + 全局架构篇两层体系（ainmm 1.7.0 / agile-dev 1.5.0 / project 1.1.0）

## 1.4.0 - 2026-10-21

### 新增

- yuque/mysql 迁官方 userConfig（1.1.0）+ B2 长尾第二轮——yuque/mysql plugin.json 声明 userConfig（token/password sensitive 进安全存储、host/port/database 带默认）+ .mcp.json env 切 ${user_config.*} 引用，validate 双过，README 配置节重写（存量 .env 用户面板重配一次；mysql 高级项仍进程环境透传），plugin-config.md 例子同步；ainmm norms/observation/self-improving 与 agile-dev product-reviewer/uiux-reviewer/product-spec-reviewer 六条 description 压机制枚举——ainmm 累计 1060→872（-18%）、agile-dev 1023→950（-7%），B8 全量关单、B2 长尾收官
- 接入 Vue 栈——vue 插件（方法论 skill + lint hook，1.0.0）+ agile-dev 第 13 角色 vue-developer（1.3.0→1.4.0）+ ainmm 栈检测扩 vue（1.4.0→1.5.0）

## 1.3.0 - 2026-10-21

### 新增

- B2 always-on 裁剪第一轮（三大户 -707 tok/会话）+ B5 debug eval 试点——java 1921→1400（删 6 个 description「覆盖」内容清单段，本就踩 skill-design 反模式「description 绝不总结内容」+压超长开头，触发词原样保留）、ainmm 1060→919（3 个 command 巨型 description 压半，执行细节归正文）、agile-dev 1023→978（3 个 command 链路枚举压缩）；debug 插件新增 evals 试点两用例（间歇性失败排查/栈帧根因分析，llm criteria + tool_used skill-fired 双评分器，跑的时机由用户定），.gitignore 排除 evals/results/
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.2.3 - 2026-10-20

### 新增

- 开发 agent 接线 devops:docker——镜像源环境事实入 skill，本地镜像优先+compose 兜底国内源 arm64

## 1.2.2 - 2026-10-20

### 变更

- 产出物拆分改为信号触发档位制——不预设规模、默认最粗够用档、升档零成本

## 1.2.1 - 2026-10-20

### 新增

- 产出物组织规范推广至接口契约与领域知识——真相源分层+按业务域拆分

## 1.2.0 - 2026-10-20

### 新增

- 数据模型产出组织规范——按业务域拆分+知识工程分层+空库不预铺迁移体系

### 变更

- ainmm init 命令改全拼 initialize——防同名命令触发冲突

## 1.1.0 - 2026-10-20

### 新增

- code-review 双 skill 合并重构为中文审查信号库 + 交付链审查收敛联动

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.17.0 - 2026-10-16

### 新增

- spec-reviewer 更名 product-spec-reviewer 并加使用前提；director 基建/配置类单点任务改 code-reviewer 单段自检（0.17.0）

## 0.16.0 - 2026-10-16

### 新增

- 新增 general-agent 兜底执行者，涉代码探索 agent 放开 MCP 访问（0.16.0）

## 0.15.0 - 2026-10-16

### 变更

- architect 纯化只做架构，业务规则四查归 product-reviewer，流程编排归命令（0.15.0）

## 0.14.1 - 2026-10-16

### 新增

- 收录 chrome-devtools-mcp 官方 MCP 插件（1.9.0）；立「引用优先自家收录版」规范 + agile-dev 裸名引用修复（0.14.1）

## 0.14.0 - 2026-10-16

### 新增

- accessibility-specialist 并入 uiux-reviewer 双模式（0.14.0）；立「skill 引用方向单向」硬规范（a11y 0.1.1 / incident 0.1.2）

## 0.13.0 - 2026-10-16

### 新增

- 评审角色重构与编排命令化，新增 uiux-reviewer（0.13.0）；product-design 判例库去耦（0.3.4）

## 0.9.2 - 2026-10-15

### 变更

- 4 skill+hook 收编为 docker/deploy 双 skill，references 按场景分子目录（0.2.0）

## 0.9.1 - 2026-10-15

### 变更

- autotest-loop 插件并入 jacoco 为 skill jacoco-autotest-loop（0.7.0）

## 0.9.0 - 2026-10-15

### 修复

- 修正 hooks-and-reporting 跨 skill 链接层级

### 变更

- skill 精简 8→5——合并接口开发链 + 补 4 份类型指引 + 陷阱骨架加深（0.6.0）
- a11y-audit-method 从 agile-dev 提取为独立插件（0.1.0）

## 0.8.5 - 2026-10-15

### 变更

- agent 机制规则改读项目 init 产物，去掉 ainmm-norms 运行时加载

## 0.8.4 - 2026-09-22

### 新增

- 既有插件 vendor skill 增补 + 撤 6 空插件 marketplace 注册

## 0.8.3 - 2026-08-29

### 修复

- 补齐角色 agent 对 marketplace 能力的接线断点——devops-engineer 接 devops 四 skill、security 防御清单进 java-developer/code-reviewer、tester 修 cases-e2e 引用失实并补用例推导 skill、PO 补 pm-prioritize

## 0.8.2 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.8.1 - 2026-08-23

### 新增

- 新增 REST API 设计原则 skill（0.6.0）

### 变更

- agent 引用清单更新随版本下发（0.8.1）——architect/java-developer 接入 java-api-design 与 db-design-migration

## 0.8.0 - 2026-08-23

### 新增

- dev 链引入两段式评审门——新增 spec-reviewer 角色（0.8.0）

## 0.7.0 - 2026-08-23

### 新增

- accessibility-specialist 补可执行审查清单——新增 a11y-audit-method skill（0.7.0）

## 0.6.0 - 2026-08-23

### 新增

- 新增 accessibility-specialist 可访问性深审角色，uiux-designer 借鉴优秀设计扩充（0.6.0）

## 0.5.0 - 2026-08-23

### 新增

- 11 角色 agent 内置加载纪律+产出前自查门+规范自查留痕（0.5.0）

## 0.4.0 - 2026-08-22

### 新增

- 10→11 人——新增 project-director 智能调度总入口（0.4.0）

### 修复

- 修复 agent skill 加载机制、死引用与加载触发

## 0.3.0 - 2026-08-12

### 变更

- 发布插件版本更新并完善TDD与代码审查文档

## 0.2.0 - 2026-08-12

### 新增

- 8→10 人——新增 product-manager + requirements-auditor，PO 拆管理调度

### 变更

- 砍掉 docs/ainmm-docs-contents.md，落点约定并入 AGENTS.md
- 移除feature-e2e-dev插件，迁移到agile-dev交付命令

## 0.1.0 - 2026-08-11

### 新增

- 新增敏捷团队角色 agent 集插件（8 人团队，独立可调）
