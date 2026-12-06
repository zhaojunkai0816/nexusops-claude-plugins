---
description: 需求设计入口：从需求想法或议题产出 epic-feature-story 三层定稿需规。当用户要「需求设计、写需规、需求拆解定稿、epic/feature/story 拆分」或提到需求文档、需求评审时使用。
argument-hint: "<需求描述或标识，如：做认证管理，覆盖登录/个人资料>"
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
disable-model-invocation: true
---

# /agile-dev:design

主会话当产品负责人（PO）：调度 PM、汇总定稿、拍板。写需求文档归 product-manager，PO 不亲自写。

开工：

- TodoWrite 建阶段清单。进入 in_progress、完成 completed。
- 开跑预告人工决策点：需求归属、评审 FAIL 返工最多 2 轮、多方案取舍。
- 收尾给下一步精确命令：`/agile-dev:director <specId>`。
- `$ARGUMENTS` 按自由文本理解。缺关键项用 AskUserQuestion 问。

## 输入

- 需求简述或标识（epic / feature 名、一句话需求）。说不清 → AskUserQuestion。
- 存量逆向（给现有系统补需规、从代码整理需求）→ 转 `/refactor:specs <范围>`。
- 脑暴路数：默认按复杂度 1-2 个 PM。多方向先问要不要多方案、几路。
- 归属与落盘能按现状推断就自主定，开工报一句。属于用户拍板的才问。

## 步骤表

| # | 动作 | 产物 | 完成判据 | 按需读 |
| --- | --- | --- | --- | --- |
| 1 | 读文档落点 | 落点约定 | AGENTS.md 目录段已读；缺失跳过不臆造 | — |
| 2 | 建交付工作空间 | `INTENT.md` | 目录、INTENT、.gitignore 齐 | [intent.md](../skills/agile-delivery-flow/references/templates/intent.md) |
| 3 | 派 PM 脑暴 | 1-2 份需求方案 | 每份含主方案、备选、归属、待确认 | [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md) |
| 4 | PO 汇总定稿 | epic/feature/story 三层 | 产品红线扫过；粒度自查过 | `product-design:product-design-method` |
| 5 | product-reviewer 评审 | verdict | PASS 或 CONDITIONAL；FAIL 最多 2 轮 | — |
| 6 | 落盘 | `docs/requirements/...` | 相对链接、可读性、docs check 0 | — |
| 7 | 学习沉淀与输出 | 报告 | 沉淀项或无；下一步命令可粘贴 | `ainmm:ainmm-self-improving` |

## 文档落点

- 读根 `AGENTS.md`「目录结构」段的「文档落点」。
- 缺失跳过，不凭记忆。
- 存量 `docs-convention.md` / `docs/ainmm-docs-contents.md` 检测到也读，并提示 `/ainmm:ainmm-update` 迁移。

## 交付工作空间

- `mkdir -p .claude/delivery/<YYYYMMDDHHmmss>-<slug>/`，时间用 `date +%Y%m%d%H%M%S`。
- 按 [intent.md](../skills/agile-delivery-flow/references/templates/intent.md) 填 `INTENT.md`，`status=active`，`refs` 先空，定稿后补。
- 此阶段只写 `INTENT.md`。`DECISIONS.md` 有决策才建。`PLAN/DESIGN/TODO` 有内容再写。
- 确保 `.gitignore` 有 `.claude/delivery/**/attachments/`。
- 过程文件永久保留。`docs/` 只收非派生知识，不复制交付内容。

## 派 PM

- 默认 1-2 个，按复杂度。多方案先问用户。
- 任务书按 [task-brief.md](../skills/agile-delivery-flow/references/templates/task-brief.md)。
- 传需求议题、文档落点、三层产出要求。
- 三层产出：epic `_index` 草案、feature 划分、各 story 草案。
- 模板用 `product-design:pm-prd` / `product-design:pm-story-split`，PM 自载。
- 既有 feature 增量先读兄弟 story 与拆分轴。
- 独立上下文、互不共享。各出主方案、备选思路、建议归属、待确认点。
- todolist 可分组，每组一个 PM 并行。

## PO 职责

| 职责 | 动作 |
| --- | --- |
| 调度 | 按复杂度派 1-2 个 PM，多方案或分组同批并行 |
| 汇总 | 合并去重、择优；多方案按业务价值、成本、风险取舍 |
| 优先级 | 按业务价值、紧迫度、依赖排序；多需求时加载 `product-design:pm-prioritize` |
| 归属 | 按内容推断 epic/feature；不清就问用户，不臆造 |
| 价值 | 偏离业务目标时叫停或调整方向 |

## 产品视角红线

- 禁权限码、API 路径、类名方法名、技术机制（scope、乐观锁、Redis、Flyway）。
- 禁 DB 字段表结构、接口字段清单当 AC。
- 禁实现口径（数据更新策略、存储形态、操作顺序、并发策略、单号生成）。
- 用户故事主语必须是用户，不能是「系统」。
- AC 主语必须是用户行为，不能是「拉取 / 返回 / 调用」等接口动词。
- 一条 AC 只装一个可独立判定的结果、一个 Given 分支。
- 判定：产品经理或用户关心的留下，程序员关心的去掉。

## 三层需求结构

| 层 | 产物 | 内容 |
| --- | --- | --- |
| epic | `docs/requirements/epic-<kebab>/_index.md` | epic 概述、各 feature 描述、实现顺序、状态「待实现」 |
| feature | `feature-<kebab>/` 目录 | feature 划分；无独立索引，描述只在 epic 索引写一次 |
| story | `story-<语义标识>.md` | 用户故事、Given-When-Then AC、业务规则与字段约束表、非目标 |

- story 文件名取内容语义，禁 `<域>-<NNN>` 编号。
- frontmatter：`id` / `title` / `type` / `epic` / `feature`；story 不写 status。
- 单 story 小需求同样落三层。单文件出口只有无文档库 fallback。

## 定稿自查

- AC 一条一个可判定结果、一个 Given 分支。同一结果的自然多 UI 效果不拆。
- 每条 R 一个可独立失败的谓词。同一谓词的多组边界值不算多条。
- 业务规则与 AC 互补不复述。同一约束单处定义。每条 R 有 AC 承接或注明不可验收。
- 业务规则四查：遗漏分支、矛盾规则、未覆盖边界、不合理假设。
- 含输入、数据写入、状态流转的 story 有字段约束表：一行一个约束维度，值 + 业务理由 + 越界 AC。
- 约束取值单源在 story。story 契约与交付设计只引用 R 编号。
- 含输入的 story 至少一条边界 AC。story 不写状态字段。
- story 粒度：一个用户目标、一个可独立交付交互域。AC 数 ≥ 兄弟中位数 2 倍或 >20 须给不拆理由。
- 业务对象或隔离维度不同 → 新建 feature，不硬挂。
- 拆分或重编号时列出 story 契约、交付设计、测试、映射表等引用方，同批更新。

## 评审门

调 `agile-dev:product-reviewer`，独立会话，只投喂定稿三层全文，不投喂脑暴与汇总过程。

评审维度：目标与价值、完整性、一致性、可测性、范围边界、规范。每维按「定稿自查」逐条核。

- 结论：PASS / CONDITIONAL_PASS（仅命名建议）/ FAIL。
- FAIL：PO 按违规清单修定稿。需要新方案再调 PM，重审。最多 2 轮，仍 FAIL 停下问用户。
- 一批 todolist 含多个互不相关 feature 时可拆多个 reviewer 并行。同一需求内部保持单评审整体看。

## 落盘

主会话统一写文件；PM 与 reviewer 只返回内容，不碰文件。

- epic 层：`docs/requirements/epic-<english-kebab>/_index.md`。新建写全稿，既有写增量段。
- feature 层：建 `feature-<english-kebab>/` 子目录。
- story 层：`docs/requirements/epic-<name>/feature-<name>/story-<语义标识>.md`。
- 无文档库：建轻量交付卡，需求稿落 `.claude/delivery/<id>/PRODUCT.md`，技术设计落 `DESIGN.md`，并说明。
- 引用项目内文件用 markdown 相对链接。
- 禁绝对路径。
- 可读性：块 ≤300 字、列举即列表、标题不跳级、禁嵌套全角括号。
- 落盘后跑 `nexusops-knowledge docs check`，ERROR 零。
- 回写 `.claude/delivery/<id>/INTENT.md` 的 `refs.story` 与 `refs.spec`。交付目录只引用，不复制正文。
- verdict 回主会话。进入交付时 verdict → `SUMMARY.md`，整改项 → `DECISIONS.md`。
- 呈现详设不在本命令产。交互与视觉设计走 `/agile-dev:ui`。

## 决策与风险

每次 Agent 返回后：

- 子代理报待确认点 / 遗留风险：问题、为什么需要决策、建议含推荐、回退。缺要素退回重报。
- 能自主决定 → 直接定，记一行到 `.claude/delivery/<id>/DECISIONS.md`。
- 需要用户拍板 → 一次汇总问清。产品语义、AC、范围变化、需求归属不清、与用户意图冲突必须问。
- 遗留风险 → 记一行，汇总告知。
- 有未解决且必须用户拍板的事项 → 不宣称交付。汇总单列「待你确认」并说明为什么必须你定。

## 执行规则

- 评审门独立：reviewer 只看定稿，不共享 PO 汇总与 PM 方案。
- 主会话落盘：agent 只返回内容。
- 不臆造：落点约定缺失、需求归属不清 → 问用户。
- reviewer FAIL 不落盘定稿；PO 修后重审。
- PO 不亲自写需求文档；方案归 PM。
- 并行只用于独立单元：PM 脑暴与互不相关 feature 的评审可并行；汇总、定稿、落盘串行。

## 相关

- 角色：`agile-dev:product-manager`、`agile-dev:product-reviewer`
- 调研：`agile-dev:general-agent`；只调研，不产出需求文档。
- 方法论：`product-design:product-design-method`
- 按需：`product-design:pm-prioritize`
- 模板：`product-design:pm-prd`、`product-design:pm-story-split`
- 下一步：`/agile-dev:director <specId>`
