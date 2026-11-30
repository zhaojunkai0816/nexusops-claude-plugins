# Changelog

`python` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 2.9.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 2.9.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 2.8.0 - 2026-11-30

### 变更

- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 2.7.8 - 2026-11-28

### 新增

- 全 8 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、机制解释收割 RATIONALE

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 2.7.7 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 2.7.6 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 2.7.5 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 2.7.4 - 2026-11-24

### 变更

- 清理 agent 描述与项目规范指针句

## 2.7.3 - 2026-11-23

### 文档

- 收口 living 文档墓碑句与跨插件重复表述

## 2.7.2 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

### 变更

- Gate 术语收口同步升版

## 2.7.1 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 2.7.0 - 2026-11-17

### 新增

- 参数上限与分层依赖确定性门，门禁输出补规则闭环指针

## 2.6.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 2.5.0 - 2026-11-16

### 新增

- 测试按受影响集跑，禁止小修全量重跑

## 2.4.2 - 2026-11-11

### 文档

- 注释门全员必配口径写实——缺配置=不合规，project:update 强制补齐（python 2.4.2 / project 1.14.3）

## 2.4.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 2.4.0 - 2026-11-07

### 新增

- 测试源码分级豁免与中文 docstring 句号加固

## 2.3.0 - 2026-11-06

### 新增

- 补前端与 Python 栈的注释门基线

## 2.2.2 - 2026-11-06

### 新增

- 技术栈版本基线全量刷新，删除 modern-web-app

## 2.2.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 2.2.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 2.1.0 - 2026-11-04

### 新增

- 测试代码纳入需求追踪——JUnit/Pytest/BDD/Vitest 用例带完整 ID；Python 注释纪律补齐

### 文档

- Python 工具链改为强制 uv + ruff——撤销中立/推荐口径，python/autotest/project 三插件统一强制（禁新项目 poetry/pip/black/isort/flake8，存量必须迁移、迁移期只作临时过渡）；project:new/update 增加强制校验与『不设保留偏离』红线；python-testing 工具链小节与测试目录 per-file-ignores 同步；autotest 1.5.1→1.6.0

## 2.0.0 - 2026-11-04

### 新增

- python 插件升级为 FastAPI 服务端规范集并新增 python-developer 交付角色——python 2.0.0 七 skill（quality-gates 工程四道闸 ruff/mypy strict/pytest+coverage/import-linter+uv 锁与依赖门禁/Gate1-4/black 迁移、coding-method 类型优先与 FastAPI 分层落位与 30+ 陷阱、api-design pydantic 边界模型与统一错误结构、data-access SQLAlchemy 2.0 事务与 Alembic、async-runtime 禁同步阻塞与 timeout/TaskGroup、testing fixture 分层与事务回滚/契约测试、observability logging+structlog/trace_id/脱敏），原 python-formatting 并入 quality-gatse 的 legacy-black-migration；agile-dev 1.22.0 新增 python-developer 角色并接线 dev --stack python / director / architect / general-agent / qa / code-reviewer；project 1.7.0 新增 references/python.md 工程骨架标准；ainmm 1.22.0 initialize 按 FastAPI 填 Python Gate 与 python-pitfalls；code-review 1.5.0 新增 python-backend-review 审查信号；新增 ADR 固化仅覆盖 FastAPI 的裁定

## 1.1.1 - 2026-11-04

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）

## 1.1.0 - 2026-10-21

### 新增

- 官方文档优化第一批收尾——B1 claude plugin validate 入提交清单（全形态推广，AGENTS.md+rules checklist，jacoco 实测通过）；B3 栈绑定 23 skill 插 paths frontmatter 限定自动加载（java×16 /**.java、pytest×5+python /**.py、react 四扩展名；pytest-bdd 补 /**.feature 防 Gherkin 漏触发）；B4 skill-design 增 when_to_use 拆分规范 + 官方快照重拷 2026-10-21 版；B6 jacoco 三 skill 改裸命令优先、插件根解析降级（脚本路径仍解析，脚本内已 bin 优先）；B2 全量基线实测入档（java 1921/ainmm 1060/agile-dev 1023 居首，全启用 ~9.2k tok，paths 不减 always-on 注记）
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.1.0 - 2026-09-23

### 新增

- 新增 python 插件——python-formatting 代码格式化四件套 skill（black+isort+flake8+pre-commit：black 唯一真相源/行宽三处一致防打架/isort profile=black/flake8 冲突规则让路与中文 docstring 放宽/import 三段排序/格式化验证门禁 Gate1，+ 配置全文模板/门禁排障 2 ref，提炼自 bosssoft-autotest 格式化实践）
