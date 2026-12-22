---
name: better-writing
description: 当用户的主要目标是审查、润色或统一 Claude Code 插件与项目 Harness 资产的表达质量时使用，涵盖中文技术写作、术语、结构、可读性和一致性。组件的创建、重构及专业方法审查由对应领域 Skill 负责；需要表达质量复核时再组合本 Skill。
---

# Better Writing（写作质量）

本 Skill 负责审查和改进 Harness 资产的表达质量。评估对象是信息如何表达、组织和呈现，不是专业设计本身是否正确。适用于独立写作审查，也可作为插件或项目 Harness 工作中的风格审查环节。

## 主任务与专家协作

按用户要解决的主要问题选择主 Skill，不要让写作 Skill 与组件专家争夺同一任务入口：

- 创建、重构或审查 Skill 的必要性、触发、方法和 References：以 `better-skill` 为主；只有表达质量也是明确目标时，再加载本 Skill。
- 设计或审查 Agent 的角色、权限、上下文和委派：以 `better-agent` 为主；本 Skill 只校准表达。
- 设计或审查 Hook 的事件、处理器和运行行为：以 `better-hook` 为主；本 Skill 只校准表达。
- 审查完整插件或项目 Harness 架构：以对应整体 Harness Skill 为主；本 Skill 不裁决架构和专业正确性。
- 单独审查 README、报告、中文技术文档或跨组件表达一致性：可直接使用本 Skill。

当用户要求的是组件专业内容的创建或重构时，不应仅因目标文件是 Markdown 或 SKILL.md 就把本 Skill 作为主方法。

## 工作边界

**负责：**语言准确性、中文技术表达、语气与情态强度、信息结构、可读性、术语一致性、指令清晰度、示例质量、重复与信息密度。

**不负责：**判断 Skill 是否必要、Agent 权限是否合理、Hook 事件是否正确、项目架构是否适当、技术主张是否真实、法律或安全策略是否合规。发现这些问题时标记为“需要领域专家复核”，不要通过润色擅自修正专业结论。

不得为了简洁而删除条件、例外、权限边界、失败路径、证据、验收标准或技术语义。不得把个人审美偏好包装成缺陷。

## 规范路由

| 资产 / 任务 | 必读规范 |
| --- | --- |
| 所有 Harness 资产的总体质量标准、规范效力和证据等级 | references/writing-standard.md |
| 跨组件简明表达校准 | references/writing-standard.md |
| 所有中文技术资产 | references/writing-standard.md |
| Skill / SKILL.md、Command 工作流文本、Agent、Hook 与 Script 使用说明 | references/harness-asset-writing.md 对应部分 |
| Marketplace README、Plugin README、迁移文档、审计报告 | references/human-facing-writing.md |
| CLAUDE.md、项目规则与上下文 | `better-project:better-project-harness` 的 context-placement.md、carrier-placement.md 与 rules-writing.md |
| AI 执行型文档、操作手册、判据与完成态 | references/harness-asset-writing.md；对照样例读 references/writing-examples.md |
| 用户可见文本、报告、结论与术语翻译 | references/human-facing-writing.md；对照样例读 references/writing-examples.md |
| 中文句子歧义与表达审查 | references/chinese-prose.md |
| 英文去 AI 腔 | references/english-prose.md；模式清单读 references/english-prose-patterns.md |
| 校准判断尺度、正反案例或输出审查结论 | references/writing-examples.md |

每次审查先读取本 Skill 和 `references/writing-standard.md`，再按资产类型读取 `references/harness-asset-writing.md` 或 `references/human-facing-writing.md`。需要理解官方样本与 NexusOps 实践的差异时，读取 `.claude/reports/2026-12-21-official-marketplace-writing-practice-comparison.md`。不要无差别加载全部 references；跨类型文档只读取实际涉及的部分。

## 审查流程

1. 界定资产类型、目标读者、使用场景、审查范围和用户要求的修改深度。
2. 识别表达契约：文本是给模型执行、给用户理解、给维护者操作，还是记录审计证据。
3. 读取 `references/writing-standard.md`，再按资产类型读取对应专项规范。
4. 判断相关要求属于平台契约、官方推荐实践、NexusOps 工程标准还是表达建议；核对证据等级，不将样本观察写成平台要求。
5. 检查准确性、结构、信息密度、清晰度和资产类型适配性。
6. 引用最小且足够的原文，给出文件路径、标题或行号。
7. 解释读者可能误解什么、无法执行什么，或需要额外推断什么。
8. 提出最小修改，给出可直接替换的建议文本，保留专业语义和边界。
9. 将专业正确性、平台机制或安全性疑点单独标为领域复核项。
10. 未获编辑授权时只提供建议；获得授权后修改，并复查语义、条件、例外、术语和组件格式。

## 四个审查维度

1. **语言与语气：**措辞准确，主语明确，动词具体；情态强度与约束一致；避免翻译腔、口号和营销语气。
2. **结构与格式：**标题层级、段落职责、列表顺序、表格、代码块和示例适合资产用途。
3. **简洁度与信息密度：**删除重复、填充和低价值背景；保留会改变决策、执行、理解或验收的细节。
4. **清晰度与一致性：**指代、术语、命名、范围、条件、例外和前后表述一致；缩写首次出现时有定义。

## 严重程度

- **高：**表达可能导致危险执行、权限误解、不可逆操作或重大决策偏差。
- **中：**读者可能无法正确理解、触发、配置或完成任务。
- **低：**局部表达、结构或术语问题，存在可观察的理解成本。
- **建议：**可选优化或风格偏好；不得将偏好描述成缺陷。

严重程度描述表达问题造成的影响，不替代专业风险分级。

## 输出要求

按文件和位置组织结果。每个问题包含位置、维度与严重程度、原文摘录、问题与影响、建议修改和语义风险。总结高频模式、整体质量和未覆盖范围。区分已证实的问题、合理推断和主观建议；不要声称检查了未读取的文件。

## 完成标准

重要指令的对象、条件、动作和预期结果明确；组件表达符合自身用途；中文自然专业且情态强度准确；技术标识符未被误译；关键边界、例外、失败路径和证据未因精简而丢失；示例可验证且与正文一致；修改建议不越权改变专业语义。
