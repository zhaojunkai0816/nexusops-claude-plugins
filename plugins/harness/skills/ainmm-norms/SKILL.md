---
name: ainmm-norms
description: "用户要「定协作流程、定置信度路由、写协作 SOP、定 memory 存放约定、配 project.local.yaml、定 Gate 验证门、定陷阱清单分层、选代码探索方式、写 AGENTS.md 骨架」时加载。AINMM 协作规范方法论。"
user-invocable: false
---

# AINMM 协作规范

## 协作契约

执行任务分四步。第一步复述目标与可验证的成功标准，作为前置断言。第二步按置信度路由表决定自动执行、标记后执行、暂停询问还是拒绝。第三步走 8 阶段 SOP，依次是目标、状态、上下文、分块、链路、校准、验证、回写；每阶段的完成判据见 [collaboration-contract.md](references/collaboration-contract.md) 的「8 阶段协作 SOP」节，委派型任务的待确认点收账与待办格式见同文的「待确认点决策收账」「待办记录格式」节。第四步用 Gate 证据做后置断言，不用「我觉得对了」。

| 置信度 | 动作 |
| --- | --- |
| >90% | 自动执行 |
| 60-90% | 执行并标记 |
| 30-60% | 暂停问用户 |
| <30% | 拒绝 |
| 越红线 | 一律拒绝 |

出现偏航信号就停下回到契约：绕过成功标准、跳过中间产物、用主观判断代替客观证据、把单个阶段当成全局完成。

## 记忆

| 项 | 约定 |
| --- | --- |
| 索引 | `MEMORY.md` 配合 `.claude/memory/`，不入库 |
| 写入位置 | 项目 `AGENTS.md` 的「记忆」段，不另产 rules |
| 团队知识 | 写 rules、pitfalls、docs，不进 memory |
| 机器私有 | 写 `project.local.yaml` |

## 验证门禁

任务完成前跑项目门禁，用证据做后置断言：编译与类型、架构约束、单元测试、集成与 E2E，AC 样例变异是条件门。门禁顺序与判定以项目 `.claude/rules/verification-gates.md` 为准，底稿见 `harness:project-harness`；性能验证由 `performance` 插件按发布或里程碑执行。

判定口径与命令以项目 `.claude/rules/verification-gates.md` 为准；门禁底稿加载 `harness:project-harness`，取其 `references/verification-gates.md`。项目侧命令一律走 `scripts/` 脚本入口，规则只写入口。

## 代码探索

结构性代码问题先查 CRG 图谱，覆盖定义、调用链、影响面、执行路径、测试覆盖与跨仓找码；非代码文本用 Grep。CRG 不可用时走 [code-exploration.md](references/code-exploration.md) 的降级链。

项目侧不产 `.claude/rules/code-exploration.md`，原则与硬约束进 `AGENTS.md` 的「代码探索」段。`repo_root` 共享配置放 `project.yaml` 的 `nexusops.code_review_graph`（缺省项目根），绝对路径覆盖放 `project.local.yaml`，不入 git。CRG 工具参数与工作流加载 `code-review-graph:code-review-graph`。

## 载体分工

同一条事实只留一个载体，其他载体只写一行指针。

| 信息 | 唯一载体 |
| --- | --- |
| 技术栈、版本、依赖、目录、起测命令 | `AGENTS.md` |
| 每任务机制约束（Gate、契约、memory、红线） | `.claude/rules/*.md` |
| 完整陷阱与判例 | `.claude/pitfalls/*.md` |
| memory 条目 | `MEMORY.md` 配合 `.claude/memory/` |
| 详细知识与方法论 | `docs/` 或插件 skill |

完整判据见 [context-layering.md](references/context-layering.md)。

## 上下文骨架

`/harness:new-project` 用以下模板建骨架：`AGENTS.md` 写成 100–200 行的地图；`docs/README.md` 做目录表；`MEMORY.md` 是空索引；另建 `project.local.yaml` 与 `.example` 模板，以及 `.claude/commands/project-workspace.md` 工作空间初始化命令。模板见 [context-template.md](references/context-template.md)。

## 版本管理

版本方法与提交前版本冻结门禁读 `harness:version-management` 的 `references/versioning.md`（该 skill 禁自动加载）。退役契约对账由 `/harness:update` 消费 [retired-contracts.md](references/retired-contracts.md)。

本 skill 保留三件默认装：署名校验 [check-ai-signature.sh](references/scripts/check-ai-signature.sh) 挂 commit-msg；提交门禁 [commit-gate.sh](references/scripts/commit-gate.sh) 挂 pre-commit；会话溯源 [provenance.mjs](references/scripts/provenance.mjs) 挂 commit-msg 与 post-commit。

## 陷阱三层

陷阱分三层：红线精选与索引放 `.claude/rules/known-bad-patterns.md`，自动加载；完整清单放 `.claude/pitfalls/<stack>-pitfalls.md`，按需加载；底稿在 `project-scaffold/references/pitfalls/`，由 init 自 seed。三层结构约定见 [pitfalls-layout.md](references/pitfalls-layout.md)。python 与 go 没有底稿，项目侧发现后填实。

## 红线

- 不凭记忆，以 reference 原文为准，reference 是团队裁定的唯一真相源。
- 项目专属内容（部署、主题、架构）不进本 skill；各项目不同，本 skill 只给通用骨架。
- agent 运行时 Grep 项目代码现状，不凭记忆假设。
- 不读项目本地 `.claude/rules/` 取知识，通用方法论不依赖项目本地规则。
