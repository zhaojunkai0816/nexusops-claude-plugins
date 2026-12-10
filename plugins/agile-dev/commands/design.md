---
description: "当用户要「需求设计、写需规、需求拆解定稿、epic/feature/story 拆分」或提到需求文档时使用。"
argument-hint: "<需求描述或标识，如：做认证管理，覆盖登录/个人资料>"
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /agile-dev:design

主会话当产品负责人（PO）。你负责调度 PM、汇总定稿、拍板。需求文档由 product-manager 写，PO 不亲自写。

## 开工

先用 Skill 工具加载 `agile-dev:agile-delivery-flow` 和 `product-design:requirements-design`。

1. 用 TodoWrite 建阶段清单。
2. 向用户预告要拍板的点：需求归属、评审 FAIL 后最多返工 2 轮、多方案怎么取舍。
3. 把 `$ARGUMENTS` 当自由文本读。缺关键项用 AskUserQuestion 问。
4. 收尾给下一步命令：`/agile-dev:director <specId>`。

## 流程总览

| 阶段 | 产物 | 完成标准 |
| --- | --- | --- |
| 文档落点与工作空间 | `INTENT.md`、`.gitignore` | 读过 AGENTS.md 目录段；目录、INTENT、.gitignore 齐 |
| 派 PM | 1 到 2 份需求方案 | 每份有主方案、备选、归属、待确认 |
| PO 汇总定稿 | epic、feature、story 三层 | 产品红线、业务规则两节与粒度自查过 |
| 评审门 | verdict | PASS 或 CONDITIONAL_PASS；FAIL 最多 2 轮 |
| 落盘 | `docs/requirements/` 三层文档 + feature `status.yaml` | 相对链接可用；可读性过；台账覆盖全部 story；docs check 0 ERROR |
| 学习沉淀与输出 | 报告、下一步命令 | 沉淀项写清或记「无」；下一步命令能粘贴 |

## 输入

- 需求简述或标识，比如 epic 名、feature 名、一句话需求。说不清就问。
- 存量逆向，比如给现有系统补需规、从代码整理需求：转 `/refactor:specs <范围>`。
- 脑暴默认按复杂度派 1 到 2 个 PM。多方向先问用户要几路方案。
- 归属和落点能按现状推断就自主定，开工报一句。属于用户拍板的才问。

## 文档落点与工作空间

### 文档落点

读根 `AGENTS.md` 的「目录结构」段，找「文档落点」。缺失就跳过，不凭记忆。

### 交付工作空间

1. 建目录：`mkdir -p .claude/delivery/<YYYYMMDDHHmmss>-<slug>/`。时间用 `date +%Y%m%d%H%M%S`。
2. 按 intent.md 填 `INTENT.md`。`status=active`，`refs` 先空，定稿后补。模板见 [intent.md](../skills/agile-delivery-flow/references/templates/intent.md)。
3. 这个阶段只写 `INTENT.md`。有决策才建 `DECISIONS.md`。`PLAN`、`DESIGN`、`TODO` 有内容再写。
4. 确认 `.gitignore` 有 `.claude/delivery/**/attachments/`。过程文件永久保留。

## 派 PM

- 默认派 1 到 2 个，按复杂度定。要多方案先问用户。
- 任务书按 task-brief 填。传需求议题、文档落点、三层产出要求。模板见 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md)。
- 三层产出是：epic `_index` 草案、feature 划分、各 story 草案。模板 `product-design:pm-prd` 和 `pm-story-split` 由 PM 自己加载。
- 既有 feature 做增量时，先让 PM 读兄弟 story 和拆分轴。
- PM 各跑各的上下文，互不共享。每份方案都要有主方案、备选思路、建议归属、待确认点。
- todolist 可以分组，每组派一个 PM 并行。PM 脑暴可以同批并行；汇总、定稿、落盘串行。

完成标准：每份方案有主方案、备选、归属、待确认。

## PO 汇总定稿

- 调度：按复杂度派 1 到 2 个 PM。多方案或分组可以同批并行。
- 汇总：合并去重、择优。多方案按业务价值、成本、风险取舍。
- 优先级：按业务价值、紧迫度、依赖排序。多需求时加载 `product-design:pm-prioritize`。
- 归属：按内容推断 epic 或 feature。不清楚就问用户，不臆造。
- 价值：方案偏离业务目标时叫停，或调整方向。

完成标准：产品红线、业务规则两节（不变量 / 跨 AC 约束与字段约束表）与粒度自查过。

## 评审门

调 `agile-dev:product-reviewer`，用独立会话。只投喂定稿的三层全文，不投喂脑暴和汇总过程。

- 结论只有三种：PASS、CONDITIONAL_PASS（只剩命名建议）、FAIL。
- 评审不可用或判不了，记 `SKIP(未验: 原因)`，不落盘定稿，停下问用户。缺料但能补验，记 `SKIP(替代补验: 手段)`，不算 PASS。
- FAIL 时，PO 按违规清单修定稿。需要新方案就再调 PM，然后重审。最多 2 轮，仍 FAIL 就停下问用户。
- 多个互不相关的 feature 可以拆多个 reviewer 并行。同一个需求内部保持一个评审整体看。

完成标准：PASS 或 CONDITIONAL_PASS；FAIL 最多返工 2 轮。

## 落盘

主会话统一写文件。PM 和 reviewer 只返回内容，不碰文件。

- epic 层：写 `docs/requirements/epic-<english-kebab>/_index.md`。新建写全稿，既有写增量段。
- feature 层：建 `feature-<english-kebab>/` 子目录；同批建 `status.yaml`，登记本 feature 全部 story 为 `planned`（story ID 为 key；状态规则见 `product-design:requirements-design` 的 `requirements-lifecycle`「生命周期与状态台账」节）。
- story 层：写 `docs/requirements/epic-<name>/feature-<name>/story-<语义标识>.md`；文头不写 `status`。
- 没有文档库时，建轻量交付卡。需求稿落 `.claude/delivery/<id>/PRODUCT.md`，技术设计落 `DESIGN.md`，并在报告里说明。
- 站内文件用 markdown 相对链接，禁绝对路径。
- 可读性：单块不超过 500 字、列举用列表、标题不跳级。
- 落盘后跑 `nexusops-knowledge docs check`，ERROR 必须为零。
- 回写 `INTENT.md` 的 `refs.story` 和 `refs.spec`。交付目录只引用，不复制正文。
- verdict 回主会话。进入交付时，verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`。
- 呈现详设不在本命令产。交互和视觉设计走 `/agile-dev:ui`。

完成标准：相对链接可用；可读性过；feature `status.yaml` 覆盖全部 story；docs check 0 ERROR。

## 学习沉淀与输出

- 用 Skill 工具加载 `harness:harness-self-improving`，按五类学习事件和重复操作判定。有沉淀项就落项目既有载体，没有记「本轮无沉淀项」。
- 输出报告，给下一步命令：`/agile-dev:director <specId>`，附一行理由。

完成标准：沉淀项写清或记「无」；下一步命令能粘贴。

## 决策与风险

子代理只报待确认点与遗留风险，主会话做决策。能自主定的记一行「结论 + 理由 + 回退」到 `DECISIONS.md`；产品语义、AC、范围变化、归属不清、与用户意图冲突必须问。有待确认项不宣称交付。

## 执行规则

- 评审门独立：reviewer 只看定稿，不共享 PO 的汇总和 PM 的方案。
- 主会话落盘：agent 只返回内容。
- 不臆造：落点约定缺失、需求归属不清，就问用户。
- reviewer FAIL 时不落盘定稿。PO 修完再重审。
- PO 不亲自写需求文档，方案归 PM。
- 并行只用于独立单元：PM 脑暴和互不相关 feature 的评审可以并行。汇总、定稿、落盘串行。

## 相关

- 角色：`agile-dev:product-manager`、`agile-dev:product-reviewer`
- 调研：`agile-dev:general-agent`。只调研，不产出需求文档。
- 方法论：按需加载 `product-design:pm-prioritize`。
- 模板：`product-design:pm-prd`、`product-design:pm-story-split`。
- 下一步：`/agile-dev:director <specId>`。
