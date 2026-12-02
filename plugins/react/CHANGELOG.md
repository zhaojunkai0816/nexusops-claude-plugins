# Changelog

`react` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 react-coding 演进而来，早期版本段包含其时期记录。

## 1.18.4 - 2026-12-02

### 变更

- 内容精简落地 + 判据沉淀 skill

## 1.18.3 - 2026-12-02

### 修复

- 栈 hook 启动器安装提示改指 PREREQUISITES，doc 同步新命令

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(host)!: 市场 hook 切到 nexusops-host，删除五套适配器

## 1.18.2 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 1.18.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.18.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 1.17.0 - 2026-11-30

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 1.16.12 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.16.11 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.16.10 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位

## 1.16.9 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.16.8 - 2026-11-24

### 修复

- 清理旧 AI 署名口径

## 1.16.7 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

### 变更

- Gate 术语收口同步升版

## 1.16.6 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.16.5 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.16.4 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.16.3 - 2026-11-20

### 新增

- 测试结果摘要并修正栈 lint 跨工具预检

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 用 if 过滤无关 Bash 与栈 lint 触发
- 瘦身 Stop 与 SessionStart 重复探测

## 1.16.2 - 2026-11-19

### 修复

- 导出 nexusops-rules env 并清理死变量

### 变更

- 观测流水按会话×hook 分文件并补 sid

## 1.16.1 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.16.0 - 2026-11-18

### 变更

- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.15.4 - 2026-11-17

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.15.3 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.15.2 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

## 1.15.1 - 2026-11-17

### 新增

- 统一配置读取入口 nexusops-rules config + 载体统一漏项收口

## 1.15.0 - 2026-11-17

### 新增

- 参数上限与分层依赖确定性门，门禁输出补规则闭环指针

## 1.14.2 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.14.1 - 2026-11-17

### 新增

- 新增 web 插件收拢跨框架前端公共层

## 1.14.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.13.0 - 2026-11-17

### 新增

- guardian 过程守卫插件 + 全适配器观测日志埋点与 stdin 模拟测试

## 1.12.0 - 2026-11-16

### 新增

- 测试按受影响集跑，禁止小修全量重跑

## 1.11.0 - 2026-11-15

### 新增

- 新增 plugin eval 试点 case（可测试性锚点两臂消融首跑 Δ+0.833）+ skill 效果评估知识文档
- 补齐 AI 执行幻觉的确定性兜底——门禁健康探测/测试伴随提醒/仓库自检

## 1.10.0 - 2026-11-14

### 新增

- 可测试性锚点升为强制标准，存量缺失改到即补

## 1.9.4 - 2026-11-14

### 新增

- 前端编码规范补可测试性锚点（data-testid）

## 1.9.3 - 2026-11-12

### 修复

- Stop 复查只拦 B 红线，W 交 PostToolUse（不再每轮复读）

## 1.9.2 - 2026-11-12

### 文档

- 修正 README 中已退役的 .py hook 脚本引用
- 手动全量扫描补 --respect-gitignore 建议——gitignored 构建产物默认在枚举面内（java 1.19.2 / react 1.9.2 / vue 1.9.2）

## 1.9.1 - 2026-11-11

### 变更

- 清理 hook 适配器死代码与 hook-status 运行时残留

## 1.9.0 - 2026-11-11

### 修复

- hook 状态落点归 git 仓库根，时间改本地可读格式

### 变更

- feat(plugins)!: hooks 全部接入 nexusops-rules CLI，Python 引擎退役

## 1.8.0 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.7.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.7.0 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.6.1 - 2026-11-10

### 新增

- 设计/评审补全浮层与确认交互，禁原生浏览器弹窗

## 1.6.0 - 2026-11-09

### 修复

- 全链 Windows 兼容——shell 形式调用 + python 解释器解析链 + mod 探测

## 1.5.0 - 2026-11-06

### 新增

- 补前端与 Python 栈的注释门基线

## 1.4.2 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.4.1 - 2026-11-05

### 新增

- 组件库选型与禁手搓 + 纯前端无框架 reference + 版本基线强制确认

## 1.4.0 - 2026-11-05

### 新增

- 前端目录规范改为 views/pages + 顶层共享，新增反模式十六

## 1.3.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 1.2.2 - 2026-11-04

### 新增

- 测试代码纳入需求追踪——JUnit/Pytest/BDD/Vitest 用例带完整 ID；Python 注释纪律补齐

## 1.2.1 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- 需求追踪覆盖前后端——前端注释门加 ID 尾注纪律；ADR/INV 文档定义处与代码引用同串，反搜可直达

## 1.2.0 - 2026-10-30

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- autotest 整合优化收尾 + agile-dev tester 一体补测接入 autotest 体系（1.9.0→1.10.0）
- 注释纪律接进编码路径——前端 Gate3 注释门+必覆盖对象清单、java DTO @Schema 前置铁律（vue 1.2.0 / react 1.2.0 / java 1.7.0）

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

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.8.0 - 2026-10-19

### 修复

- react 版本漂移修复——plugin.json 补齐 0.8.0 对齐 marketplace + 新增 manifest-check 一致性校验

## 0.6.0 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.5.0 - 2026-08-28

### 新增

- PostToolUse lint hook 升级两档分流——B 红线档 exit 2 反馈强修 / W 提醒档 additionalContext 注入不强制；新增 R08 css 布局尺寸硬编码 px（W 档）：白名单属性法（padding/margin/inset/gap/width/height/top/right/bottom/left/font-size/border-radius）+ ^或;{} 锚定（@media 条件、background data-URI svg 含 px 不误报）+ 豁免 --token 定义行/1px/0px/styles/ 目录（box-shadow 偏移不在白名单，shadow token 体系各项目不一）；规则契约加第 4 列档位（B/W）缺省 B，存量 7 条零改动向后兼容，仅 W 命中时 exit 0 走 hookSpecificOutput.additionalContext——误报面大/修复路径不确定（token 未必有对应值）的规则不逼 Claude 乱造 token；nexusops-devops-react 回归 39 条（R08 27 条全为 Table legacy 真实存量债，R05/R04 12 条与上版一致零行为变化），react-pitfalls 加布局 px 提醒条目、react-gates 踩坑对照行、README 两档判据与契约、plugin.json+marketplace.json 同步 0.5.0

## 0.4.0 - 2026-08-23

### 新增

- 新增 PostToolUse 红线 lint hook——rules/ 一规则一文件 7 条机械规则（Tailwind 原生色阶/任意值色类/css·内联 style 硬编码色值/antd 静态方法 import 直导+Modal.confirm/Snowflake ID 禁 Number·parseInt/@reference @ 别名/scoped css 缺 nexusops- 前缀），Edit/Write 落盘 .tsx/.ts/.css 自动查、违规经 exit 2 反馈 Claude 即时修复；R02/R07 豁免 styles/ token 绑定层、R02 剥跨行注释+var 兜底、R04 行首锚定防文档示例 import 误报、R05 id 词尾边界防 Number(width) 误报，nexusops-devops-react 回归 12 条全为真实存量债、零误报

## 0.3.1 - 2026-08-23

### 新增

- 补本地应用验证能力——服务器编排 + 侦察-行动（0.2.0）

## 0.3.0 - 2026-08-11

### 新增

- Gate 按栈拆到 java/react + 版本管理纳入规范

## 0.2.0 - 2026-08-11

### 新增

- 实现端到端引擎与e2e-loop飞轮，对齐阿里端到端交付2.0体系

### 文档

- 批量精简各插件与市场的描述文案，新增pytest单元测试skill文档
- 为所有技能文档新增user-invocable: false配置

### 变更

- 批量优化插件描述与文档细节
- 重构pytest插件的自动化规范与结构
- 重构插件体系，剥离独立agent转为纯方法论skill集
- 完成 java-coding/react-coding 插件重命名与迁移
- 技术栈陷阱从 ainmm 挪到各栈插件

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
