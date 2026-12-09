---
name: ainmm-norms
description: "用户要「定协作流程、定置信度路由、写协作 SOP、定 memory 存放约定、配 project.local.yaml、定 Gate 验证门、定陷阱清单分层、选代码探索方式、写 AGENTS.md 骨架」时加载。AINMM 协作规范方法论。"
user-invocable: false
---

# ainmm-norms

## 协作契约

执行任务四步：

1. 前置断言：复述目标与可验证成功标准。
2. 置信度路由：按表决定自动、标记、暂停或拒绝。
3. 8 阶段 SOP：目标 → 状态 → 上下文 → 分块 → 链路 → 校准 → 验证 → 回写。每阶段完成判据见 [collaboration-contract.md](references/collaboration-contract.md) 的「8 阶段协作 SOP」节。委派型待确认点收账与待办格式见同文「待确认点决策收账」「待办记录格式」节。
4. 后置断言：用 Gate 证据，不用「我觉得对了」。

| 置信度 | 动作 |
| --- | --- |
| >90% | 自动执行 |
| 60-90% | 执行并标记 |
| 30-60% | 暂停问用户 |
| <30% | 拒绝 |
| 越红线 | 一律拒绝 |

偏航信号：绕过标准、跳过产物、主观代客观、混淆阶段全局。触发即停，回归契约。

## 记忆

| 项 | 约定 |
| --- | --- |
| 索引 | `MEMORY.md` + `.claude/memory/`，不入库 |
| 写入位置 | 项目 `AGENTS.md`「记忆」段，不另产 rules |
| 团队知识 | rules / pitfalls / docs，不进 memory |
| 机器私有 | `project.local.yaml` |

## 验证门禁

任务完成前跑 Gate，用证据做后置断言。

| 门 | 内容 |
| --- | --- |
| Gate1 | 编译 / 类型 |
| Gate2 | 架构约束 |
| Gate3 | 单元测试 |
| Gate4 | 集成 / E2E |
| Gate6 | AC 样例变异，条件门 |

- 性能验证由 `performance` 插件按发布 / 里程碑执行。
- 判定口径与命令以项目 `.claude/rules/verification-gates.md` 为准。
- 底稿在 `ainmm:project-harness` 的 `references/verification-gates.md`。
- 项目侧命令走 `scripts/` 脚本入口，规则只写入口。

## 代码探索

| 场景 | 动作 |
| --- | --- |
| 结构性代码问题 | 先查 CRG 图谱：定义、调用链、影响面、执行路径、测试覆盖、跨仓找码 |
| 非代码文本 | Grep |
| CRG 不可用 | 走降级链（见下方） |

- 降级链细节见 [code-exploration.md](references/code-exploration.md)。
- 项目侧不产 `.claude/rules/code-exploration.md`。
- 原则与硬约束进 AGENTS.md「代码探索」段。
- `repo_root` 共享配置放 `project.yaml` 的 `nexusops.code_review_graph`（缺省项目根）。
- 绝对路径覆盖放 `project.local.yaml`，不入 git。
- CRG 工具参数与工作流见 `code-review-graph:code-review-graph`。

## 载体分工

同一条事实只留一个载体；其他载体只写一行指针。

| 信息 | 唯一载体 |
| --- | --- |
| 技术栈 / 版本 / 依赖 / 目录 / 起测命令 | `AGENTS.md` |
| 每任务机制约束（Gate / 契约 / memory / 红线） | `.claude/rules/*.md` |
| 完整陷阱与判例 | `.claude/pitfalls/*.md` |
| memory 条目 | `MEMORY.md` + `.claude/memory/` |
| 详细知识 / 方法论 | `docs/` 或插件 skill |

完整判据见 [context-layering.md](references/context-layering.md)。

## 上下文骨架

`/ainmm:project-new` 用以下模板：

- AGENTS.md：100-200 行地图。
- `docs/README.md`：目录表。
- `MEMORY.md`：空索引。
- `project.local.yaml(.example)`。
- `.claude/commands/project-workspace.md`（工作空间初始化命令）。

模板见 [context-template.md](references/context-template.md)。

## 版本管理

版本方法与 Gate0 见 `ainmm:version-management`。退役契约对账由 `/ainmm:harness-update` 消费 [retired-contracts.md](references/retired-contracts.md)。

本 skill 保留三件默认装：

- 署名校验：[check-ai-signature.sh](references/scripts/check-ai-signature.sh)（commit-msg）。
- 提交门禁：[commit-gate.sh](references/scripts/commit-gate.sh)（pre-commit）。
- 会话溯源：[provenance.mjs](references/scripts/provenance.mjs)（commit-msg / post-commit）。

## 陷阱三层

| 层 | 载体 | 加载 |
| --- | --- | --- |
| 红线精选与索引 | `.claude/rules/known-bad-patterns.md` | 自动 |
| 完整清单 | `.claude/pitfalls/<stack>-pitfalls.md` | 按需 |
| 底稿 | `harness-init/references/pitfalls/` | init 自 seed |

三层结构约定见 [pitfalls-layout.md](references/pitfalls-layout.md)。python / go 无底稿，项目侧发现后填实。

## 红线

- 不凭记忆，以 reference 原文为准。reference 是团队裁定的唯一真相源。
- 项目专属内容（部署 / 主题 / 架构）不在本 skill。各项目不同，本 skill 只给通用骨架。
- agent 运行时 Grep 项目代码现状。
- 不读项目本地 `.claude/rules/` 取知识。通用方法论不依赖项目本地规则。
