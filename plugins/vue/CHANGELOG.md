# Changelog

`vue` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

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

- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 1.16.13 - 2026-11-28

### 新增

- 全 5 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、机制解释收割 RATIONALE 30 节、跨 skill 双真相源收窄指针、脆引用改节名

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 1.16.12 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.16.11 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.16.10 - 2026-11-27

### 变更

- feat(ui,agile-dev,web)!: UI 能力合并为独立 ui 插件；a11y 并入，design-system 归位

## 1.16.9 - 2026-11-24

### 修复

- 清理旧 AI 署名口径

## 1.16.8 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

### 变更

- Gate 术语收口同步升版

## 1.16.7 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 修复

- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.16.6 - 2026-11-20

### 新增

- 新增载体卫生扫描并记录上下文载体反模式

## 1.16.5 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.16.4 - 2026-11-20

### 文档

- 收紧 skill description 并补充列表预算方法论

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

## 1.15.3 - 2026-11-17

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移

## 1.15.2 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.15.1 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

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

- debug 两 case 加难复测（判别力纪律）+ vue 可测试性锚点镜像 case + eval 结果中央归档约定 .claude/eval/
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

## 1.7.2 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.7.1 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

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

## 1.3.1 - 2026-11-05

### 文档

- 前端格式基线改为可注释配置并补完整 ESLint 配置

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

- vue 插件扩编 skill 矩阵——standards/state-management/performance/test 专项四件套 + 主 skill 挂专项指针 + pitfalls 补 8 条（storeToRefs/v-if vs v-show/immediate/懒加载/虚拟滚动/:deep/$patch 等）+ vue-developer 加载策略对齐（1.0.0→1.1.0）

## 1.0.0 - 2026-10-21

### 新增

- 接入 Vue 栈——vue 插件（方法论 skill + lint hook，1.0.0）+ agile-dev 第 13 角色 vue-developer（1.3.0→1.4.0）+ ainmm 栈检测扩 vue（1.4.0→1.5.0）
