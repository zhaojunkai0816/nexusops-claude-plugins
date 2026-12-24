# 项目 Harness 目标形态与设计判定

本参考定消费项目级 Harness 的目标形态、载体分工、设计判定与红线。初始化、同步、迁移的执行步骤由调用方流程负责；本文件只放判断与形态。

## 目标形态与载体分工

健康项目 Harness 的组成：

- `AGENTS.md` 是 100–200 行的地图，只放 AI 不知道就会写错的事实：技术栈、业务领域、目录结构、编码约定、本地开发命令、提交规范、禁止事项。细节不堆进来。
- `.claude/rules/` 三份薄规则：`verification-gates.md`（门禁与真实命令）、`collaboration-contract.md`（协作契约）、`known-bad-patterns.md`（红线）。会话自动加载，每行都要挣得位置。
- `scripts/` 承载常驻确定性操作：构建、检查、测试、起服务、门禁。一次性测量、盘点与审计脚本落 `.claude/reports/<插件>/`，不入库、不挂门禁。规则与文档只写脚本入口，不写裸命令。
- `project.yaml` 三件套放配置；`.claude/commands/project-workspace.md` 是新成员的一次性初始化命令。
- `docs/`、`docs/decisions/`、`MEMORY.md` / `.claude/memory/` 与 `.claude/todo/` 的知识库设计、落点、写作与保鲜归 `superteam:project-knowledge`。

同一事实只留一个载体，其他载体写一行指针：

| 内容 | 载体 |
| --- | --- |
| 技术栈、版本、依赖、目录、起测命令 | `AGENTS.md` |
| 每任务机制约束 | `.claude/rules/*.md` |
| 可复用方法、判据、流程 | 项目 skill 或插件 skill |
| 确定性检查与操作 | 项目 `scripts/` |

知识库、ADR、memory、todo 的载体分工与准入归 `superteam:project-knowledge`；机器私有值写 `project.local.yaml`。

判两处是否重复、或要改载体结构时读 `references/carrier-placement.md` 的「加载分层与判重」；只编辑单个文件不读。

## 设计判定

- 地图与手册分开：AGENTS 管事实与地图，rules 管机制约束与红线。
- 判定进规则，机械检查进脚本：文件名、行数、链接、键缺失、哈希漂移这类可数事实由脚本判；该不该删、该不该合并这类语义判断由模型做，用户确认后落盘。
- 项目版规则是唯一运行时真相源：插件 skill 只给方法与模板，不复制项目实例；项目真实命令由初始化 command 扫描填实。
- 可选模块经用户确认才装：版本模块是可选项，信号命中才推荐，未确认不装、不引用。
- 执行步骤与方法论分开：命令放流程、门控与产物落点，本参考只放判定与形态。
- 代码探索约定只写项目 AGENTS.md，插件不复述。

## 协作契约的承载判定

项目协作契约以 `.claude/rules/collaboration-contract.md` 常驻承载，是项目运行时真相源。通用条文（任务即契约、置信度路由、8 阶段 SOP、偏航检测、交付前核对）与模板归 `superteam:collaboration-contract`；本文件只判项目 Harness 的承载质量：

- 契约常驻可加载，不拆进只在任务时读的 `docs/`。
- 项目侧只写本项目的阈值取值、审批角色与例外，不重写通用条文。
- 契约指向的门禁、脚本、路径与角色在当前仓库可达，且与实际构建、测试、CI 一致。
- 项目 Agent 的输入、输出、权限与交接在角色定义与 rules 里写清，同一约定不重复三处。
- 审计发现按 `project-review.md` 取证；静态存在不等于运行时执行。

## 红线

- 方法论与执行分离：本知识只放目标形态与设计判定；执行步骤归 command；架构与组件标准归各自 skill。
- 不复制其他方法论 skill 的内容，需要时用完整 `插件:skill` 加载；不凭记忆，以 reference 原文为准。
- 机械检查先跑脚本拿清单再判读，脚本能判的事实不再用正文清单兜底。
- 消费项目侧机制规则命令走 `scripts/` 薄入口，不写裸命令。
- 通用方法论不读项目本地 `.claude/rules/` 取知识；项目现状靠 Grep 与 Read 现场取证。
- 项目专属内容（部署、主题、架构）不进通用方法论。
