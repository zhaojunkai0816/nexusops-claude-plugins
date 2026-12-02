# Changelog

`project` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 3.2.0 - 2026-12-02

### 新增

- 预设分发与消费模板迁移，补 AC 变异门骨架

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(insight)!: code-quality 改调 nexusops-insight，删除 vendored metrics-cli

## 3.1.2 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 3.1.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 3.1.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 3.0.2 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 2 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、版本基线确认动作唯一化到 SKILL 步骤 2、墓碑句判类修复、scripts 模板对齐 Checklist、机制解释收割 RATIONALE 5 节

## 3.0.1 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 3.0.0 - 2026-11-28

### 变更

- feat(ainmm,project)!: 删除 init 执行 agent，/project:new 直接加载 ainmm-init skill

## 2.0.0 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.22.2 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 1.22.1 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位

## 1.22.0 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.21.0 - 2026-11-27

### 新增

- 知识库删 data-model，需求流内容归 product-design，补 audit 入口

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest

## 1.20.2 - 2026-11-27

### 文档

- 注释语义项同步到 S1–S8

## 1.20.1 - 2026-11-25

### 文档

- 登记 doctor gate 注释门旧基线机检

## 1.20.0 - 2026-11-24

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- 新增 Go 服务端/CLI/worker 技能插件与 go-developer 交付角色

## 1.19.2 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.19.1 - 2026-11-20

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

## 1.19.0 - 2026-11-18

### 新增

- 设计令牌单一真相与设计红线 lint 化

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer

## 1.18.2 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.18.1 - 2026-11-17

### 修复

- 架构文档生产收口到 architecture 方法论入口

## 1.18.0 - 2026-11-17

### 新增

- autotest 标准补齐通用测试框架

## 1.17.0 - 2026-11-17

### 新增

- 模板版本化与 autotest 条目补齐

## 1.16.4 - 2026-11-17

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.16.3 - 2026-11-17

### 新增

- 统一配置读取入口 nexusops-rules config + 载体统一漏项收口

## 1.16.2 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.16.1 - 2026-11-16

### 变更

- 移除 Knife4j 兼容路线，接口文档统一 springdoc 3.2

## 1.16.0 - 2026-11-16

### 新增

- 模板脚手架抽离与 Java 基线切 Spring Boot 4.1

## 1.15.1 - 2026-11-16

### 新增

- 注释规范升级——C4 访问器豁免、S5 扩展 @Operation、新增 S7，登记 J29 注释门投影
- Java 注释门去掉 @author/@date

## 1.15.0 - 2026-11-13

### 新增

- 初始化一键串起骨架与上下文，并禁止初始化阶段写业务代码

## 1.14.6 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.14.5 - 2026-11-12

### 文档

- 对账 CLI 1.2.x 新面——doctor lint 体检步 + lint.scan_paths 圈范围约定 + --respect-gitignore（project 1.14.5 / autotest 1.15.1）

## 1.14.4 - 2026-11-12

### 文档

- 对账接 doctor gate 机器清单；doctor gate 需 CLI ≥0.17.0（project 1.14.4）

## 1.14.3 - 2026-11-11

### 文档

- 注释门全员必配口径写实——缺配置=不合规，project:update 强制补齐（python 2.4.2 / project 1.14.3）

## 1.14.2 - 2026-11-11

### 新增

- 质量度量检查接入 nexusops-rules metrics doctor

## 1.14.1 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.14.0 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.13.0 - 2026-11-09

### 新增

- 多环境配置机制与能力门控

## 1.12.0 - 2026-11-07

### 新增

- 测试源码分级豁免与中文 docstring 句号加固

## 1.11.1 - 2026-11-07

### 新增

- update 入口 command 退役,收敛为 setup/doctor

## 1.11.0 - 2026-11-06

### 新增

- 补前端与 Python 栈的注释门基线

## 1.10.0 - 2026-11-06

### 新增

- 新增 Java 注释门标准并接入交付链

## 1.9.4 - 2026-11-06

### 新增

- 度量工具接入审查与补测链，安装说明改团队镜像

## 1.9.3 - 2026-11-06

### 新增

- update 技能按新基线迁移存量项目，补齐镜像迁移步骤

## 1.9.2 - 2026-11-06

### 新增

- dev 入口退役并入 director，新增大批量拆分与最小提交纪律
- 技术栈版本基线全量刷新，删除 modern-web-app

## 1.9.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.9.0 - 2026-11-05

### 新增

- 组件库选型与禁手搓 + 纯前端无框架 reference + 版本基线强制确认

## 1.8.0 - 2026-11-05

### 新增

- 前端目录规范改为 views/pages + 顶层共享，新增反模式十六

## 1.7.1 - 2026-11-05

### 文档

- Python 工具链改为强制 uv + ruff——撤销中立/推荐口径，python/autotest/project 三插件统一强制（禁新项目 poetry/pip/black/isort/flake8，存量必须迁移、迁移期只作临时过渡）；project:new/update 增加强制校验与『不设保留偏离』红线；python-testing 工具链小节与测试目录 per-file-ignores 同步；autotest 1.5.1→1.6.0
- 前端格式基线改为可注释配置并补完整 ESLint 配置

## 1.7.0 - 2026-11-04

### 新增

- python 插件升级为 FastAPI 服务端规范集并新增 python-developer 交付角色——python 2.0.0 七 skill（quality-gates 工程四道闸 ruff/mypy strict/pytest+coverage/import-linter+uv 锁与依赖门禁/Gate1-4/black 迁移、coding-method 类型优先与 FastAPI 分层落位与 30+ 陷阱、api-design pydantic 边界模型与统一错误结构、data-access SQLAlchemy 2.0 事务与 Alembic、async-runtime 禁同步阻塞与 timeout/TaskGroup、testing fixture 分层与事务回滚/契约测试、observability logging+structlog/trace_id/脱敏），原 python-formatting 并入 quality-gatse 的 legacy-black-migration；agile-dev 1.22.0 新增 python-developer 角色并接线 dev --stack python / director / architect / general-agent / qa / code-reviewer；project 1.7.0 新增 references/python.md 工程骨架标准；ainmm 1.22.0 initialize 按 FastAPI 填 Python Gate 与 python-pitfalls；code-review 1.5.0 新增 python-backend-review 审查信号；新增 ADR 固化仅覆盖 FastAPI 的裁定

## 1.6.1 - 2026-11-04

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）

## 1.6.0 - 2026-11-03

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 质量度量 CLI 工具族集成——unclebob 四库外置安装不 vendor，autotest:quality-metrics 新 skill（安装布局真相源/调用速查/分数解读行动映射，已装则用未装不阻塞）+ 补测 ROI 叠 CRAP 权重/审查度量增强/tdd 变异检查工具化三处接线 + project:new·update 初始化齐备检查步（三库+同级+.metrics/ gitignore），根 README 挂外置工具族致谢节，uml-viewer 暂不接入（autotest 1.5.0 / tdd 1.1.0 / code-review 1.4.0 / project 1.6.0）

## 1.5.0 - 2026-10-28

### 新增

- 后端初始化基线 Java 17→21——版本表/镜像 temurin 21-jre/新增 21 特性口径，发版 1.5.0

## 1.4.0 - 2026-10-23

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- autotest 整合优化收尾 + agile-dev tester 一体补测接入 autotest 体系（1.9.0→1.10.0）
- autotest 标准补 pre-commit 提交门禁——black/isort/flake8 格式化三件套 + line-length 三处同值（1.3.0→1.4.0）

## 1.3.0 - 2026-10-21

### 新增

- project java 标准补全依赖清单——Knife4j/Swagger 钉版+actuator/aop/prometheus/lang3/配置处理器入必配，新增按需公共依赖表（1.2.0→1.3.0）

## 1.2.0 - 2026-10-21

### 新增

- project 插件新增 update skill（存量对账补齐）+ 标准上提插件级（1.1.0→1.2.0）

## 1.1.0 - 2026-10-21

### 新增

- 技术-spec 必产落盘 + 全局架构篇两层体系（ainmm 1.7.0 / agile-dev 1.5.0 / project 1.1.0）

## 1.0.0 - 2026-10-21

### 新增

- 新增 project 插件——团队项目初始化标准 skill new（1.0.0）
