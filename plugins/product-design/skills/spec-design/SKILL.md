---
name: spec-design
description: "当要写或核对 story 契约、feature 基线、技术决策 D 或交付设计边界时使用。"
user-invocable: false
---

# spec 契约与 feature 基线

spec 是长期契约，不是本次实现设计。文头与骨架由 `nexusops-knowledge docs new spec-story` 或 `docs new spec-baseline` 生成。下文目录都在项目 `docs/` 下。

## 一、三层边界

- story 写做什么：用户故事、AC、R 和字段约束取值。
- story 契约写长期怎么约束：范围边界、结果锚点、D 决策、债索引和验收锚点。
- 交付设计 `DESIGN.md` 写这次怎么实现：链路、分层、组件、文件、API、数据和性能。
- 一句话：story 定值与行为，契约定长期约束，交付设计定本次实现。

## 二、目录与命名

- 镜像 requirements：`docs/spec/epic-<kebab>/feature-<kebab>/`。
- story 契约用 `story-<同名>.md`；基线固定 `_baseline.md`。
- 禁止平铺；`docs/spec/` 根下禁放 `story-*.md` 和 `feature-*.md`。

## 三、何时建与内容

- story 契约每个 story 必产，进入技术设计时落盘。
- feature 基线只在至少两个 story 共享非平凡设计时建。
- 交付设计在代码交付时必产，落在调用方工作空间；实现后以代码、DDL 和 OpenAPI 为准。
- story 契约只装长期事实：范围边界、结果锚点、D 表、债索引和验收锚点；禁写实现叙事。
- 基线装跨 story 稳定的呈现、状态机、契约和 D；不装 story 级落位和单 story 决策。
- 字段呈现卡片引用 story 的 `R<n>`，不重抄取值。
- 核心链路有下游可消费产物时，结果锚点逐条写清产物与消费方、证据类型、关联 AC 或 R、可破坏点；没有消费方就写「无结果锚点」。
- 技术债允许主动欠，story 契约带「技术债与临时实现」索引，每条按公共协议 debt 格式。

## 四、技术决策 D

- 一次「有备选、被拍板」的技术选择记一条 D；常规实现细节不编号。
- story 级编号用 `<story-id>-d<n>`；域级编号用 `<domain>-d<n>`，在全域连续编号。
- D 定义在 story 契约或基线；上收或下沉只换位置，ID 不变；换前缀时同批重映射。
- 决策行固定为 `| 编号 | 结论 | 理由与被否备选 | 关联 |`；ID 不抄进 frontmatter。
- 技术契约层只用 D，架构裁定用 ADR；需求层的 AC、R、BR、INV 不进契约。
- ADR 用日期制 ID，`name` 就是 ID，禁用短号。
- 域前缀不得取保留词 AC、R、BR、INV、D、ADR 或 PLAT。
- 代码和测试引用 D 编号，不引章节号；代码注释内容在前、ID 在尾，ID 写全。

## 五、单源与协同

- 共享内容只在基线写一次；story 契约引用基线节锚点，重抄即双源。
- spec 到需规只走 frontmatter 的 `sources`；正文不写「对应需规」，需规也不反向挂 spec 链接。
- spec 不写 status；契约与实现不一致时登记 debt。
- 机械样板放 `docs/spec/README.md`，基线只留一行指针。
- story 契约文头带 `layer` 和 `sources`；关键链路在 `docs/flows/README.md` 一行一链路登记，受 docs-flow 机检。

## 六、红线

- story 契约禁写实现叙事；交付设计禁写长期语义和 D。
- spec 禁止平铺；story 契约每个 story 必产。
- 字段约束取值单源在 story；D 定义唯一。

越线的代价：契约变成实现叙事，D 双源，长期约束随实现漂移。
