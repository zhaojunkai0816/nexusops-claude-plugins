# 交付工作空间（delivery workspace）

> 本文件规定交付状态文件、审查结论与证据落点、命名、保留与检索规则。状态在文件，不靠会话记忆；内容要求以本表为准。

## 一、模型

- **一交付一文件夹**：`.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`。时间戳连续无分隔，字典序 = 时间序；文件夹直接位于 `.claude/delivery/` 下。
- **状态文件**：有交付卡时 `INTENT.md` 必备；`PLAN.md` / `SUMMARY.md` 在代码交付路径必备（仅需求设计：PLAN 写一行、SUMMARY 不写）；`TASKS.md` 大批量/多单元交付必备（执行进度，gitignore）；`DESIGN.md` / `DECISIONS.md` / `TODO.md` 按需。
- **决策台账**：有交付卡 → `.claude/delivery/<id>/DECISIONS.md`；无交付卡 → `.claude/specs/DECISIONS.md`；同一任务只写一处。无卡任务的决策需要跨会话/跨人可见或长期留档 → 先建交付卡（或把长期结论蒸进 `docs/` / ADR），再记。
- **审查结论**：verdict 与需整改项进 `DECISIONS.md`（需拍板/整改）或 `SUMMARY.md`（最终 verdict）；不单独为每份审查建报告文件。
- **附件/证据**：所有 agent 产出统一落 `attachments/`——测试结果、覆盖率、日志、截图、需要留档的审查全文；`attachments/` **gitignore、禁止入 git**，共享证据走 CI artifacts；SUMMARY 只写计数/来源，不链接本地附件。
- **长期知识**：架构/领域/UI 等长期设计落 `docs/`；`DESIGN.md` 只链接，不复制。
- **永久保留**：所有过程文件保留；被取代在 `INTENT.md` 标 `status`，新交付开新时间戳目录并引用旧目录。

## 二、状态文件表（谁产出 / 谁落盘 / 内容）

| 文件 | 必备 | 谁产出 | 谁落盘 | 内容 | 不写 |
| --- | --- | --- | --- | --- | --- |
| `INTENT.md` | ✅（有卡） | 主会话 | 主会话 | 目标、范围、非目标、约束、敏感路径、决策权；文头 title/status/epic/feature/risk/task/refs | 需求正文；工作计划 |
| `PLAN.md` | ✅（代码交付） | 主会话（基于 architect 的单元/方案） | 主会话 | 单元拆分（每单元带需求出处与类型）、优先级、依赖顺序、文件范围、验收标准、风险 | API 字段/表结构/链路细节；长期语义 |
| `TASKS.md` | 大批量/多单元 | 主会话 | 主会话 | 单元执行状态、提交 sha、门控 verdict、证据路径、返工轮次、隔离与会话 | 单元拆分/文件范围/验收标准（→ PLAN）；进度另造清单 |
| `DESIGN.md` | 按需 | architect / uiux-designer | 主会话 | 过程设计：API 契约、表结构、迁移、核心链路、失败分支；长期设计链接到 `docs/` | 单元拆分/顺序/文件范围/验收标准（→ PLAN）；长期语义/决策（→ docs/ADR） |
| `DECISIONS.md` | 按需 | 主会话收账（审查 verdict/发现 / 用户拍板） | 主会话 | 自主决定、用户拍板、被拒方案、待确认、遗留风险、需整改的审查发现、已蒸馏链接 | DESIGN 的设计细节；审查报告全文 |
| `SUMMARY.md` | ✅（代码交付） | 主会话汇总（证据来自 `attachments/` + DECISIONS） | 主会话 | 结果、提交、各门 verdict、测试计数、覆盖与变异覆盖率/检出率、偏离与未做；每条结论/数字带证据指针 | 设计正文；决策正文；审查报告全文；测试日志全文 |
| `TODO.md` | 按需 | 主会话 | 主会话 | 后续迭代、维护监控、技术债、待复核 SKIP、触发条件 | 长期 backlog 正文；重复 DECISIONS 的待确认项 |

- **必备判定**：仅需求设计路径 `PLAN.md` 写一行「仅需求设计，不进入实现」、不写 `SUMMARY.md`；quick 未达建卡门槛不建目录，决策与风险记 `.claude/specs/DECISIONS.md`。
- **元数据**：`INTENT.md` 放 title/status/epic/feature/risk/task/refs；`SUMMARY.md` 放 commits；不重复写 folder ID、路径、日期。
- **按需判定**：DESIGN 只在有契约/表结构/链路设计时创建；DECISIONS 只在有拍板/整改项/被拒方案时创建；TODO 只在有剩余项时创建。

**`INTENT.md` 文头模板**（入口按 `status` 做状态恢复）：

```yaml
---
title: <交付标题>
status: active            # active | blocked | done
epic: <epic-kebab>
feature: <feature-kebab>
risk: low                 # low | medium | high
task: <specId / 任务标识>
refs:
  story: <需规路径>
  spec: <技术 spec 路径>
---
```

正文写目标、范围、非目标、约束、敏感路径、决策权。`SUMMARY.md` 文头只放 `commits: [<sha>, ...]`。

## 三、审查结论与附件

| 产出 | 落点 | 写什么 |
| --- | --- | --- |
| 产品评审 verdict | `SUMMARY.md` | PASS / CONDITIONAL_PASS / FAIL + 阻断项数 |
| 合规评审 verdict | `SUMMARY.md` | PASS / FAIL + 不符合项数 |
| 代码审查 verdict | `SUMMARY.md` | PASS / block / important 数 |
| QA 验收 verdict | `SUMMARY.md` | 用例数 / 通过 / 失败 / 覆盖 / 变异覆盖率 / 变异检出率 |
| 安全 verdict | `SUMMARY.md` | critical / high findings 数 |
| UX / a11y verdict | `SUMMARY.md` | PASS / CONDITIONAL_PASS / FAIL + 高/中级问题数 |
| 部署健康 | `SUMMARY.md` | 部署状态 + 健康检查 |
| 需整改/需拍板的发现 | `DECISIONS.md` | 一条一行：严重度 + `file:line` + 处置（fix/defer/accept）+ 链接 |
| 附件/证据 | `attachments/` | 测试结果（JUnit/coverage/runner 输出）、日志、截图、需要留档的审查全文；SUMMARY 从这里引用/重算 |

- **审查全文默认回主会话，不单独落盘**；只有需要长期留档的全文才进 `.claude/specs/<id>/` 工作空间或 CI artifacts。
- **审查型 agent 不写 `.claude/delivery/`**；主会话把 verdict 落 SUMMARY、把需整改项落 DECISIONS、把附件/证据落 `attachments/`。
- **`attachments/` 是本地证据目录**：`.gitignore` 排除 `.claude/delivery/**/attachments/`；SUMMARY 不写附件路径，只写计数与 runner/命令来源；跨机器共享走 CI artifacts。
- **测试计数从本地 `attachments/` 结果文件重算**，不手敲；无法确认 → `unverified` / `SKIP(未验)`。

### SUMMARY 不偷渡（证据对账）

- **每条结论/数字带证据指针**：commit sha / `DECISIONS.md` 行 / `PLAN.md` 单元 / 测试计数来源（runner 命令或 CI artifacts）；不写本地 `attachments/` 路径。
- **测试计数从 runner 结果文件重算**：不手敲；无法从结果文件确认 → 记 `unverified` / `SKIP(未验)`，不得写 PASS。
- **`git diff --stat` 对照 PLAN 文件范围**：范围外改动必须在 `SUMMARY.md` 的「偏离」列出，否则视为偷渡。
- **收尾由 `code-reviewer` 做一次 SUMMARY 对账**（独立会话）：claims ↔ 证据、计数 ↔ 结果文件、diff ↔ PLAN 范围；无证据/范围外未列 → important，`INTENT.status` 不得 `done`。
- **主会话自报不算数**：`SUMMARY.md` 是证据索引，不是结论自证。

## 四、文件之间不重复

- **一个事实只写一处**：状态文件管结论，`DECISIONS.md` 管决定与整改项，`attachments/` 管所有 agent 产出/证据（gitignore、不入 git），`docs/` 管长期知识；其他位置用链接指过去。
- **PLAN vs DESIGN**：PLAN 管“怎么切、先做什么、改哪些文件、怎么验收”；DESIGN 管“接口长什么样、表怎么建、链路怎么走、失败怎么处理”。互不抄。
- **INTENT vs PLAN**：INTENT 管“为什么做、不做什么”；PLAN 管“怎么拆、先做哪块”。
- **PLAN vs `TASKS.md`**：同一交付目录内的两个文件——`PLAN.md` 管单元拆分/顺序/文件范围/验收标准（tracked）；`TASKS.md` 管执行进度、提交回写与续接（gitignore，唯一进度状态源）。
- **交接文件 vs 状态文件**：`handoff-<slug>.md` 只记续接所需（frontmatter + 八节），不复制 PLAN / `TASKS.md` 全文；统一落项目 `.claude/handoff/`（不随任务工作空间走），模板与代数语义见 [guardian 交接模板](../../guardian/references/handoff-template.md)。
- **长任务执行记录进交接**：收尾或交接时，把跑长 Gate、后台子代理、长测试的执行记录写进交接的 `## Executions` 节（执行 id / 命令 / running|done|unknown / 产物路径 / consumed|pending），接手会话按实际状态核对，不一律重跑。
- **并行隔离**：并行单元用原生 Agent worktree 隔离，工作树路径与分支不入状态文件；`TASKS.md` 只记 `隔离` 与 `会话` 标识，合并后的主分支 sha 回写「提交 sha」列（纪律见 [batch-splitting.md](batch-splitting.md)）。
- **DESIGN vs DECISIONS**：DESIGN 管“设计成什么样”；DECISIONS 管“为什么这样、否了什么、审查要求改什么”。
- **决策台账单一**：同一任务只写一个台账——有卡 `.claude/delivery/<id>/DECISIONS.md`，无卡 `.claude/specs/DECISIONS.md`。
- **SUMMARY 只写结果**：引用 DECISIONS 与本地证据的结论，不重抄正文，也不写附件路径。
- **TODO 只写动作**：待确认/取舍留在 DECISIONS；TODO 只放“还没做什么”。

## 五、设计落点

- **过程设计**（API 契约、表结构、迁移、核心链路）→ `DESIGN.md`；实现后以代码 / DDL / OpenAPI 为准。
- **长期设计**（架构蓝图、领域模型、UI 规格、契约语义）→ `docs/` 对应载体；`DESIGN.md` 只写过程设计并链接 docs，不复制。
- `DESIGN.md` 默认单文件；特别大时在文件内分节，或另建 `design/` 子目录。
- 设计由 architect / uiux-designer 产出，主会话落盘；角色 agent 不直接写 `.claude/delivery/`。

## 六、发现与反查

```bash
ls .claude/delivery/                                                 # 时间序
git ls-files '.claude/delivery/**/INTENT.md'                         # 全部交付
find delivery -type f -path '*/attachments/*' | head         # 全部交付附件/证据（attachments gitignore，不进 git）
git log --all --oneline -- .claude/delivery/                         # 交付历史
git log --all --grep 'Task: 20261118153000-order-export'     # 从代码反查
```

- 交付提交必须带 `Task: <deliveryId>` trailer（director / quick 提交步骤已内置）；否则代码与交付目录断链。
- 交付目录单向引用 docs；docs 不反向引用 delivery。
- 交付目录不链接 `.claude/specs/`；需要共享证据走 CI artifacts。
- 项目 `.gitignore` 必须有 `.claude/delivery/**/attachments/` 与 `.claude/delivery/**/TASKS.md`；首次建交付目录时由入口补行。

## 七、入口编排

| 入口 | 起跑 | 过程中 | 收尾 |
| --- | --- | --- | --- |
| `/agile-dev:design` | 建时间戳目录 + `INTENT.md` | 定稿后补 `refs.story` / `refs.spec`；产品评审 verdict 回主会话、需整改项落 `DECISIONS.md` | 仅需求设计：`PLAN.md` 写一行、不写 `SUMMARY.md` |
| `/agile-dev:director` | 任务注册确保目录 + `INTENT.md` | **方案批准后必写 `PLAN.md`**；大批量拆分后写 `TASKS.md` 并逐单元回写进度；architect 产出 DESIGN（长期设计链 docs）；审查 verdict 落 SUMMARY、整改项落 DECISIONS、agent 产出/测试结果落 `attachments/` | `SUMMARY.md`；有剩余才 `TODO.md`；`INTENT.status` 改 done/blocked；提交带 `Task: <deliveryId>` trailer |
| `/agile-dev:quick` | 满足建卡门槛才建 + `INTENT.md` + `PLAN.md`（3–5 行） | 有交互/契约细节时 `DESIGN.md`；代码审查 verdict 落 SUMMARY、整改项落 DECISIONS、agent 产出/测试结果落 `attachments/` | `SUMMARY.md`；有剩余才 `TODO.md`；提交带 `Task` trailer；未建卡记 `.claude/specs/DECISIONS.md` |
| `/agile-dev:ui` | 已有工作空间则复用；无则不新建 | 设计规格链 docs/DESIGN；UX/a11y verdict 落 SUMMARY、整改项落 DECISIONS | 无卡时 verdict 与整改项记 `.claude/specs/DECISIONS.md`、随汇总告知 |

- **状态恢复由入口自己做**：`director` 起跑读 `INTENT/PLAN/DESIGN/SUMMARY` 判断进度与缺口；`design` 起跑复用已有 INTENT。状态在文件，入口直接读。
- **落盘统一在主会话**：角色 agent 产出内容/报告/证据，主会话落对应状态文件与 `attachments/`。
- **权限边界**：审查/设计/需求类 agent 无 Write/Edit（内容回主会话落盘）；开发/补测类 agent 有 Write/Edit，只改代码/测试；`.claude/delivery/` 由主会话写。
- **决策台账**：有卡记 `.claude/delivery/<id>/DECISIONS.md`；无卡记 `.claude/specs/DECISIONS.md`；同一任务只写一处。
- 过程文件永久保留，不删除。