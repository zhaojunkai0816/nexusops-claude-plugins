# 交付工作空间（delivery workspace）

> `agile-delivery-flow` skill 的细则 reference，由 SKILL.md 在起跑 / 续接决策点链入。
> 本文件规定交付状态文件、审查结论与证据落点、命名、保留与检索规则。状态在文件，不靠会话记忆；内容要求以本表为准。

## 一、模型

- 一交付一文件夹：`.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`，文件夹直接位于 `.claude/delivery/` 下。
  - 时间戳连续无分隔，字典序 = 时间序。
  - `.claude/specs/` 只读旧兼容：不新建、不写入；旧任务状态恢复仍可读旧 `TASKS.md`。
- 状态文件：
  - `INTENT.md`：有交付卡时必备。
  - `PLAN.md` / `SUMMARY.md`：代码交付路径必备。仅需求设计时 PLAN 写一行、SUMMARY 不写。
  - `TASKS.md`：大批量/多单元交付必备（执行进度）。
  - `PRODUCT.md`：无 docs 需求库时的需求基线（内部工具 / 单点需求）。
  - `TEST-DESIGN.md`：测试设计门触发时。
  - `DESIGN.md` / `DECISIONS.md` / `TODO.md`：按需。
- 设计草稿：`design/` 放 `UI-DESIGN.md`、`ui-states.json`、线框与对比稿等；证据、日志、审查全文放 `attachments/`。
- 决策台账：有卡记 `.claude/delivery/<id>/DECISIONS.md`；无卡不建全局台账，需要留档先建轻量交付卡，同一任务只写一处。
- 审查结论：verdict 与需整改项进 `DECISIONS.md`（需拍板/整改）或 `SUMMARY.md`（最终 verdict）。
  - 不单独为每份审查建报告文件。
- 附件/证据：测试结果、覆盖率、日志、截图、需要留档的审查全文落 `attachments/`；设计草稿落 `design/`。
  - `attachments/` gitignore、禁止入 git，共享证据走 CI artifacts。
  - SUMMARY 只写计数/来源，不链接本地附件。
- 长期知识：架构/领域/UI 等长期设计落 `docs/`，`DESIGN.md` 只链接不复制。
- 永久保留：所有过程文件保留。
  - 被取代在 `INTENT.md` 标 `status`，新交付开新时间戳目录并引用旧目录。

## 二、状态文件表（谁产出 / 谁落盘 / 内容）

| 文件 | 必备 | 谁产出 | 谁落盘 | 内容 | 不写 |
| --- | --- | --- | --- | --- | --- |
| `INTENT.md` | 有卡时 | 主会话 | 主会话 | 目标、范围、非目标、约束、敏感路径、决策权；文头 title/status/epic/feature/risk/task/refs | 需求正文；工作计划 |
| `PLAN.md` | 代码交付时 | 主会话（基于架构的单元/方案） | 主会话 | 单元拆分（每单元带需求出处与类型）、优先级、依赖顺序、文件范围、验收标准、风险 | API 字段/表结构/链路细节；长期语义 |
| `TASKS.md` | 大批量/多单元 | 主会话 | 主会话 | 单元执行状态、提交 sha、门控 verdict、证据路径、返工轮次、隔离与会话（列与状态语义见 [batch-splitting.md](batch-splitting.md)） | 单元拆分/文件范围/验收标准（→ PLAN）；进度另造清单 |
| `PRODUCT.md` | 无 docs 需求库时 | 产品 / 主会话 | 主会话 | 需求目标、范围、非目标、AC、业务规则 | 技术设计；工作计划 |
| `TEST-DESIGN.md` | 测试设计门触发时 | qa-designer | 主会话 | AC 覆盖、断言层、样例变异、结果锚点 | 测试代码；审查报告全文 |
| `DESIGN.md` | 代码交付时 | 架构 / 设计角色 | 主会话 | 交付设计：核心链路叙述、复杂链路图/状态表、分层落位、组件/接口契约、Props、文件落位、API 契约、表结构、迁移、性能热点；实现后以代码/DDL/OpenAPI 为准 | 单元拆分/顺序/文件范围/验收标准（→ PLAN）；长期语义/决策（→ `docs/spec` story 契约 / 基线 / ADR） |
| `DECISIONS.md` | 按需 | 主会话收账（审查 verdict/发现 / 用户拍板） | 主会话 | 自主决定、用户拍板、被拒方案、待确认、遗留风险、需整改的审查发现、已蒸馏链接 | DESIGN 的设计细节；审查报告全文 |
| `SUMMARY.md` | 代码交付时 | 主会话汇总（证据来自 `attachments/` + DECISIONS） | 主会话 | 结果、提交、各门 verdict、测试计数、覆盖与变异覆盖率/检出率、偏离与未做；每条结论/数字带证据指针 | 设计正文；决策正文；审查报告全文；测试日志全文 |
| `TODO.md` | 按需 | 主会话 | 主会话 | 后续迭代、维护监控、技术债、待复核 SKIP、触发条件 | 长期 backlog 正文；重复 DECISIONS 的待确认项 |

- 必备判定：仅需求设计路径 `PLAN.md` 写一行「仅需求设计，不进入实现」，不写 `SUMMARY.md`。
  - 轻量改动未达建卡门槛不建目录；决策与风险需要落盘时建轻量交付卡，不写 `.claude/specs/`。
- 元数据：`INTENT.md` 放 title/status/epic/feature/risk/task/refs，`SUMMARY.md` 放 commits。不重复写 folder ID、路径、日期。
- 按需判定：DESIGN 只在有契约/表结构/链路设计时创建，DECISIONS 只在有拍板/整改项/被拒方案时创建，TODO 只在有剩余项时创建。

`INTENT.md` 文头模板（入口按 `status` 做状态恢复）：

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

- 审查全文默认回主会话，不单独落盘。只有需要长期留档的全文才进 `attachments/` 或 CI artifacts。
- 审查型 agent 不写 `.claude/delivery/`。主会话把 verdict 落 SUMMARY、把需整改项落 DECISIONS、把附件/证据落 `attachments/`。
- `attachments/` 是本地证据目录：`.gitignore` 排除 `.claude/delivery/**/attachments/`。
  - SUMMARY 不写附件路径，只写计数与 runner/命令来源，跨机器共享走 CI artifacts。
- 测试计数从本地 `attachments/` 结果文件重算，不手敲。无法确认时记 `unverified` / `SKIP(未验)`。

### SUMMARY 不偷渡（证据对账）

- 每条结论/数字带证据指针：commit sha / `DECISIONS.md` 行 / `PLAN.md` 单元 / 测试计数来源（runner 命令或 CI artifacts）。
  - 不写本地 `attachments/` 路径。
- 测试计数从 runner 结果文件重算，不手敲。
  - 无法从结果文件确认时记 `unverified` / `SKIP(未验)`，不得写 PASS。
- `git diff --stat` 对照 PLAN 文件范围：范围外改动必须在 `SUMMARY.md` 的「偏离」列出，否则视为偷渡。
- 收尾由独立审查会话做一次 SUMMARY 对账：claims ↔ 证据、计数 ↔ 结果文件、diff ↔ PLAN 范围。
  - 无证据/范围外未列 → important，`INTENT.status` 不得 `done`。
- 主会话自报不算数：`SUMMARY.md` 是证据索引，不是结论自证。

## 四、文件之间不重复

- 一个事实只写一处：状态文件管结论，`DECISIONS.md` 管决定与整改项，`attachments/` 管所有 agent 产出/证据（gitignore、不入 git），`docs/` 管长期知识。其他位置用链接指过去。
- PLAN vs DESIGN：PLAN 管怎么切、先做什么、改哪些文件、怎么验收。DESIGN 管接口长什么样、表怎么建、链路怎么走、失败怎么处理。互不抄。
- INTENT vs PLAN：INTENT 管目标与边界（做与不做、约束与决策权），PLAN 管拆分与顺序。
- PLAN vs `TASKS.md`：同一交付目录内两个文件，均 tracked。
  - `PLAN.md` 管单元拆分/顺序/文件范围/验收标准。
  - `TASKS.md` 管执行进度、提交回写与续接，是唯一进度状态源。
- 交接文件 vs 状态文件：`handoff-<slug>.md` 只记续接所需（frontmatter + 八节），不复制 PLAN / `TASKS.md` 全文。
  - 统一落项目 `.claude/handoff/`，不随任务工作空间走。模板与代数语义见 `guardian:handoff`。
- 长任务执行记录进交接：收尾或交接时，把跑长 Gate、后台子代理、长测试的执行记录写进交接的 `## Executions` 节。
  - 记执行 id / 命令 / running|done|unknown / 产物路径 / consumed|pending，接手会话按实际状态核对，不一律重跑。
- 并行隔离：并行单元用原生 Agent worktree 隔离，工作树路径与分支不入状态文件。
  - `TASKS.md` 只记 `隔离` 与 `会话` 标识，合并后的主分支 sha 回写「提交 sha」列（纪律见 [batch-splitting.md](batch-splitting.md)）。
- DESIGN vs DECISIONS：DESIGN 管设计成什么样，DECISIONS 管裁定依据、被否方案、审查要求改什么。
- story 契约 vs DESIGN：story 契约管长期事实（范围 / 结果锚点 / D 决策 / 债索引），DESIGN 管本次实现（链路 / 落位 / 契约 / 文件）；实现细节不回写契约，长期事实不塞 DESIGN。
- 决策台账单一：同一任务只写一个台账，有卡 `.claude/delivery/<id>/DECISIONS.md`；无卡不建全局台账，需要留档先建轻量卡。
- SUMMARY 只写结果：引用 DECISIONS 与本地证据的结论，不重抄正文，也不写附件路径。
- TODO 只写动作：待确认/取舍留在 DECISIONS，TODO 只放还没做什么。

## 五、设计落点

- 交付设计（核心链路、失败分支、分层落位、组件/接口契约、Props、文件落位、API 契约、表结构、迁移、性能热点）落 `DESIGN.md`，实现后以代码 / DDL / OpenAPI 为准。
- 长期契约（story 契约的范围边界 / 结果锚点 / D 决策 / 债索引；feature 基线的共享呈现；架构蓝图、领域模型、UI 规格、契约语义）落 `docs/` 对应载体。`DESIGN.md` 只写过程设计并链接 docs，不复制；D 决策定义在 story 契约或基线，DESIGN 只引用。
- `DESIGN.md` 默认单文件。特别大时在文件内分节，或另建 `design/` 子目录。
- 设计草稿（`UI-DESIGN.md`、`ui-states.json`、线框与对比稿）落 `design/`；长期契约仍进 `docs/`。
- 设计由架构 / 设计角色产出，主会话落盘。角色 agent 不直接写 `.claude/delivery/`。

## 六、发现与反查

```bash
ls .claude/delivery/                                                 # 时间序
git ls-files '.claude/delivery/**/INTENT.md'                         # 全部交付
find .claude/delivery -type f -path '*/attachments/*' | head         # 全部交付附件/证据（attachments gitignore，不进 git）
git log --all --oneline -- .claude/delivery/                         # 交付历史
git log --all --grep 'Task: 20261118153000-order-export'     # 从代码反查
```

- 交付提交必须带 `Task: <deliveryId>` trailer（交付编排入口的提交步骤内置），否则代码与交付目录断链。
- 交付目录单向引用 docs，docs 不反向引用 delivery。
- 交付目录不链接 `.claude/specs/`，需要共享证据走 CI artifacts。
- `.claude/specs/` 只读旧兼容；新交付不新建、不写入。
- 项目 `.gitignore` 必须有 `.claude/delivery/**/attachments/`，首次建交付目录时由入口补行。

## 七、状态恢复与落盘归属

- 状态恢复由接手会话自己做：起跑读 `INTENT` / `PLAN` / `DESIGN` / `SUMMARY` 判断进度与缺口。
  - 有 `TASKS.md` 时以表为唯一进度源，跳过 done、从首个非 done 单元续接。状态在文件，直接读。
- 落盘统一在主会话：角色 agent 产出内容/报告/证据，主会话落对应状态文件与 `attachments/`。
- 权限边界：审查/设计/需求类 agent 无 Write/Edit，内容回主会话落盘。开发/补测类 agent 有 Write/Edit，只改代码/测试。`.claude/delivery/` 由主会话写。
- 决策台账：有卡记 `.claude/delivery/<id>/DECISIONS.md`；无卡不建全局台账，需要留档先建轻量卡，同一任务只写一处。
- 过程文件永久保留，不删除。

## 八、机检（PostToolUse hook）

`agile-dev` 在写盘与提交后跑 `hooks/scripts/delivery-guard.mjs`，命中以反馈回会话（不拦写盘）：Claude Code 走 stderr，ZCode 走 additionalContext。

- 目录名必须是 14 位时间戳（可带 `-<slug>`）；卡内任意文件写入前必须有 `INTENT.md`。
- `INTENT.md` 文头必须有 `title` 与 `status`（active/blocked/done）；其余键缺失只提示。
- 卡根目录只允许状态文件与 `attachments/`、`design/`；设计草稿放 `design/`，证据放 `attachments/`。`.claude/specs/` 只读旧兼容。
- 写 `SUMMARY.md` 前必须有 `PLAN.md`；写 `attachments/` 前项目 `.gitignore` 必须已排除它。
- `docs/` 不得引用具体交付卡；交付卡可以单向引用 docs。
- 提交改了交付卡却缺 `Task: <id>` trailer，或 trailer 指向不存在的卡，会提示补正。

机检只做确定性判定；内容质量与证据对账仍归审查角色。
