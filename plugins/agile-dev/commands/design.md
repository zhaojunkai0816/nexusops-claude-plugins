---
description: 需求设计入口：从需求想法或议题产出 epic-feature-story 三层定稿需规。当用户要「需求设计、写需规、需求拆解定稿、epic/feature/story 拆分」或提到需求文档、需求评审时使用。
argument-hint: "<需求描述或标识，如：做认证管理，覆盖登录/个人资料>"
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /agile-dev:design

主会话当产品负责人（PO）。你负责调度 PM、汇总定稿、拍板。需求文档由 product-manager 写，PO 不亲自写。

## 开工先做

先用 Skill 工具加载 `agile-dev:agile-delivery-flow`。

1. 用 TodoWrite 建阶段清单。
2. 向用户预告要拍板的点：需求归属、评审 FAIL 后最多返工 2 轮、多方案怎么取舍。
3. 把 `$ARGUMENTS` 当自由文本读。缺关键项用 AskUserQuestion 问。
4. 收尾给下一步命令：`/agile-dev:director <specId>`。

## 输入

- 需求简述或标识，比如 epic 名、feature 名、一句话需求。说不清就问。
- 存量逆向，比如给现有系统补需规、从代码整理需求：转 `/refactor:specs <范围>`。
- 脑暴默认按复杂度派 1 到 2 个 PM。多方向先问用户要几路方案。
- 归属和落点能按现状推断就自主定，开工报一句。属于用户拍板的才问。

## 步骤

1. 读文档落点。 完成标准：读过 AGENTS.md 的目录段；缺失就跳过，不臆造。
2. 建交付工作空间。 产物是 `INTENT.md`。完成标准：目录、INTENT、.gitignore 齐。读 [intent.md](../skills/agile-delivery-flow/references/templates/intent.md)。
3. 派 PM 脑暴。 产物是 1 到 2 份需求方案。完成标准：每份有主方案、备选、归属、待确认。读 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md)。
4. PO 汇总定稿。 产物是 epic、feature、story 三层。完成标准：产品红线扫过；粒度自查过。读 `product-design:requirements-design`。
5. product-reviewer 评审。 产物是 verdict。完成标准：PASS 或有条件通过；FAIL 最多 2 轮。
6. 落盘。 产物是 `docs/requirements/...`。完成标准：相对链接可用；可读性过；docs check 0 ERROR。
7. 学习沉淀与输出。 产物是报告。完成标准：沉淀项写清，或记「无」；下一步命令能粘贴。读 `harness:harness-self-improving`。

## 文档落点

读根 `AGENTS.md` 的「目录结构」段，找「文档落点」。缺失就跳过，不凭记忆。

## 交付工作空间

1. 建目录：`mkdir -p .claude/delivery/<YYYYMMDDHHmmss>-<slug>/`。时间用 `date +%Y%m%d%H%M%S`。
2. 按 [intent.md](../skills/agile-delivery-flow/references/templates/intent.md) 填 `INTENT.md`。`status=active`，`refs` 先空，定稿后补。
3. 这个阶段只写 `INTENT.md`。有决策才建 `DECISIONS.md`。`PLAN`、`DESIGN`、`TODO` 有内容再写。
4. 确认 `.gitignore` 有 `.claude/delivery/**/attachments/`。过程文件永久保留。

## 派 PM

- 默认派 1 到 2 个，按复杂度定。要多方案先问用户。
- 任务书按 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md) 填。传需求议题、文档落点、三层产出要求。
- 三层产出是：epic `_index` 草案、feature 划分、各 story 草案。模板 `product-design:pm-prd` 和 `pm-story-split` 由 PM 自己加载。
- 既有 feature 做增量时，先让 PM 读兄弟 story 和拆分轴。
- PM 各跑各的上下文，互不共享。每份方案都要有主方案、备选思路、建议归属、待确认点。
- todolist 可以分组，每组派一个 PM 并行。

## PO 职责

- 调度：按复杂度派 1 到 2 个 PM。多方案或分组可以同批并行。
- 汇总：合并去重、择优。多方案按业务价值、成本、风险取舍。
- 优先级：按业务价值、紧迫度、依赖排序。多需求时加载 `product-design:pm-prioritize`。
- 归属：按内容推断 epic 或 feature。不清楚就问用户，不臆造。
- 价值：方案偏离业务目标时叫停，或调整方向。

## 产品视角红线

- 禁写权限码、API 路径、类名、方法名、技术机制，比如 scope、乐观锁、Redis、Flyway。
- 禁把 DB 字段表结构或接口字段清单当 AC。
- 禁写实现口径，比如数据更新策略、存储形态、操作顺序、并发策略、单号生成。
- 用户故事的主语必须是用户，不能是「系统」。
- AC 的主语必须是用户行为，不能是「拉取」「返回」「调用」这类接口动词。
- 一条 AC 只装一个能独立判定的结果、一个 Given 分支。

判断方法：问自己，这是产品经理或用户关心的，还是程序员关心的。前者留，后者去掉。

## 三层需求结构

- epic：写 `docs/requirements/epic-<kebab>/_index.md`。内容有 epic 概述、各 feature 描述、实现顺序、状态「待实现」。
- feature：建 `feature-<kebab>/` 目录。没有独立索引，描述只在 epic 索引写一次。
- story：写 `story-<语义标识>.md`。内容有用户故事、Given-When-Then AC、业务规则与字段约束表、非目标。

- story 文件名取内容语义，禁 `<域>-<NNN>` 编号。
- frontmatter 写 `id`、`title`、`type`、`epic`、`feature`。story 不写 status。
- 单 story 的小需求也要落三层。单文件出口只用于没有文档库的 fallback。

## 定稿自查

逐条过，任一不过就返工。

- 一条 AC 只装一个可判定结果、一个 Given 分支。同一结果的自然多 UI 效果不拆。
- 每条 R 只装一个能独立失败的谓词。同一谓词的多组边界值不算多条。
- 业务规则和 AC 互补，不复述。同一约束只定义一处。每条 R 都有 AC 承接，或注明不可直接验收。
- 业务规则四查：有没有遗漏分支、矛盾规则、未覆盖边界、不合理假设。
- 含输入、数据写入或状态流转的 story 要有字段约束表。一行一个约束维度，写值、业务理由、越界 AC。
- 约束取值只在 story 定义。story 契约和交付设计只引用 R 编号。
- 含输入的 story 至少有一条边界 AC。story 不写状态字段。
- story 粒度：一个用户目标、一个能独立交付的交互域。AC 数是兄弟 story 中位数的 2 倍以上，或超过 20，要给不拆的理由。
- 业务对象或隔离维度不同，就新建 feature，不要硬挂。
- 拆分或重编号时，列出引用方：story 契约、交付设计、测试、映射表。同批更新。

## 评审门

调 `agile-dev:product-reviewer`，用独立会话。只投喂定稿的三层全文，不投喂脑暴和汇总过程。

评审维度有六项：目标与价值、完整性、一致性、可测性、范围边界、规范。每维按「定稿自查」逐条核。

- 结论只有三种：PASS、CONDITIONAL_PASS（只剩命名建议）、FAIL。
- 评审不可用或判不了，记 `SKIP(未验: 原因)`，不落盘定稿，停下问用户。缺料但能补验，记 `SKIP(替代补验: 手段)`，不算 PASS。
- FAIL 时，PO 按违规清单修定稿。需要新方案就再调 PM，然后重审。最多 2 轮，仍 FAIL 就停下问用户。
- 多个互不相关的 feature 可以拆多个 reviewer 并行。同一个需求内部保持一个评审整体看。

## 落盘

主会话统一写文件。PM 和 reviewer 只返回内容，不碰文件。

- epic 层：写 `docs/requirements/epic-<english-kebab>/_index.md`。新建写全稿，既有写增量段。
- feature 层：建 `feature-<english-kebab>/` 子目录。
- story 层：写 `docs/requirements/epic-<name>/feature-<name>/story-<语义标识>.md`。
- 没有文档库时，建轻量交付卡。需求稿落 `.claude/delivery/<id>/PRODUCT.md`，技术设计落 `DESIGN.md`，并在报告里说明。
- 站内文件用 markdown 相对链接，禁绝对路径。
- 可读性：块不超过 300 字、列举用列表、标题不跳级、禁嵌套全角括号。
- 落盘后跑 `nexusops-knowledge docs check`，ERROR 必须为零。
- 回写 `INTENT.md` 的 `refs.story` 和 `refs.spec`。交付目录只引用，不复制正文。
- verdict 回主会话。进入交付时，verdict 落 `SUMMARY.md`，整改项落 `DECISIONS.md`。
- 呈现详设不在本命令产。交互和视觉设计走 `/agile-dev:ui`。

## 决策与风险

每次 Agent 返回后，按下面处理：

- 子代理报待确认点或遗留风险，每条写问题、为什么需要决策、建议（含推荐）、回退。缺要素就退回重报。
- 能自主决定的，直接定，记一行到 `DECISIONS.md`。
- 需要用户拍板的，一次汇总问清。产品语义、AC、范围变化、归属不清、与用户意图冲突，必须问。
- 有未解决且必须用户拍板的事项，不宣称交付。汇总单列「待你确认」。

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
- 方法论：`product-design:requirements-design`。按需加载 `product-design:pm-prioritize`。
- 模板：`product-design:pm-prd`、`product-design:pm-story-split`。
- 下一步：`/agile-dev:director <specId>`。
