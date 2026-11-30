# Changelog

`go` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 0.3.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 0.3.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 0.2.0 - 2026-11-30

### 变更

- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 0.1.4 - 2026-11-28

### 新增

- 全 11 skill 内容深审与格式收敛——E/A/R 手术、粗体清零、机制解释收割 RATIONALE

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 0.1.3 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 0.1.2 - 2026-11-27

### 变更

- feat(ui,agile-dev,autotest,code-quality)!: UI 链角色归位 agile-dev；质量度量拆为 code-quality

## 0.1.1 - 2026-11-24

### 变更

- 清理 agent 描述与项目规范指针句

## 0.1.0 - 2026-11-24

### 新增

- 新增 Go 服务端/CLI/worker 技能插件与 go-developer 交付角色
