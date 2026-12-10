---
name: project-harness
description: "用户要「设计或审计项目 harness、定验证门禁、生成机制 rules、布局陷阱清单、做上下文载体分层、配置插件启用、初始化或增量同步 harness」时加载。项目 harness 的建设、同步与优化方法论。"
user-invocable: false
---

# 项目 harness 方法论

本 skill 规范消费项目的 harness 长什么样、怎么建、怎么保鲜、怎么优化。判断在正文，机械检查交给脚本：正文不抄清单，脚本输出清单，模型只做判读与确认。三个入口是 `/ainmm:harness-init`、`/ainmm:harness-update`、`/ainmm:harness-optimize`。

## 一、目标形态

基准是插件生成出来的项目（实践样例如 `nexusops-superteam`）。一个健康的 harness 有这些特征：

- `AGENTS.md` 是 100–200 行的地图，只放 AI 不知道就会写错的事实：技术栈、业务领域、目录结构、编码约定、本地开发命令、提交规范、禁止事项。细节不堆进来。
- `.claude/rules/` 三份薄规则，各不超过 150 行：`verification-gates.md`（门禁与真实命令）、`collaboration-contract.md`（协作契约）、`known-bad-patterns.md`（红线精选与索引）。会话自动加载，所以每行都要挣得位置。
- `.claude/pitfalls/<stack>-pitfalls.md` 放完整陷阱清单，按需读；rules 只留红线与索引。
- `docs/` 是知识库：`docs/README.md` 只做目录表与知识地图，正文档按域分目录，目录按需创建。
- `scripts/` 承载全部确定性操作：构建、检查、测试、起服务、门禁。规则与文档只写脚本入口，不写裸命令。
- `MEMORY.md` 与 `.claude/memory/` 放本地记忆，gitignore；`project.yaml` 三件套放配置；`.claude/commands/project-workspace.md` 是新成员的一次性初始化命令。

## 二、判断原则

- 地图与手册分开：AGENTS 管事实与地图，rules 管机制约束，pitfalls 管完整陷阱，docs 管长知识。同一事实只留一个载体，其他载体写一行指针。
- 判定进规则，机械检查进脚本。文件名、行数、链接、键缺失、哈希漂移这类可数事实由脚本判定；该不该删、该不该合并这类语义判断由模型做，用户确认后落盘。
- 项目版规则是唯一运行时真相源。插件 skill 只给方法与模板，不复制项目实例；项目真实命令由 init 扫描填实。
- 可选模块经用户确认才装：版本模块、需求流目录、CRG 都是可选项，信号命中才推荐，未确认不装、不引用。

## 三、三个入口

### 初始化：`/ainmm:harness-init`

先跑 `scripts/scan.py --format json` 拿项目现状（栈、配置键、memory、rules 体量、脚本引用面、docs 结构、hook 接线、版本开关、死链），再按 [assembly-decisions](references/assembly-decisions.md) 的 Q1–Q6 用 AskUserQuestion 确认装配方案，然后落盘，最后用 `scripts/validate.py` 与 `scan.py` 复验并出报告。新项目先走 `/ainmm:project-new` 落工程骨架。

### 增量同步：`/ainmm:harness-update`

按类别跑 `scripts/scan.py --section <类别>`，先看脚本输出，再读对应对账 reference 判读语义项。逐项处置前先确认：机械项可自动修，语义项与删除类改动必须用户点头。执行步骤见命令正文；判定细节见 [update-memory](references/update-memory.md)、[update-rules](references/update-rules.md)、[update-docs](references/update-docs.md)、[update-integrations](references/update-integrations.md)、[update-project-map](references/update-project-map.md)。

### 质量优化：`/ainmm:harness-optimize`

盘点全部 harness 资产，做静态质量审查与成本、使用证据分析。盘点与审查派 `ainmm:harness-scanner`、`ainmm:harness-context-auditor`、`ainmm:harness-knowledge-auditor`，组件质量派 `component-craft:reviewer`，主会话汇合分级方案，用户确认后落地。

## 四、脚本

| 脚本 | 用途 | 用法 |
| --- | --- | --- |
| `scripts/scan.py` | 确定性扫描：配置键、memory、rules 体量、脚本引用面、docs 结构、hook 接线、版本开关、死链 | `python3 scan.py [--root <项目根>] [--section <小节>\|all] [--format json\|text]`，退出 0 扫描完成（不代表全绿） |
| `scripts/validate.py` | 产物结构校验：AGENTS 必填节与占位符、workspace 命令步骤、project.yaml 必落键 | `python3 validate.py agents\|workspace\|config <目标>`，退出 1 有 ERROR |
| `scripts/templates.py` | 模板列出、复制与占位符校验 | `python3 templates.py list\|copy\|check ...` |
| `scripts/install-git-hooks.py` | Gate1 提交门脚本安装与 hook 转发 | `python3 install-git-hooks.py --project <项目根> [--husky <目录>] [--with-crg]` |

## 五、reference 加载点

- 开局做装配决策（Q1–Q6）时读 [assembly-decisions](references/assembly-decisions.md)，其他步骤不读。
- 落机器私有载体、插件启用、worktree 基线时读 [plugin-enablement](references/plugin-enablement.md)。
- 生成或填实机制 rules 时读 [rules-generation](references/rules-generation.md)。
- 判定门禁与各栈命令形态时读 [verification-gates](references/verification-gates.md)；模板素材各栈命令速查只在这一步用。
- 接 CRG 时读 [crg-integration](references/crg-integration.md)。
- 增量同步时按类别读 update-memory、update-rules、update-docs、update-integrations、update-project-map，对哪类读哪份。
- 模板在 `references/templates/`，Gate1 转发 hook 模板在 `references/templates/githooks/`，落盘时用。
- 陷阱清单底稿在 `ainmm:project-scaffold` 的 `references/pitfalls/`，按栈取用。

## 红线

- 方法论与执行分离：本 skill 只放设计与口径，执行步骤归三个 harness command。
- 不复制其他 AINMM 方法论 skill 的内容，需要时用完整 `ainmm:xxx` 加载。
- 消费项目侧机制规则命令一律走 `scripts/` 薄入口，不写裸命令。
- 机械检查不靠模型逐条读：先跑脚本拿清单，再判读；脚本能判的事实不再用正文清单兜底。
