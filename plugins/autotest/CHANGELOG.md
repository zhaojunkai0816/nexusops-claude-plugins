# Changelog

`autotest` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 pytest、playwright 演进而来，早期版本段包含其时期记录。

## 4.1.0 - 2026-12-02

### 文档

- 清理过时文档与失效引用

### 变更

- 拆分 story 契约与交付设计，实现叙事移 DESIGN.md

## 4.0.2 - 2026-12-02

### 修复

- 栈 hook 启动器安装提示改指 PREREQUISITES，doc 同步新命令

## 4.0.1 - 2026-12-02

### 变更

- 测试结果摘要迁 nexusops-host signal，删除 hook-log 副本

## 4.0.0 - 2026-12-01

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(host)!: 市场 hook 切到 nexusops-host，删除五套适配器
- feat(autotest)!: AC 追溯与变异门改调 nexusops-autotest，删除 vendored CLI

## 3.0.0 - 2026-11-30

### 变更

- refactor(mod)!: 收敛 mod 形态——删面板类，ainmm 只留水位与观测采集

## 2.2.2 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 2.2.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 2.2.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 2.1.0 - 2026-11-30

### 变更

- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 2.0.3 - 2026-11-28

### 新增

- 全 7 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、脆引用改节名、机制解释收割 RATIONALE、工具链统一 uv

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 2.0.2 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 2.0.1 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 2.0.0 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 1.27.4 - 2026-11-27

### 变更

- feat(plugins)!: 知识库拆为 knowledge 独立插件，补测入口归位 autotest
- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.27.3 - 2026-11-24

### 新增

- 交付工作空间固定名 md 统一大写并补 ainmm update 旧名迁移

## 1.27.2 - 2026-11-24

### 新增

- 借鉴全周期需求工作流——环境预检/接缝验证/出处类型/反糊弄纪律

## 1.27.1 - 2026-11-23

### 修复

- 收紧 test-design 触发判据与引用

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

## 1.27.0 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

### 变更

- 测试设计与变异门方法论收口到 autotest

## 1.26.7 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.26.6 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.26.5 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.26.4 - 2026-11-20

### 文档

- 收紧 skill description 并补充列表预算方法论

## 1.26.3 - 2026-11-20

### 新增

- 测试结果摘要并修正栈 lint 跨工具预检

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 用 if 过滤无关 Bash 与栈 lint 触发
- 瘦身 Stop 与 SessionStart 重复探测

## 1.26.2 - 2026-11-19

### 修复

- 导出 nexusops-rules env 并清理死变量

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer
- 观测流水按会话×hook 分文件并补 sid

## 1.26.1 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.26.0 - 2026-11-18

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移
- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.25.4 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.25.3 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

## 1.25.2 - 2026-11-17

### 新增

- 统一配置读取入口 nexusops-rules config + 载体统一漏项收口

## 1.25.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.25.0 - 2026-11-17

### 新增

- 新增 web 插件收拢跨框架前端公共层

## 1.24.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.23.1 - 2026-11-17

### 新增

- 墓碑句防线落地——repo-lint R13 + ainmm 保鲜条款 + autotest 存量清理

## 1.23.0 - 2026-11-17

### 新增

- guardian 过程守卫插件 + 全适配器观测日志埋点与 stdin 模拟测试

## 1.22.0 - 2026-11-16

### 新增

- 模板脚手架抽离与 Java 基线切 Spring Boot 4.1

## 1.21.0 - 2026-11-16

### 新增

- 测试按受影响集跑，禁止小修全量重跑

## 1.20.0 - 2026-11-15

### 新增

- 补齐 AI 执行幻觉的确定性兜底——门禁健康探测/测试伴随提醒/仓库自检

## 1.19.0 - 2026-11-14

### 新增

- 字段约束升为需求一等载体——story 增字段约束表，R 编号贯穿契约/DB/测试对账

## 1.18.0 - 2026-11-14

### 新增

- 可测试性锚点升为强制标准，存量缺失改到即补

## 1.17.0 - 2026-11-14

### 新增

- playwright UI 定位纪律规范落地 + lint hook 装配

## 1.16.0 - 2026-11-12

### 新增

- 质量度量硬门 + ub-mode 纪律整合 + ~/.nexusops 工具目录

## 1.15.3 - 2026-11-12

### 修复

- Stop 复查只拦 B 红线，W 交 PostToolUse（不再每轮复读）

## 1.15.2 - 2026-11-12

### 文档

- AC 覆盖矩阵命令切到 nexusops-rules autotest ac（CLI ≥ 2.0.0）

## 1.15.1 - 2026-11-12

### 文档

- 对账 CLI 1.2.x 新面——doctor lint 体检步 + lint.scan_paths 圈范围约定 + --respect-gitignore（project 1.14.5 / autotest 1.15.1）

## 1.15.0 - 2026-11-12

### 新增

- 前端测试场景设计与三方契约对账

## 1.14.1 - 2026-11-12

### 文档

- 带 hook 插件改为项目级启用，初始化自动补装

## 1.14.0 - 2026-11-12

### 新增

- AC 追溯规范——层级标注+层级覆盖核对，接 nexusops-rules docs ac

## 1.13.2 - 2026-11-11

### 变更

- 清理 hook 适配器死代码与 hook-status 运行时残留

## 1.13.1 - 2026-11-11

### 新增

- 质量度量检查接入 nexusops-rules metrics doctor

## 1.13.0 - 2026-11-11

### 变更

- feat(plugins)!: hooks 全部接入 nexusops-rules CLI，Python 引擎退役

## 1.12.0 - 2026-11-11

### 新增

- lint 规则 AST 精查——tree-sitter 探测后取用 + stdlib ast 深化

### 修复

- hook 状态落点归 git 仓库根，时间改本地可读格式

## 1.11.0 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.10.3 - 2026-11-10

### 新增

- 知识库新增技术债台账与 DEBT 代码标记闭环

## 1.10.2 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.10.1 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.10.0 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.9.0 - 2026-11-10

### 新增

- 新增 P13 禁裸 assert 红线与断言自封装模板

## 1.8.0 - 2026-11-09

### 新增

- 多环境配置机制与能力门控

## 1.7.1 - 2026-11-09

### 新增

- 过期 .gitkeep 占位自动清理（SessionStart/Stop hook）

## 1.7.0 - 2026-11-09

### 修复

- 全链 Windows 兼容——shell 形式调用 + python 解释器解析链 + mod 探测

## 1.6.3 - 2026-11-06

### 新增

- 度量工具接入审查与补测链，安装说明改团队镜像

## 1.6.2 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.6.1 - 2026-11-04

### 新增

- 测试代码纳入需求追踪——JUnit/Pytest/BDD/Vitest 用例带完整 ID；Python 注释纪律补齐

## 1.6.0 - 2026-11-04

### 文档

- Python 工具链改为强制 uv + ruff——撤销中立/推荐口径，python/autotest/project 三插件统一强制（禁新项目 poetry/pip/black/isort/flake8，存量必须迁移、迁移期只作临时过渡）；project:new/update 增加强制校验与『不设保留偏离』红线；python-testing 工具链小节与测试目录 per-file-ignores 同步；autotest 1.5.1→1.6.0

## 1.5.1 - 2026-11-04

### 变更

- 反模式十四存量修复——三个必读 reference 并回 SKILL.md 本体（ainmm-self-improving 206 行/ainmm-observation 224 行/autotest-loop-cli 132 行，单场景 skill 必读内容不再拆 reference：references/ 目录删除，SKILL.md 单文件自包含，合并时去骨架重复段 + 借鉴归属字样按反模式十二退 README）+ 8 处跨文件链接同步（ainmm README/update 命令/update-checklist/initialize 命令/ainmm-guide process-areas、autotest README/autotest-loop SKILL.md）+ ainmm 1.21.1→1.21.2 / autotest 1.5.0→1.5.1

## 1.5.0 - 2026-11-03

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 质量度量 CLI 工具族集成——unclebob 四库外置安装不 vendor，autotest:quality-metrics 新 skill（安装布局真相源/调用速查/分数解读行动映射，已装则用未装不阻塞）+ 补测 ROI 叠 CRAP 权重/审查度量增强/tdd 变异检查工具化三处接线 + project:new·update 初始化齐备检查步（三库+同级+.metrics/ gitignore），根 README 挂外置工具族致谢节，uml-viewer 暂不接入（autotest 1.5.0 / tdd 1.1.0 / code-review 1.4.0 / project 1.6.0）

## 1.4.0 - 2026-10-31

### 新增

- 测试目录收编 bdd 唯一大本营 + marker 五件套（1.3.0→1.4.0）

## 1.3.0 - 2026-10-30

### 新增

- 接口测试字段校验对账硬性化——注解→用例矩阵三态禁静默遗漏（autotest 1.3.0 / agile-dev 1.17.0）

### 文档

- 同步 CLI 2.5.0 全局台账四级解析链——skill 文档四处对齐

## 1.2.0 - 2026-10-29

### 新增

- 现场清理/UI 测试自愈/观测上下文水位/director 升格判据（agile-dev 1.14.0 / autotest 1.2.0 / ainmm 1.17.0）

## 1.1.0 - 2026-10-29

### 文档

- autotest-loop 三链驱动补 UI 运行时轮（live- 采集件 fe-coverage-agent）+ autotest-loop-cli 双源纠偏与 2.0.0 命令面
- live- 轮采集件 fe-coverage-agent 已建成——清建设中标注，补采集形态（CDP/beacon/collector）
- loop 方法论补 live- 口径与死代码候选纪律（fe-coverage-agent 实战沉淀反向填实）

### 变更

- vendored jar 升级 CLI 2.4.0——双源/看板 report serve/项目维度（先归属后使用）/默认排除实体类，skill 命令面同步（1.0.1→1.1.0）

## 1.0.1 - 2026-10-23

### 新增

- autotest-loop 双链驱动与测试分层边界——unit/autotest 双口径 label、四区 ROI 分级、防退化验收门（源自 gap 项目方法论反向填实）
- autotest 整合优化收尾 + agile-dev tester 一体补测接入 autotest 体系（1.9.0→1.10.0）

### 变更

- 升级版本至 1.0.1 并调整面板刷新周期配置

## 1.0.0 - 2026-10-23

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合

## 1.2.0 - 2026-10-22

### 新增

- Allure 请求级 step 基建收口 + 多请求用例必拆业务 step（1.1.0→1.2.0）

## 1.1.0 - 2026-10-21

### 新增

- CLAUDE.md 合并退役——项目指令单真相源 AGENTS.md（裁定 2026-10-21 一律删不留任何形态：独有通用内容并 AGENTS.md 对应段、Claude 专属移 .claude/rules/）；本仓删 CLAUDE.md（漂移差异先行合并）、ainmm update/reorg 改合并退役判定并加 prompt-audit//context 体检建议、pytest 硬编码项目约定引用删除、5 处「项目 CLAUDE.md」措辞双认、README 增消费侧上下文成本控制节并去个人绝对路径——官方文档优化待办 N1/N2/N4/N5 落地
- 官方文档优化第一批收尾——B1 claude plugin validate 入提交清单（全形态推广，AGENTS.md+rules checklist，jacoco 实测通过）；B3 栈绑定 23 skill 插 paths frontmatter 限定自动加载（java×16 /**.java、pytest×5+python /**.py、react 四扩展名；pytest-bdd 补 /**.feature 防 Gherkin 漏触发）；B4 skill-design 增 when_to_use 拆分规范 + 官方快照重拷 2026-10-21 版；B6 jacoco 三 skill 改裸命令优先、插件根解析降级（脚本路径仍解析，脚本内已 bin 优先）；B2 全量基线实测入档（java 1921/ainmm 1060/agile-dev 1023 居首，全启用 ~9.2k tok，paths 不减 always-on 注记）
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

### 变更

- ainmm init 命令改全拼 initialize——防同名命令触发冲突

## 1.0.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 新增

- 新增 Web 应用交互实测插件（0.1.0）；code-review 补按规模分诊审查深度（0.5.0）

### 修复

- 修正 hooks-and-reporting 跨 skill 链接层级

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.8.0 - 2026-10-15

### 新增

- pytest-bdd 补 4 份能力蒸馏 references——gherkin 语法/step 定义/场景绑定/hooks 报告（0.8.0）

## 0.7.0 - 2026-10-15

### 变更

- bdd skill 更名 pytest-bdd + 目录约定统一 scenario + 按源码完善机制内容（0.7.0）

## 0.6.0 - 2026-10-15

### 变更

- skill 精简 8→5——合并接口开发链 + 补 4 份类型指引 + 陷阱骨架加深（0.6.0）

## 0.5.0 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.4.0 - 2026-08-23

### 新增

- 补本地应用验证能力——服务器编排 + 侦察-行动（0.2.0）
- 新增 PostToolUse 红线 lint hook——rules/ 一规则一文件 12 条机械规则（Allure 注解完备性 AST 查缺 title/severity/id+id 重复/标签混用/硬编码 Epic-Feature-Tag/AO 层红线/Service 软断言·手搓 Request·直用 api_client/手写 attach/HTTP 200 判成功/连字符目录/裸 BaseModel/直接 faker），Edit/Write 落盘 .py 自动查、违规经 exit 2 反馈 Claude 即时修复；P01 豁免 @pytest.fixture（test_ 命名 fixture 不误报）、@smoke 视为 severity 已标，P04 覆盖子模块 import 依赖，nexusops-devops-pytest 回归 184 条全为真实存量债、零误报

## 0.3.0 - 2026-08-12

### 变更

- 移除feature-e2e-dev插件，迁移到agile-dev交付命令

## 0.2.0 - 2026-08-11

### 新增

- 实现端到端引擎与e2e-loop飞轮，对齐阿里端到端交付2.0体系

### 文档

- 批量精简各插件与市场的描述文案，新增pytest单元测试skill文档
- 为所有技能文档新增user-invocable: false配置

### 变更

- 重构pytest插件的自动化规范与结构
- 更新playwright插件文档与描述
- 技术栈陷阱从 ainmm 挪到各栈插件

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
