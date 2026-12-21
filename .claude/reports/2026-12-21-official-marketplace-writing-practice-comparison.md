# 官方插件市场代码库写作实践对照审计

- 审计日期：2026-12-21
- 我方仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 我方分支：`dev`
- 我方审计提交：`28806365624fff34a950b7323ea481e25df90ed42a5e8e4b379ed523bdeeb1a7`
- 官方样本仓库：`anthropics/claude-plugins-official`
- 官方样本分支：`main`
- 官方审计树快照：`c9308d8f85c0dd11919e9c9620743e5246980241`
- 审计性质：代码库静态阅读与写作实践对照；不是 Claude Code 宿主运行时验证。

## 1. 审计目的与口径

本次审计针对用户提出的真实目标：以 Anthropic 官方插件市场代码库中的实际插件资产为样本，与 NexusOps 当前资产逐项比较，沉淀写作标准、正反案例和可复用经验。

本次不把官方仓库的每一条写法都视为规范。证据分为三类：

1. **平台契约**：文件格式、Frontmatter 字段、组件加载与运行行为。必须以当前 Claude Code 官方文档和目标版本实测为准。
2. **官方工程实践**：Anthropic 官方插件仓库中真实采用的组织方式、指令结构、工作流、示例、校验和交付表达。它们是高价值样本，但不自动构成平台强制要求。
3. **内部标准候选**：我方结合编排式 Harness 架构、中文技术表达和实际维护经验形成的要求。必须标注为内部约定，不冒充官方要求。

特别说明：官方仓库 README 当前明确表示，该仓库主要维护 Anthropic 自有插件，第三方插件提交已转向 claude.ai/directory/manage，旧 Marketplace 清单正逐步收缩。因此，本次将它作为**官方真实工程实践样本库**，而不是照搬其仓库治理方式作为第三方插件市场的强制规范。

## 2. 样本范围

### 2.1 我方仓库

检查了 `dev` 分支树和以下代表性资产：

- 市场入口：`README.md`、`.claude-plugin/marketplace.json`、`CONTRIBUTING.md`
- 插件说明：`plugins/better-harness/README.md`、插件 `plugin.json`
- 写作能力：`skills/better-writing/SKILL.md` 及其 `style-guide.md`、`chinese-technical-writing.md`、`component-writing.md`、`readme-and-report-writing.md`、`review-examples.md`
- 组件样本：`agents/writing-reviewer.md`、`skills/better-skill/SKILL.md`、`skills/better-skill/references/writing-style.md`
- 其他专业资产：`better-harness`、`better-agent`、`better-hook`、`better-project-harness` 等 Skill 与 references；确定性检查脚本和测试目录。

当前 better-harness 实际目录中有一个 Agent、多个 Skills、Scripts 和测试；当前目录树没有 `commands/` 或 `hooks/` 实际资产。因此，Command 与 Hook 专项标准本轮只能以官方样本和我方架构定义进行对照，不能声称已经通过我方真实 Command/Hook 文档案例验证。

### 2.2 官方仓库

检查了官方仓库 README、目录树和以下样本：

- 市场与插件说明：根 `README.md`、`plugins/example-plugin/README.md`
- Skill：`plugins/plugin-dev/skills/skill-development/SKILL.md`、`plugins/example-plugin/skills/example-skill/SKILL.md`
- Command：`plugins/plugin-dev/skills/command-development/SKILL.md`、`plugins/code-review/commands/code-review.md`、`plugins/example-plugin/commands/example-command.md`、`plugins/example-plugin/skills/example-command/SKILL.md`
- Agent：`plugins/plugin-dev/skills/agent-development/SKILL.md`、`plugins/plugin-dev/agents/skill-reviewer.md`
- Hook：`plugins/plugin-dev/skills/hook-development/SKILL.md`
- 综合工作流：`plugins/code-review/README.md`、`plugins/feature-dev/README.md`

官方样本具有真实组件文件、README、References、Examples、Scripts 和验证代理，足以用于研究多种写作场景；但不同文件可能来自不同迭代阶段，不能假设全仓库文风完全一致。

## 3. 对照结论总览

| 维度 | 官方仓库中的实践 | 我方现状 | 审计判断 |
| --- | --- | --- | --- |
| Skill Description | 常用具体触发语句、任务场景和关键词；官方 Skill Reviewer 会检查触发描述 | 我方 Description 已说明任务范围和排除项，但缺少系统化的触发正例、近邻负例案例库 | 我方边界意识较好；应补充基于真实请求的触发校准案例 |
| Skill 正文 | 官方强调动作式指令、可复用流程、资源导航和验证 | 我方强调任务、判据、边界、失败路径、验收和知识增量 | 两者互补；我方标准更强调工程边界，官方样本提供更具体的触发与资源组织案例 |
| 渐进式披露 | 官方常将详细模式、示例、脚本、参考资料拆开；但官方自身也存在较长的主 Skill | 我方强调按加载场景拆分，不按行数机械拆分 | 保留我方原则；不采用固定字数作为硬门槛 |
| Command | 官方 Code Review Command 采用分阶段指令、早停、并行审查、复核、过滤和副作用门禁 | 我方架构已定义 Command 编排职责，但当前插件没有实际 Command 文件 | 官方提供了高价值工作流写作案例；我方需在未来真实 Command 中验证专项标准 |
| Agent | 官方 Agent 文件有具体触发场景、职责、工具配置、流程和输出格式；Skill Reviewer 有完整审查量表 | 我方 writing-reviewer 职责边界清楚、简洁，输出字段明确 | 我方边界和职责表达值得保留；可增强触发案例和审查判据，但不应机械复制官方长模板 |
| Hook | 官方 Hook 开发 Skill 给出配置、输入输出、事件、脚本示例和验证方式 | 我方 better-hook 已按设计、实现、优化、审查和验证拆分知识 | 官方材料适合做机制案例；平台字段和行为必须再次核对当前官方文档，不能直接把仓库教程当平台契约 |
| README | 官方插件 README 常包含功能、命令、流程、示例、要求、限制、排障和配置；也存在重复较多的长文档 | 我方 README 架构定位清晰、信息紧凑，但真实使用示例和用户排障内容较少 | 采用任务导向的信息结构，不复制官方冗长重复段落 |
| 证据与审查 | 官方 Code Review Command 强调只报告高置信问题、逐项复核、排除噪声并提供精确行链接 | 我方规范强调证据、影响、严重程度、建议和未验证范围 | 两者结合可形成更可靠的审查报告标准 |
| 示例与校验 | 官方 Plugin Dev 大量提供 Examples、Scripts、Reviewer 和验证步骤 | 我方已有 Scripts、测试及 review-cases，但写作案例的来源分类和对照关系不足 | 应建立可追溯案例库，记录样本来源、版本、上下文、结论和适用边界 |

## 4. 重点官方案例分析

### 案例 A：官方 Skill Development 的 Description 写法

样本：`plugins/plugin-dev/skills/skill-development/SKILL.md`

官方写法使用第三人称触发句式，并列出用户可能提出的具体请求，例如创建 Skill、添加 Skill、改进 Description、组织内容等。其价值不是第三人称本身，而是把触发范围转化为可识别的任务表达。

**可吸收经验：**

- Description 应能回答“什么请求会触发它”，而不只是陈述主题。
- 用具体用户措辞覆盖同一任务的常见表达变体。
- 触发范围要结合相邻 Skill，避免多个能力争抢同一任务。
- 对关键 Skill 建立正向触发、改写表达、隐含需求和近邻负向案例。

**不能直接照搬：**

- 官方文档中的第三人称句式属于官方写作建议，不是已证实的平台解析要求。
- 官方 `example-skill` 的正文表达并不完全遵循其 Skill Development 文档要求的纯祈使式写法。这说明官方仓库自身也存在风格差异，不能把某个句式升级成全局硬规则。

### 案例 B：官方 Code Review Command 的工作流写作

样本：`plugins/code-review/commands/code-review.md`

该 Command 是本轮最有价值的编排式写作样本。它不是介绍“这个命令会做什么”，而是直接给执行者下达完整任务指令：

1. 先检查 PR 是否需要审查；命中关闭、草稿、无价值或已审查条件时立即停止。
2. 收集相关项目规则和变更摘要。
3. 按不同视角并行执行独立审查。
4. 对候选问题启动第二轮独立验证。
5. 过滤未验证问题和低信号问题。
6. 默认只在终端输出；只有用户显式提供 `--comment` 才允许产生外部评论副作用。
7. 约束重复评论、行号链接、建议代码块和最终输出格式。

**可吸收经验：**

- 工作流指令按执行顺序组织，不把关键门禁散落在文档各处。
- 每个阶段写清输入、动作、产物和停止/继续条件。
- 并行任务必须有独立审查视角和明确交付物。
- 候选问题与已确认问题分开；对高影响结论增加独立复核。
- 外部副作用必须有明确授权条件。
- 对输出格式给出能直接复用的具体例子。
- 说明哪些情况不应报告，控制误报成本。

**对我方的启发：**

我方已经确立 Command 负责编排、Skill 负责专业方法的架构。未来 Command 写作标准应要求它引用/装配专家方法，而不是把专业知识全文复制进 Command；同时必须写清阶段门禁、委派契约、失败恢复和最终验收。

### 案例 C：官方 Skill Reviewer 的审查输出

样本：`plugins/plugin-dev/agents/skill-reviewer.md`

官方 Reviewer 将审查组织为 Summary、Description Analysis、Content Quality、Progressive Disclosure、Specific Issues、Positive Aspects、Overall Rating 和 Priority Recommendations。每项问题再按 Critical、Major、Minor 分类。

**可吸收经验：**

- 审查报告不应只有缺陷清单，也应记录有效设计，避免只产生负向反馈。
- 先给总体判断，再分维度分析，最后给优先级明确的改进建议。
- Description、正文质量、渐进式披露和支持文件分别审查，避免把不同问题混成“写得不好”。
- 对每项问题给出具体修复建议，必要时提供前后对照。

**不能直接照搬：**

- 评分和严重程度必须有可复核的定义，否则数字会制造虚假精确感。
- 我方当前报告已采用高/中/低/建议；后续应先校准判定尺度，再决定是否引入评分，不为追求表格完整而增加无意义分数。

### 案例 D：官方 Skill Development 的资源组织

样本：`plugins/plugin-dev/skills/skill-development/SKILL.md` 及其 references、examples、scripts 目录。

官方材料区分核心指令、详细参考资料、可复制示例和确定性脚本，并强调避免在主文件和 references 中重复同一信息。

**可吸收经验：**

- 主文件保留核心流程、关键判据和资源路由。
- References 解决有独立加载场景的详细问题。
- Examples 应是完整、可理解、能验证的样本，而不是只有片段的装饰性示例。
- Scripts 用于重复、确定、可执行的检查和转换。
- 资源目录只创建实际需要的内容。

**不能直接照搬：**

- 官方材料中存在固定字数建议与实际长篇 Skill 并存的情况。字数只能作为诊断信号，不能替代任务完整性、加载成本和实际使用效果判断。
- 不能为了符合“主文件精简”而把关键约束移到不会加载的 Reference。

### 案例 E：官方 README 的优点与反例

样本：`plugins/code-review/README.md`、`plugins/feature-dev/README.md`、`plugins/example-plugin/README.md`。

官方 README 的优势是面向任务说明：用户能看到命令入口、使用方式、阶段流程、输入输出、要求和排障方式。Code Review README 还展示了真实评论格式和误报过滤范围。

同时，部分 README 在 Best Practices、Tips、Workflow Integration、Technical Details 等章节重复描述同一流程；部分内容也可能因平台机制变化而过时。

**可吸收经验：**

- README 应以用户任务为中心，先回答用途和开始方式。
- 复杂工作流可用阶段说明和一个端到端示例帮助用户建立预期。
- Requirements、限制、权限、副作用和排障应在实际需要时说明。
- 用户可见的能力承诺必须与当前插件实现一致。

**反例经验：**

- 同一建议不要在多个章节重复。
- 不要仅因官方 README 有某章节就给所有插件套模板。
- README 中的行为描述需要跟随实际实现和当前平台机制复核。

## 5. 我方现有标准的优势与差距

### 5.1 已具备、应保留的优势

1. **表达主体明确：**中文技术规范要求写清由用户、模型、Skill、Agent、Hook 或脚本执行，避免“系统自动处理”等模糊表述。
2. **约束强度准确：**已区分必须、应、可以、默认、不建议等情态词，避免把偏好写成硬约束。
3. **语义完整性：**要求保留条件、例外、否定、权限、失败路径和验收标准，不以简洁为由破坏技术含义。
4. **证据意识：**报告规范区分已检查、已执行、已通过、未验证、不适用和受阻。
5. **专业边界：**better-writing 不越权判断 Skill、Agent、Hook 的专业设计正确性。
6. **知识归属：**better-skill 已明确把跨组件表达交给 better-writing，符合单一 Owner 的治理方向。

这些内容不应因引入官方标准而被覆盖。官方样本与我方标准应互补，而非替换关系。

### 5.2 主要差距

| 编号 | 差距 | 证据 | 建议 |
| --- | --- | --- | --- |
| W-01 | 缺少官方实践来源台账 | 当前写作规范主要是内部规则，未逐项标注官方仓库路径、提交快照和适用边界 | 建立官方实践索引，记录仓库、路径、commit、观察点和是否采纳 |
| W-02 | 缺少系统化正反案例库 | 已有 `better-skill/references/review-cases.md` 和 `better-writing/references/review-examples.md`，但写作案例与专业设计案例需进一步区分 | 建立按资产类型和问题类型索引的写作案例，包含原文、改写、原因和边界 |
| W-03 | Description 触发案例不足 | 当前 better-writing 与各 Skill 的 Description 主要是完整范围描述，缺少正向/负向/竞争触发成组案例 | 建立触发描述校准标准，不机械要求固定句式 |
| W-04 | Command 专项写作缺位 | 官方 Code Review Command 是成熟编排案例；我方当前没有实际 Command 文件 | 在架构批准并创建真实 Command 后补充验证；本轮先从官方案例提炼候选标准 |
| W-05 | Agent 审查量表偏简 | 我方 writing-reviewer 边界清楚，但没有官方 Reviewer 那样按维度的显式检查表和正向发现结构 | 将审查维度与证据标准写入 better-writing，不增加新的 Agent |
| W-06 | README 案例对照不足 | 我方 README 信息紧凑，官方 README 提供端到端流程、Requirements、Troubleshooting 等样本 | 按插件规模和用户任务决定章节；补充案例而非固定模板 |
| W-07 | 规范路由未显式列出通用 style-guide | better-writing 的路由表没有明确写出 `references/style-guide.md` | 后续修订 Skill 路由，使通用写作基准成为清晰入口 |
| W-08 | Skill 专项表达规范重复 | `better-skill/references/writing-style.md` 与 better-writing 规范存在重叠 | 先逐项迁移独有经验和案例，再删除重复 Owner |
| W-09 | 官方材料存在内部不一致 | Skill Development 对第三人称和祈使式有严格建议，但官方 Example Skill 的实际表达并不完全一致；主文件字数建议也与部分长篇实践并存 | 将官方材料作为带上下文的案例，不把单个建议升级为全局硬规则 |
| W-10 | 平台事实与写作建议容易混淆 | 官方 Plugin Dev 资料包含版本敏感的字段和行为描述 | 标准中为平台契约增加版本、来源和核验状态；写作规范不自行判定平台机制 |

## 6. 写作案例库的记录方式

后续案例至少记录以下信息，使用 Markdown 即可，不引入 JSON：

- 案例编号和标题
- 资产类型：Marketplace README / Plugin README / Command / Skill / Agent / Hook / Script 用户消息 / 审查报告
- 案例来源：官方仓库或我方仓库
- 仓库路径、分支或 commit 快照
- 原始写法（只摘录必要片段）
- 场景与读者
- 观察到的优点或问题
- 设计原因和可能影响
- 改进写法或可复用模式
- 适用条件与不适用边界
- 证据等级：平台文档确认 / 官方实现观察 / 内部实践 / 尚待验证

案例不能只写“好/不好”。必须解释它解决了什么问题、在什么条件下成立，以及为什么不能简单推广到所有资产。

## 7. 标准建设建议

建议按以下顺序形成最终写作标准：

1. **通用标准：**准确性、主体、动作、条件、情态强度、结构、信息密度、证据、术语和示例。
2. **组件专项标准：**Skill、Command、Agent、Hook 的目标读者、文本职责、核心结构、触发/执行表达、停止条件、输入输出和验收。
3. **产品文档标准：**Marketplace README、Plugin README、安装说明、迁移说明、贡献指南和版本变更说明。
4. **审查报告标准：**审查范围、证据、问题影响、严重程度、正向发现、未验证项和优先级建议。
5. **案例与校准：**每项重要标准至少配一个有效案例；高频缺陷配反例和修订示例。

标准应区分：
- 平台强制要求：有当前官方文档或宿主验证支持。
- 官方推荐实践：官方资料明确建议，但允许基于任务和架构调整。
- 我方工程标准：为保证编排、权限、可验证性和长期维护而制定。
- 可选风格建议：有助于可读性，但不应作为缺陷或阻断门禁。

## 8. 后续实施顺序

本次只完成代码库样本对照和差距审计，没有修改现有 Skill、Agent、README 或组件实现。下一轮建议：

1. 先确定写作标准的分类、证据等级和案例记录格式。
2. 把 `better-skill/references/writing-style.md` 中有价值的规则逐项迁移到 better-writing 的对应章节，保留其正反例和独有经验。
3. 重构 `component-writing.md`，明确它只负责组件文档如何表达；Agent 权限、Hook 机制等专业正确性仍归专业 Skill。
4. 更新 `better-writing/SKILL.md` 路由，明确通用标准、专项标准、案例和校准材料的加载条件。
5. 以官方样本和我方真实资产做一轮盲审/交叉审查，观察标准是否能稳定识别问题；未有实际 Command/Hook 资产前，不宣称专项标准已完成内部验证。
6. 保留 `writing-reviewer`，不新增 Agent。宿主只读能力验证仍按既定安排由用户负责。

## 9. 参考代码与来源

### Anthropic 官方仓库

- [claude-plugins-official README](https://github.com/anthropics/claude-plugins-official/blob/main/README.md)
- [plugin-dev Skill Development](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/skills/skill-development/SKILL.md)
- [plugin-dev Command Development](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/skills/command-development/SKILL.md)
- [plugin-dev Agent Development](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/skills/agent-development/SKILL.md)
- [plugin-dev Hook Development](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/skills/hook-development/SKILL.md)
- [plugin-dev Skill Reviewer](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/agents/skill-reviewer.md)
- [Example Plugin README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/example-plugin/README.md)
- [Example Skill](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/example-plugin/skills/example-skill/SKILL.md)
- [Example user-invoked Skill](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/example-plugin/skills/example-command/SKILL.md)
- [Legacy Example Command](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/example-plugin/commands/example-command.md)
- [Code Review Command](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/commands/code-review.md)
- [Code Review README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/README.md)
- [Feature Development README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/feature-dev/README.md)

### 我方仓库

- [Better Harness README](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/README.md)
- [Better Writing SKILL.md](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/skills/better-writing/SKILL.md)
- [Writing Style Guide](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/skills/better-writing/references/style-guide.md)
- [Component Writing](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/skills/better-writing/references/component-writing.md)
- [Chinese Technical Writing](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/skills/better-writing/references/chinese-technical-writing.md)
- [README and Report Writing](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/skills/better-writing/references/readme-and-report-writing.md)
- [Writing Reviewer](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/agents/writing-reviewer.md)
- [Skill-specific Writing Style](https://github.com/zhaojunkai0816/nexusops-claude-plugins/blob/dev/plugins/better-harness/skills/better-skill/references/writing-style.md)

---

**审计结论：**我方已经具备较强的中文技术表达、工程边界和证据意识；官方仓库最值得吸收的是具体触发描述、可执行工作流、分阶段门禁、独立复核、正反案例、支持资源与真实验证的组合实践。下一步应基于这些证据制定标准和案例库，而不是照搬官方文风或简单合并现有文件。
