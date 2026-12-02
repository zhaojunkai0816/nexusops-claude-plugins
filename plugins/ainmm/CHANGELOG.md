# Changelog

`ainmm` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 project-rules 演进而来，早期版本段包含其时期记录。

## 6.7.1 - 2026-12-02

### 变更

- 按写作风格报告落地编排资产化与祈使句改写

## 6.7.0 - 2026-12-02

### 变更

- 知识文档与 todo/memory 骨架 CLI 化，删除债务台账与 lint-rules 索引
- 拆分 story 契约与交付设计，实现叙事移 DESIGN.md

## 6.6.1 - 2026-12-02

### 变更

- 水位状态行去掉每轮速率

## 6.6.0 - 2026-12-02

### 新增

- 水位状态行显示占用/窗口 tokens

## 6.5.0 - 2026-12-02

### 变更

- topics 文件名加日期前缀

## 6.4.0 - 2026-12-02

### 变更

- 删除文件清单型索引，hook 文档收敛为生命周期总览

## 6.3.2 - 2026-12-02

### 新增

- 新增交付卡结构机检 hook

### 文档

- 清理过时文档与失效引用

### 变更

- 删除知识库脚手架脚本，骨架回归 references

## 6.3.1 - 2026-12-02

### 变更

- refactor(ainmm)!: 观测命令更名 nexusops-observability，台账迁 ~/.nexusops/observation

## 6.3.0 - 2026-12-02

### 变更

- 观测三件套下沉 nexusops-obs，台账改全局

## 6.2.0 - 2026-12-02

### 变更

- refactor(markdown)!: 引擎下沉 nexusops-plugins md，删除 markdown 插件
- harness / eval / memory 检查下沉 nexusops-insight
- 知识库引擎下沉 nexusops-knowledge

## 6.1.2 - 2026-12-02

### 变更

- 环境体检收口 insight CLI、修 memory-fresh 假阳性、hook 启动器合一

## 6.1.1 - 2026-12-02

### 修复

- 溯源脚本随门禁安装器落项目 scripts/，修 git hook 取不到插件根

## 6.1.0 - 2026-12-02

### 新增

- 预设分发与消费模板迁移，补 AC 变异门骨架

## 6.0.1 - 2026-12-01

### 文档

- 同步 autotest CLI 命令改名到各插件文档

### 变更

- wt/mod-cleanup 合入 dev（mod 形态收敛：删面板类，ainmm 只留水位与观测采集）
- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令

## 6.0.0 - 2026-11-30

### 变更

- refactor(ainmm)!: 知识库唯一入口 docs/README.md、去逐目录 README；docs 子系统迁 Python
- refactor(mod)!: 收敛 mod 形态——删面板类，ainmm 只留水位与观测采集

## 5.0.0 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 4.3.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 4.3.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 4.2.0 - 2026-11-30

### 变更

- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 4.1.0 - 2026-11-28

### 新增

- 产物模板独立成 cp 源 + docs 索引自动刷新——debt/adr/memory 模板抽 references、knowledge 增 PostToolUse hook 写入即刷索引、commit-gate 加 docs index --check 兜底

## 4.0.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 5 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、机制解释收割 RATIONALE 23 节、双真相源收束

## 4.0.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 4.0.0 - 2026-11-28

### 变更

- feat(ainmm,project)!: 删除 init 执行 agent，/project:new 直接加载 ainmm-init skill

## 3.1.0 - 2026-11-28

### 变更

- feat(agile-dev,refactor,security,rules)!: 编排协议收口到 skill、学习事件末节去重；审查员更名 spec-compliance-reviewer

## 3.0.0 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 2.0.2 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 2.0.1 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位

## 2.0.0 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.85.0 - 2026-11-27

### 新增

- 知识库删 data-model，需求流内容归 product-design，补 audit 入口

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest

## 1.84.1 - 2026-11-27

### 文档

- services 收紧为只写承诺不写清单

## 1.84.0 - 2026-11-27

### 变更

- 知识库词表删 ops/infrastructure，troubleshooting 升为一等目录，明确 SOP 形成时机

## 1.83.3 - 2026-11-25

### 修复

- 补主动清理口径——EnterWorktree 收尾调 ExitWorktree，合并后删分支

## 1.83.2 - 2026-11-24

### 文档

- 登记 debt 索引生成段机检口径

## 1.83.1 - 2026-11-24

### 修复

- TASKS 随交付卡入库；修正 ainmm 技术债模板与生成索引口径

## 1.83.0 - 2026-11-24

### 修复

- TASKS 与 review patch 归入交付卡目录

## 1.82.0 - 2026-11-24

### 新增

- initialize 默认开启提交溯源并补 update 对账

## 1.81.0 - 2026-11-24

### 新增

- update 新增退役契约对账与旧口径机检

## 1.80.1 - 2026-11-24

### 修复

- 资产重复扫描补近似匹配与双模型口径

## 1.80.0 - 2026-11-24

### 新增

- 新增需求与 spec 资产重复扫描

## 1.79.0 - 2026-11-24

### 新增

- 新增上下文分层规范并接入 eval 与提交门禁

## 1.78.0 - 2026-11-24

### 新增

- 新增 Go 服务端/CLI/worker 技能插件与 go-developer 交付角色

## 1.77.1 - 2026-11-24

### 新增

- 脚本入口补跨平台约束；仓库新增脚本规范与校验

## 1.77.0 - 2026-11-24

### 新增

- 常用操作规范改为脚本入口，禁止裸命令兜底

## 1.76.1 - 2026-11-24

### 新增

- 交付工作空间固定名 md 统一大写并补 ainmm update 旧名迁移

## 1.76.0 - 2026-11-23

### 新增

- 上下文骨架新增工作树隔离规范

## 1.75.1 - 2026-11-23

### 文档

- 收口 living 文档墓碑句与跨插件重复表述

## 1.75.0 - 2026-11-23

### 变更

- 性能测试改为专项活动
- 性能测试专项化同步升版

## 1.74.4 - 2026-11-23

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

### 变更

- Gate 术语收口同步升版

## 1.74.3 - 2026-11-23

### 变更

- 测试设计与变异门方法论收口到 autotest

## 1.74.2 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

## 1.74.1 - 2026-11-23

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.74.0 - 2026-11-21

### 新增

- 固化两区制与 memory 写入检查（draft→转正 + fail-open 去重）
- 全量插件补全 CHANGELOG 并接线发版维护
- 提交署名政策原生放行 + 双层溯源接线（ainmm 1.74.0）

### 修复

- 知识候选提醒按当前项目过滤且同日最多一次

## 1.73.0 - 2026-11-21

### 新增

- 领域术语表载体与 glossary 免深度契约（1.73.0）

## 1.71.0 - 2026-11-21

### 新增

- 长作业可续跑账本 job-ledger.py（knowledge/eval 接线）

## 1.70.0 - 2026-11-21

### 新增

- 任务收尾 outcome 自报信号链（§4B 聚合 + disputed 存疑候选）

## 1.69.0 - 2026-11-21

### 新增

- 知识条目 git 轴新鲜度 doc-freshness.py（对象轴 possibly_stale）

## 1.68.0 - 2026-11-21

### 新增

- 观测报告长清单注入预算压行降级（--budget）

## 1.67.0 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.66.0 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.65.9 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.65.8 - 2026-11-20

### 文档

- 拆分 hook/mod 细节到 observability reference

## 1.65.7 - 2026-11-20

### 文档

- 收敛上下文载体重复并修正配置模板格式

## 1.65.6 - 2026-11-20

### 文档

- 收紧 skill description 并补充列表预算方法论

## 1.65.5 - 2026-11-20

### 新增

- 增加记忆保鲜探测
- 指令加载遥测、知识候选提醒、会话收尾与写冲突提示

### 修复

- 导出 nexusops-rules env 并清理死变量
- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 瘦身 Stop 与 SessionStart 重复探测

## 1.65.4 - 2026-11-19

### 修复

- 交付工作空间收进 .claude/delivery

## 1.65.3 - 2026-11-18

### 新增

- 统一交付工作空间与决策台账

## 1.65.2 - 2026-11-18

### 新增

- 收口派生现状文档并统一技术债 ID

### 文档

- 接入 CLI 7.1.0 正文可读性机检

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.65.1 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.65.0 - 2026-11-18

### 新增

- 立文档可读性标准并拆分知识方法论 reference
- 版本纪律改为 Unreleased 累积与发版提交锚点

## 1.64.2 - 2026-11-18

### 新增

- ainmm-knowledge 放开模型调用并收窄 description

## 1.64.1 - 2026-11-18

### 修复

- 知识库方法论改为直接 Read references，修正 Skill 加载误用

## 1.64.0 - 2026-11-18

### 新增

- 知识库整理入口支持一条命令全库审计与重构

## 1.63.0 - 2026-11-18

### 新增

- 统一产出物落点，报告收进 .claude/reports/<插件>/

### 变更

- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.62.0 - 2026-11-18

### 新增

- 目录 README 固定两段式，索引按 ## 索引 段生成

## 1.61.0 - 2026-11-18

### 新增

- 索引只做路由，逐文件枚举交生成器与机检

## 1.60.1 - 2026-11-17

### 修复

- 架构文档生产收口到 architecture 方法论入口

## 1.60.0 - 2026-11-17

### 新增

- 新增 Gate6 AC 样例变异门与敏感单元自审确认

## 1.59.0 - 2026-11-17

### 新增

- 新增 /ainmm:clean 文档生命周期 GC 并合并 ADR 族谱

## 1.58.2 - 2026-11-17

### 新增

- 规则 ID 全拼化（repo-*）与统一 ignore 豁免

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.58.1 - 2026-11-17

### 变更

- originSessionId 取值统一走 nexusops-rules session-id

## 1.58.0 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式
- 编排 command 交互三件套与 AskUserQuestion 纪律

### 变更

- 交互体验约定落地 5 插件 minor bump

## 1.57.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.57.0 - 2026-11-17

### 新增

- 知识库文头统一三键信封 + 固定英文状态 + ID 全小写

## 1.56.1 - 2026-11-17

### 新增

- 新增 web 插件收拢跨框架前端公共层

## 1.56.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.55.0 - 2026-11-17

### 新增

- 墓碑句防线落地——repo-lint R13 + ainmm 保鲜条款 + autotest 存量清理

## 1.54.1 - 2026-11-16

### 变更

- 登记 D21 spec 镜像目录规则并同步消费侧

## 1.54.0 - 2026-11-16

### 新增

- spec 目录镜像 requirements 层级，禁止平铺

## 1.53.0 - 2026-11-16

### 新增

- spec 决策 ID 与代码追溯——D 编号归属两层 spec

## 1.52.0 - 2026-11-16

### 新增

- spec 分两层——story 交付设计必产 + feature 共享基线

## 1.51.2 - 2026-11-16

### 变更

- 移除 Knife4j 兼容路线，接口文档统一 springdoc 3.2

## 1.51.1 - 2026-11-16

### 变更

- 移除废弃的 DOC_AUTHOR 署名 KEY

## 1.51.0 - 2026-11-16

### 新增

- 测试按受影响集跑，禁止小修全量重跑

## 1.50.1 - 2026-11-16

### 新增

- Java 注释门去掉 @author/@date

### 文档

- 临终托管 story 文件名去里程碑词，同步全仓引用

## 1.50.0 - 2026-11-16

### 新增

- 知识编译对标落地——知识检索协议、R11/R12 知识资产对账与 update 语义评审

## 1.49.0 - 2026-11-14

### 新增

- 字段约束升为需求一等载体——story 增字段约束表，R 编号贯穿契约/DB/测试对账

## 1.48.0 - 2026-11-14

### 新增

- debug 两 case 加难复测（判别力纪律）+ vue 可测试性锚点镜像 case + eval 结果中央归档约定 .claude/eval/
- 观测全记录与缺口对齐 1.48.0——隐私聚合红线退役（ADR-20261114）：全工具 PostToolUse 采集（bash-post/tool-post + err 尽力判定）+ 全记录明细库 detail-YYYYMM.jsonl（prompt 明文与完整工具输入，AINMM_OBS_FULL 可退回）+ head= git 快照产出归因（§5D/§5A commit 列）+ 台账月分片归档 + Stop 统计提炼器 obs-distill（三类确定性候选，确认制不自动落盘；haiku 语义默认关）；对照分析与挂起项见 docs/topics/observation-full-capture-and-gaps.md

### 修复

- eval 超时预算纪律——重插件链式加载提 timeout 900s + eval-report 整臂全异常标 Δ 无效

## 1.47.0 - 2026-11-14

### 新增

- 观测 harness 清单快照采集 + §5C 常驻成本榜（/ainmm:eval 代理信号的数据侧）1.47.0

## 1.46.0 - 2026-11-14

### 新增

- 新增 /ainmm:eval harness 效果评估入口（update 姊妹：skills 两臂真 Δ + rules 代理信号 + 静态质量门，eval-report.py 确定性汇总）1.46.0

## 1.45.1 - 2026-11-13

### 新增

- 版本管理去掉必打 tag，CLI 收敛为可选推导与校验

## 1.45.0 - 2026-11-13

### 新增

- 初始化一键串起骨架与上下文，并禁止初始化阶段写业务代码

## 1.44.0 - 2026-11-13

### 新增

- project.local KEY 去掉组织品牌前缀

## 1.43.0 - 2026-11-13

### 新增

- 站内文件引用改用可跳转相对链接

## 1.42.1 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.42.0 - 2026-11-12

### 文档

- 待办与技术债记录格式对齐——详情四节、还完即删、台账只做索引

## 1.41.1 - 2026-11-12

### 文档

- AC 覆盖矩阵命令切到 nexusops-rules autotest ac（CLI ≥ 2.0.0）

## 1.41.0 - 2026-11-12

### 新增

- 新增 /ainmm:autotest 覆盖率驱动的自动化测试补全入口

## 1.40.1 - 2026-11-12

### 文档

- 带 hook 插件改为项目级启用，初始化自动补装

## 1.40.0 - 2026-11-11

### 新增

- SessionStart 环境体检接线——doctor env hook（全绿静默，缺失注入提示）

### 文档

- 提示词瘦身——门禁判定细节收敛为 nexusops-rules explain 指针

## 1.39.0 - 2026-11-11

### 变更

- feat(ainmm)!: 知识库工具收编 nexusops-rules docs——索引派生化与保鲜漂移检测迁 CLI

## 1.38.0 - 2026-11-11

### 变更

- feat(ainmm)!: 版本门禁与发版推导收编 nexusops-rules CLI，项目内版本脚本退役

## 1.37.0 - 2026-11-11

### 变更

- feat(plugins)!: hooks 全部接入 nexusops-rules CLI，Python 引擎退役

## 1.36.2 - 2026-11-11

### 修复

- 版本门禁要求版本声明与 CHANGELOG 同时更新

## 1.36.1 - 2026-11-11

### 修复

- 版本门禁只认已有清单文件的内容变更

## 1.36.0 - 2026-11-11

### 新增

- initialize 生成项目级 PREREQUISITES 环境预装清单

### 文档

- 知识库规范例外收敛为两项，多模块落位改为规则非例外

## 1.35.3 - 2026-11-11

### 新增

- 知识库规范改为目标态结构——既有布局强制迁移，不沿用自造结构

## 1.35.2 - 2026-11-11

### 新增

- 知识保鲜协议与漂移检测、模块知识卡片组、知识干预命令
- 知识库自测构建——保鲜协议落派生文档 + doc_drift 排除/未纳管开关

## 1.35.1 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.35.0 - 2026-11-10

### 新增

- 知识库新增技术债台账与 DEBT 代码标记闭环

## 1.34.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.34.0 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.33.0 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.32.1 - 2026-11-09

### 修复

- 统一 story 文件名为语义短标识，禁 ID 编号名

## 1.32.0 - 2026-11-09

### 新增

- update 对账历史版本机制升级

## 1.31.0 - 2026-11-09

### 新增

- 版本管理改由 AI 直接决定，新增发版推导脚本

## 1.30.0 - 2026-11-09

### 新增

- 知识库文头记决策人、字段去重与引用卫生

## 1.29.0 - 2026-11-09

### 新增

- 过期 .gitkeep 占位自动清理（SessionStart/Stop hook）

## 1.28.0 - 2026-11-09

### 修复

- 全链 Windows 兼容——shell 形式调用 + python 解释器解析链 + mod 探测

## 1.27.0 - 2026-11-07

### 新增

- update 入口 command 退役,收敛为 setup/doctor

## 1.26.0 - 2026-11-07

### 新增

- 机器私有信息收口 workspace.local、记忆本地化与生成 rules 瘦身

## 1.25.2 - 2026-11-06

### 新增

- 新增 Java 注释门标准并接入交付链

## 1.25.1 - 2026-11-06

### 变更

- known-bad-patterns 拆常驻红线层与完整判例

## 1.25.0 - 2026-11-06

### 新增

- dev 入口退役并入 director，新增大批量拆分与最小提交纪律

### 变更

- 手动入口回迁 command 形态，skill 只留模型/流程加载

## 1.24.0 - 2026-11-05

### 新增

- command 入口全面退役，9 个编排入口全量迁手动触发 skill

## 1.23.2 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.23.1 - 2026-11-04

### 新增

- 委派待确认点主会话逐条决策收账 + update 补齐文档文头/标识符/过程产物对账

## 1.23.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 1.22.3 - 2026-11-04

### 文档

- todo 文件命名统一日期前置——.claude/todo/<YYYYMMDD>-<slug>.md；根 TODO.md 与会话 todo 载体分工写清

## 1.22.2 - 2026-11-04

### 新增

- 需求追踪标识符体系与码表/注释/OpenAPI 纪律——story 发号带域前缀、AC/R/BR/INV/D 可解析、错误码按限界上下文拆枚举

## 1.22.1 - 2026-11-04

### 新增

- 交付链决策与风险由主会话逐条收账

## 1.22.0 - 2026-11-04

### 新增

- python 插件升级为 FastAPI 服务端规范集并新增 python-developer 交付角色——python 2.0.0 七 skill（quality-gates 工程四道闸 ruff/mypy strict/pytest+coverage/import-linter+uv 锁与依赖门禁/Gate1-4/black 迁移、coding-method 类型优先与 FastAPI 分层落位与 30+ 陷阱、api-design pydantic 边界模型与统一错误结构、data-access SQLAlchemy 2.0 事务与 Alembic、async-runtime 禁同步阻塞与 timeout/TaskGroup、testing fixture 分层与事务回滚/契约测试、observability logging+structlog/trace_id/脱敏），原 python-formatting 并入 quality-gatse 的 legacy-black-migration；agile-dev 1.22.0 新增 python-developer 角色并接线 dev --stack python / director / architect / general-agent / qa / code-reviewer；project 1.7.0 新增 references/python.md 工程骨架标准；ainmm 1.22.0 initialize 按 FastAPI 填 Python Gate 与 python-pitfalls；code-review 1.5.0 新增 python-backend-review 审查信号；新增 ADR 固化仅覆盖 FastAPI 的裁定

## 1.21.2 - 2026-11-04

### 变更

- 反模式十四存量修复——三个必读 reference 并回 SKILL.md 本体（ainmm-self-improving 206 行/ainmm-observation 224 行/autotest-loop-cli 132 行，单场景 skill 必读内容不再拆 reference：references/ 目录删除，SKILL.md 单文件自包含，合并时去骨架重复段 + 借鉴归属字样按反模式十二退 README）+ 8 处跨文件链接同步（ainmm README/update 命令/update-checklist/initialize 命令/ainmm-guide process-areas、autotest README/autotest-loop SKILL.md）+ ainmm 1.21.1→1.21.2 / autotest 1.5.0→1.5.1

## 1.21.1 - 2026-11-04

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）
- 外部开源借鉴引用退出描述只留 README——ainmm/code-review/lucide-icons/modern-web-app/webapp-testing 五插件 description 去「借鉴/衍生自/复制自」归属字样（描述是触发面，归属是纯污染；出处均已在各自插件 README 保留），known-bad-patterns 反模式十二边界同步收紧（借鉴引用只放插件 README，description 不写），五插件 bump（ainmm 1.21.0→1.21.1 / code-review 1.4.0→1.4.1 / lucide-icons·modern-web-app 0.1.0→0.1.1 / webapp-testing 1.0.0→1.0.1）

## 1.21.0 - 2026-11-04

### 新增

- 知识库载体重划三裁定——执行清单定根 TODO.md（任务清单/开发顺序禁落 docs/ 知识目录，specId 批次任务仍走工作空间）/ decisions 只收已拍板裁定（背景+被否备选判据，不收计划·状态·业务规则）/ 组三 design 退役（机制详设并入 architecture/<子系统>/<主题>.md 蓝图，新增 ui/ 前端呈现）+ update 对账新增 design 迁移与执行清单误放迁移提议 + ADR adr-20261104-todo-carrier-design-retire-ui + content-carriers 执行清单行（ainmm 1.20.1→1.21.0 / agile-dev 1.21.1→1.21.2）

## 1.20.1 - 2026-11-03

### 修复

- 知识库 ADR 改日期制命名 adr-YYYYMMDD-slug 不按序编号

## 1.20.0 - 2026-11-03

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 知识库产物落地三防线——载体分流禁单体大杂烩/文件名内容语义禁里程碑标签/退役仪式加正向沉淀对账（agile-dev 1.20.0→1.21.0 / ainmm 1.19.0→1.20.0）

### 修复

- commands/references 迁插件根 references 修 validator frontmatter 警告 + 根 LICENSE 专有声明（32 插件 LICENSE 警告一并清，commands/ 子目录散 md 不再被当命令扫描）

## 1.19.0 - 2026-11-02

### 新增

- 知识库产物生命周期规约——spec 自包含详细设计/flows 触发校准/知识库准入三判据/待确认收纳工作空间/退役仪式 + 取舍理由去向分账不设决策分组 + update 落点约定形态对账（agile-dev 1.19.0→1.20.0 / ainmm 1.18.1→1.19.0）

## 1.18.1 - 2026-10-30

### 新增

- 版本管理技能三层一体——changelog 插件并入 + 提交规范收编 + AI 时代版本纪律（1.17.0→1.18.0）
- 敏感信息禁令进版本管理——提交信息与代码注释同禁凭据进 git 历史（1.18.0→1.18.1）

## 1.18.0 - 2026-10-29

### 修复

- 生成文档引用项目内文件一律相对路径——跨机器不再死链（agile-dev 1.16.0 / ainmm 1.18.0 / code-review 1.3.0）

## 1.17.0 - 2026-10-29

### 新增

- 现场清理/UI 测试自愈/观测上下文水位/director 升格判据（agile-dev 1.14.0 / autotest 1.2.0 / ainmm 1.17.0）

## 1.16.0 - 2026-10-29

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- autotest 整合优化收尾 + agile-dev tester 一体补测接入 autotest 体系（1.9.0→1.10.0）
- AGENTS.md 红线新增「提交最小化」——禁夹带无关改动（1.15.0→1.16.0）

## 1.15.0 - 2026-10-23

### 新增

- ainmm-knowledge 增补 SOP 知识类型——组三新增 sop/ 独立目录与 ops/ 分职责（ops 写系统是什么：环境/拓扑/配置语义；sop 写人怎么做：前置条件→步骤→确认点→完成判据→异常/回退，系统操作+团队流程统一落 sop/）+ 知识地图查设计/走流程双路径 + 反向填实命令线索 + 触发词与 norms 边界（1.14.0→1.15.0）

## 1.14.0 - 2026-10-22

### 新增

- dev 链 CRG 图谱调用落地修复——权限白名单+deferred 载入+主会话投喂（agile-dev 1.8.0 / code-review-graph 1.7.0 / ainmm 1.14.0）

## 1.13.0 - 2026-10-22

### 新增

- ainmm lifeguard 全量落地——F1 水位仪表 + F2 临终托管 + F3 收束卡 + S8 压缩随行（1.12.0→1.13.0）

### 文档

- README 补「上手：任务台账与 token 视图」——自动采集说明 + 项目/任务/agent 三维查询 SQL + 已知缝隙（CLI 装机文本台账停更，--project 视图待 schema 同步）

## 1.12.0 - 2026-10-22

### 新增

- ainmm 加 lifeguard 会话要点引擎（F0）+ deny 形状实测修正（1.11.0→1.12.0）

## 1.11.0 - 2026-10-22

### 新增

- ainmm 观测加项目任务注册台账与 token 三维归集（1.10.0→1.11.0）

## 1.10.0 - 2026-10-22

### 新增

- ainmm 观测加 [停止] 按钮与对话窗附着操作块（1.9.0→1.10.0）

## 1.9.0 - 2026-10-22

### 新增

- ainmm 观测加 /ainmm-report 快捷入口——mod 侧栏观测面板（1.8.0→1.9.0）

## 1.8.0 - 2026-10-22

### 新增

- ainmm 观测接入独立 CLI nexusops-obs——采集/报告入口自动转发（未装回退，1.7.0→1.8.0）

## 1.7.0 - 2026-10-21

### 新增

- 技术-spec 必产落盘 + 全局架构篇两层体系（ainmm 1.7.0 / agile-dev 1.5.0 / project 1.1.0）

## 1.6.0 - 2026-10-21

### 新增

- 观测采集升级——ainmm 加 mod 进程内补采层（1.5.0→1.6.0）

## 1.5.0 - 2026-10-21

### 新增

- yuque/mysql 迁官方 userConfig（1.1.0）+ B2 长尾第二轮——yuque/mysql plugin.json 声明 userConfig（token/password sensitive 进安全存储、host/port/database 带默认）+ .mcp.json env 切 ${user_config.*} 引用，validate 双过，README 配置节重写（存量 .env 用户面板重配一次；mysql 高级项仍进程环境透传），plugin-config.md 例子同步；ainmm norms/observation/self-improving 与 agile-dev product-reviewer/uiux-reviewer/product-spec-reviewer 六条 description 压机制枚举——ainmm 累计 1060→872（-18%）、agile-dev 1023→950（-7%），B8 全量关单、B2 长尾收官
- 接入 Vue 栈——vue 插件（方法论 skill + lint hook，1.0.0）+ agile-dev 第 13 角色 vue-developer（1.3.0→1.4.0）+ ainmm 栈检测扩 vue（1.4.0→1.5.0）

## 1.4.0 - 2026-10-21

### 新增

- CLAUDE.md 合并退役——项目指令单真相源 AGENTS.md（裁定 2026-10-21 一律删不留任何形态：独有通用内容并 AGENTS.md 对应段、Claude 专属移 .claude/rules/）；本仓删 CLAUDE.md（漂移差异先行合并）、ainmm update/reorg 改合并退役判定并加 prompt-audit//context 体检建议、pytest 硬编码项目约定引用删除、5 处「项目 CLAUDE.md」措辞双认、README 增消费侧上下文成本控制节并去个人绝对路径——官方文档优化待办 N1/N2/N4/N5 落地
- monorepo 形态支持——多模块形态三分支（single/multi 工作区/monorepo：pnpm-workspace·根 package.json workspaces·lerna/turbo·根 pom 多 modules·go.work·apps/packages/services 布局，判定口径=模块是否独立 git 仓）；initialize 2.5/2.6/步骤3 增模块级 <module>/AGENTS.md 薄版（~30-60 行嵌套按需加载，默认不建用户确认后生成）+ 仓库布局表行对象分变体 + verification-gates 按模块限定填实（mvn -pl/pnpm --filter）+ CRG monorepo 走 single（repo_root=仓根）；update/checklist 增模块清单漂移对账与 CRG 形态对账；general-docs-layout 落位节扩两变体+模块级模板、context-template/README/SKILL/plugin.json 描述同步（marketplace 逐字一致过 manifest-check）——官方 large-codebases.md 嵌套指令机制，N3 落地
- B2 always-on 裁剪第一轮（三大户 -707 tok/会话）+ B5 debug eval 试点——java 1921→1400（删 6 个 description「覆盖」内容清单段，本就踩 skill-design 反模式「description 绝不总结内容」+压超长开头，触发词原样保留）、ainmm 1060→919（3 个 command 巨型 description 压半，执行细节归正文）、agile-dev 1023→978（3 个 command 链路枚举压缩）；debug 插件新增 evals 试点两用例（间歇性失败排查/栈帧根因分析，llm criteria + tool_used skill-fired 双评分器，跑的时机由用户定），.gitignore 排除 evals/results/
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.3.3 - 2026-10-20

### 变更

- 产出物拆分改为信号触发档位制——不预设规模、默认最粗够用档、升档零成本

## 1.3.2 - 2026-10-20

### 新增

- 产出物组织规范推广至接口契约与领域知识——真相源分层+按业务域拆分

## 1.3.1 - 2026-10-20

### 新增

- 数据模型产出组织规范——按业务域拆分+知识工程分层+空库不预铺迁移体系

## 1.3.0 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩
- ainmm init 命令改全拼 initialize——防同名命令触发冲突

## 1.2.0 - 2026-10-20

### 变更

- ainmm skill 体系按 skill-design 方法论重构——知识库建设既有优先+证据驱动

## 1.1.0 - 2026-10-20

### 新增

- code-review 双 skill 合并重构为中文审查信号库 + 交付链审查收敛联动

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.17.0 - 2026-10-19

### 新增

- ainmm-docs 扩展为 ainmm-knowledge 知识库建设 skill（0.17.0）

## 0.16.0 - 2026-10-15

### 新增

- self-improving 补操作固化两型升维——重复操作 ≥3 次固化项目 skill/hook，零新载体改零新知识载体，通用操作提议进插件库 + 固化效果对账（0.16.0）

## 0.15.1 - 2026-10-15

### 文档

- ainmm-norms 定位为 init 生成模板与主会话协作规范，agent 不再运行时加载

## 0.15.0 - 2026-10-15

### 新增

- CRG 使用手册 skill + ainmm 代码探索规范与接入/补全模块

## 0.14.0 - 2026-10-15

### 新增

- 观测闭环 v2 重做——采集补四缺口 + 确定性报告脚本（0.14.0）

## 0.13.0 - 2026-10-15

### 新增

- 新增 ainmm-self-improving skill（Self-Improving 持续学习闭环）

## 0.12.0 - 2026-09-22

### 变更

- 还原 docs/norms/versioning 三 skill 拆分，可选模块用户确认后按需调用，非全员 skill 禁自动加载（0.12.0）

## 0.11.1 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.11.0 - 2026-08-22

### 新增

- 观测从 per-project 脚手架重构为插件级 hook + 全局台账（0.11.0）

## 0.10.0 - 2026-08-22

### 新增

- 新增 AI 署名 commit-msg 门禁脚本，init/update 增旧扁平 hooks 格式体检（0.10.0）

### 修复

- 修复 agent skill 加载机制、死引用与加载触发
- obs-capture.sh heredoc 吞 stdin 致观测日志恒空
- 观测 hooks 模板改嵌套结构，修 settings.json 解析失败

## 0.9.0 - 2026-08-12

### 新增

- 新增 reorg 老项目结构重组命令（0.9.0）

### 变更

- 移除feature-e2e-dev插件，迁移到agile-dev交付命令

## 0.8.0 - 2026-08-12

### 新增

- 新增 pom 版本一致性门禁，版本规范改单真相源
- 新增自进化观测闭环 + 拆出 ainmm-norms skill（0.8.0）

## 0.7.0 - 2026-08-11

### 新增

- Gate 按栈拆到 java/react + 版本管理纳入规范

## 0.6.0 - 2026-08-11

### 变更

- 去除对 feature-e2e-dev 的引用（层级倒置）
- 砍掉 docs/ainmm-docs-contents.md，落点约定并入 AGENTS.md

## 0.5.0 - 2026-08-11

### 新增

- init 产陷阱三层结构（rules 红线索引 + .claude/pitfalls/ 全集按需读）

## 0.4.0 - 2026-08-11

### 新增

- verification-gates 加 Gate0 提交前门禁
- Gate0 脚本通用化 + 补浏览器扩展（manifest.json）接入说明

### 变更

- Gate0 分前端/Java后端分别介绍 + 参考脚本归档 scripts/
- 技术栈陷阱从 ainmm 挪到各栈插件

## 0.3.0 - 2026-07-30

### 变更

- skill 改名 ainmm-guide + 修悬空引用 + 删 versioning + kbp 按技术栈拆分
- bump 版本到 0.3.0 并打通 ainmm-feature-e2e-dev 协作闭环

## 0.2.0 - 2026-07-29

### 新增

- add init skill, update docs and plugin descriptions
- 重构为2个command+1个三合一skill，扩充init能力并新增update

### 文档

- 批量精简各插件与市场的描述文案，新增pytest单元测试skill文档
- 为所有技能文档新增user-invocable: false配置

### 变更

- 移除项目本地rules依赖，改用插件skill加载规则
- 替换微信通知插件为Bark通知插件，更新文档与配置
- 完成 java-coding/react-coding 插件重命名与迁移
- 重命名 feature-e2e-dev 命令为 start、crg-auto-update 插件为 code-review-graph
- 删除过时 memory、清理 daemon 旧 hook 残留与死引用

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
