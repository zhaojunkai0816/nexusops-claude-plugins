---
name: project-harness
description: "用户要「设计项目 harness、定验证门禁、生成机制 rules、定协作契约与置信度路由、定 memory 约定、做上下文载体分层」时加载。项目 harness 的目标形态、设计判定与协作契约。"
user-invocable: false
---

# 项目 harness 方法论

本 skill 定消费项目的 harness 长什么样、怎么判、执行任务时守什么协作契约。初始化、同步、架构审查与组件评审的执行步骤归各自 command；架构方法论与组件标准在独立 skill。判断与裁定在正文，机械检查交脚本。

## 目标形态与载体分工

健康 harness 的组成：

- `AGENTS.md` 是 100–200 行的地图，只放 AI 不知道就会写错的事实：技术栈、业务领域、目录结构、编码约定、本地开发命令、提交规范、禁止事项。细节不堆进来。
- `.claude/rules/` 三份薄规则，单文件不超过 150 行：`verification-gates.md`（门禁与真实命令）、`collaboration-contract.md`（协作契约）、`known-bad-patterns.md`（红线精选与索引）。会话自动加载，每行都要挣得位置。
- `.claude/pitfalls/<stack>-pitfalls.md` 放完整陷阱清单，按需读；rules 只留红线与索引。
- `docs/` 是知识库：`docs/README.md` 只做目录表与知识地图，正文档按域分目录，目录按需创建。
- `scripts/` 承载常驻确定性操作：构建、检查、测试、起服务、门禁。一次性测量、盘点与审计脚本落 `.claude/reports/<插件>/`，不入库、不挂门禁。规则与文档只写脚本入口，不写裸命令。
- `MEMORY.md` 与 `.claude/memory/` 放本地记忆，gitignore；`project.yaml` 三件套放配置；`.claude/commands/project-workspace.md` 是新成员的一次性初始化命令。

同一事实只留一个载体，其他载体写一行指针：

| 内容 | 载体 |
| --- | --- |
| 技术栈、版本、依赖、目录、起测命令 | `AGENTS.md` |
| 每任务机制约束 | `.claude/rules/*.md` |
| 完整陷阱与判例 | `.claude/pitfalls/*.md` |
| memory 条目 | `MEMORY.md` 与 `.claude/memory/` |
| 详细知识与方法论 | `docs/` 或插件 skill |

memory 只放本机记忆：索引 `MEMORY.md` 配 `.claude/memory/`，两处都 gitignore；写入约定写项目 `AGENTS.md` 的「记忆」段，不另产 rules；团队知识写 rules、pitfalls 或 docs，不进 memory；机器私有值写 `project.local.yaml`。

判两处是否重复、或要改载体结构时读 [loading-model](../../references/loading-model.md)；只编辑单个文件不读。

## 设计判定

- 地图与手册分开：AGENTS 管事实与地图，rules 管机制约束，pitfalls 管完整陷阱，docs 管长知识。
- 判定进规则，机械检查进脚本：文件名、行数、链接、键缺失、哈希漂移这类可数事实由脚本判；该不该删、该不该合并这类语义判断由模型做，用户确认后落盘。
- 项目版规则是唯一运行时真相源：插件 skill 只给方法与模板，不复制项目实例；项目真实命令由初始化 command 扫描填实。
- 可选模块经用户确认才装：版本模块、CRG 都是可选项，信号命中才推荐，未确认不装、不引用。
- 执行步骤与方法论分开：命令放流程、门控与产物落点，本 skill 只放判定与形态。
- 代码探索只在 `AGENTS.md` 模板留一句：结构性代码问题先查 CRG 图谱，非代码文本用 Grep。详细用法归 `code-review-graph` 插件。

## 协作契约与置信度路由

执行任务分四步：

1. 复述目标与可验证的成功标准，作为前置断言。
2. 按置信度路由决定自动执行、标记后执行、暂停询问还是拒绝。
3. 走 8 阶段 SOP：目标、状态、上下文、分块、链路、校准、验证、回写。
4. 用 Gate 证据做后置断言，不用「我觉得对了」。

| 置信度 | 动作 |
| --- | --- |
| >90% | 自动执行 |
| 60–90% | 执行并标记 |
| 30–60% | 暂停问用户 |
| <30% | 拒绝 |
| 越红线 | 一律拒绝 |

边界模糊归低置信处理，不归中。偏航出现就停下回到契约，四项信号是：绕过成功标准、跳过中间产物、用主观判断代替客观证据、把单个阶段当成全局完成。

每阶段完成判据、委派型任务的待确认点收账读 [collaboration-contract.md](references/collaboration-contract.md)；只做普通编码不读。

## 红线

- 方法论与执行分离：本 skill 只放目标形态、设计判定与协作契约；执行步骤归 command；架构与组件标准归各自 skill。
- 不复制其他方法论 skill 的内容，需要时用完整 `插件:skill` 加载；不凭记忆，以 reference 原文为准。
- 机械检查先跑脚本拿清单再判读，脚本能判的事实不再用正文清单兜底。
- 消费项目侧机制规则命令走 `scripts/` 薄入口，不写裸命令。
- 通用方法论不读项目本地 `.claude/rules/` 取知识；项目现状靠 Grep 与 Read 现场取证。
- 项目专属内容（部署、主题、架构）不进本 skill。
