---
name: requirements-design
description: "当用户要判断需求文档放哪条链、定 story 与 spec 的边界、做需求文档独立质检，或提到 epic-feature-story 文档体系时使用。"
user-invocable: false
---

# 需求文档方法论

文头、目录和状态台账由 `nexusops-knowledge` CLI 生成，不手写。下文目录都在项目 `docs/` 下。

## 一、需求分流

按需求成熟度决定落点，并给出理由：做、不做、先做还是后做。

- 还在脑暴、方案飘忽：走 `pm-brainstorm`，创意清单进 `docs/backlog/`，不提前结构化。
- 有需求池要排序或规划 Sprint：走 `pm-prioritize`，结果进 `docs/backlog/`。
- 已确认要做、能写成产品规格：进 `docs/requirements/`，由 `pm-prd` 写 epic、`pm-story-split` 拆 story。
- story 进入技术设计：补 `docs/spec/` 契约，边界见下一节。
- 跨多个 epic 或 feature 的系统架构：进 `docs/architecture/`。

单个 PM 动作直接调对应的 `/product-design:pm-brainstorm`、`pm-prd`、`pm-story-split` 或 `pm-prioritize`；本 skill 管路由、边界和独立质检。

## 二、story、契约与交付设计的边界

- story 写做什么：用户故事、AC、业务规则和字段约束取值。
- story 契约写长期怎么约束：范围边界、结果锚点、D 决策、债索引和验收锚点。
- 交付设计 `DESIGN.md` 写这次怎么实现：链路、分层、组件、文件落位、API、数据和性能。
- story 契约每个 story 必产，进 `docs/spec/`；基线只在至少两个 story 共享非平凡设计时建。
- D 决策定义在契约或基线，不写进交付设计。

技术契约、feature 基线与 D 决策的产出规则归`product-design:spec-design` skill；本 skill 只定三层边界。

## 三、story 的产品视角与结构

story 从产品和用户视角写，只写用户可观察的行为与约束。

- 该写：用户故事，写清作为谁、我希望、以便；AC 用 Given-When-Then 写业务行为；业务规则、字段约束取值、筛选项、交互流程和异常反馈。
- 禁写：权限码、API 路径、类名、方法名、技术机制、DB 字段、实现口径（更新策略、存储或序列化、操作顺序、并发、单号生成）和字段呈现细节（顺序、分组、空态、文案、控件）。
- 必含结构：用户故事、AC、业务规则、字段约束表、非目标和依赖。含输入、写入或状态流转的 story 必须有字段约束表；没有就判需求不全。
- 判定口诀：产品经理或用户关心，留下；程序员关心，移走。

## 四、状态与目录

- 状态只写在 feature 的 `status.yaml`，四态是 `planned`、`in_progress`、`blocked`、`implemented`。
- `in_progress` 必须填 `remaining`，逐条列未完成项；`implemented` 必须填 `evidence`，至少一条。
- 不新增「部分实现」状态；部分完成用 `in_progress` 加 `remaining` 表达。
- 唯一写入口是 `nexusops-knowledge docs status set <story-id> <status> --evidence <...> --remaining <...>`。
- Markdown 文头和正文都不写状态。写了就与台账形成双源，汇总会失真。

目录、文头、生命周期和存量迁移见 [requirements-lifecycle.md](references/requirements-lifecycle.md)。

## 五、AC、R 与字段约束

- 一条 AC 只含一个可独立判定的结果和一个 Given 分支；同一操作下的字段集、必填标记、提示文案和初始值分别成条。
- 每条 story 至少一条正常 AC 和一条异常 AC；含输入、写入或状态流转的，再加一条边界 AC。
- 一条 R 只表达一个可独立失败的谓词；构造一个输入能让子句 A 失败而 B 成立，就必须拆条。
- 字段约束表一行一个维度，每行写约束值、业务理由和越界 AC；缺任一列判约束不完整。
- 字段约束取值只写在 story；spec 契约、feature 基线、交付设计和代码只引用 `R<n>`，不重抄取值。
- 产品级规则只收业务拍板的值；更新策略、存储口径、操作顺序、并发策略和呈现工艺归交付设计、契约或 `architecture/`。

写 story 的完整产品视角、AC/R 细则与文档风格见 `product-design:pm-story-split` 正文；需要正反例时读 [cases-e2e.md](references/cases-e2e.md)。

## 六、独立质检

质检在独立会话里做，不共享写作者的上下文。逐项判，任一项不通过就出违规清单。

业务规则：

- 遗漏分支、矛盾规则、未覆盖边界都要点名，不能只写「需补充」。
- 含用户输入的 story 没有字段约束表，判需求不全。

产品视角：

- AC 的主语是用户行为。出现「拉取」「返回」「调用」这类接口动词，或结果是字段清单，判技术设计混入需求。
- story 正文出现权限码、API 路径、类名或技术机制，判技术污染。

原子性与单源：按上一节的六条判据逐条核，任一不满足即判违规；同一个约束在 AC 和 R 两处定义，判双源。

判定用 `PASS`、`CONDITIONAL_PASS` 或 `FAIL`，输出违规清单（位置、证据、改法）、漏洞清单和判定理由。

核对或分配 story、AC、R、BR 的 ID 时，读 `product-design:pm-story-split` 的 `references/identifiers.md`；D 与 ADR 的 ID 归`product-design:spec-design` skill。
