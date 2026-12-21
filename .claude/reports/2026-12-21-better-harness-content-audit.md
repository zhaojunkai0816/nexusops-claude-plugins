# Better Harness 内容级审计报告

> 阶段：阶段一（内容级审计）
> 分支：`dev`
> 审计基线：`fc91c2ecc8c4b888bdecb664ff5c4586b756688909d842775d2c6881110e6a19`
> 日期：2026-12-21
> 范围：6 个 Skill 主文件、30 个 References、1 个 Agent、README、架构与迁移文档、6 个 Scripts、测试与 CI 的内容职责核对
> 状态：静态内容审计；未执行本地测试或 Claude Code 运行时验证

## 1. 执行结论

当前 Better Harness 的知识基础并不薄弱。六个 Skill 已覆盖插件级架构、项目级 Harness、Skill、Agent、Hook 和写作质量；References 中包含不少有价值的组件配置判据、反模式、审计方法、运行时验证层级和真实写作案例。

主要问题不是缺少知识，而是**知识所有权、知识边界和平台能力映射尚未完全闭合**：

1. 写作规范存在明确的双重 Owner：`better-skill/references/writing-style.md` 与 `better-writing/references/style-guide.md` 内容高度重叠；后者没有被 better-writing 主文件路由。
2. `better-writing/references/component-writing.md` 同时承载表达规范和 Skill/Agent/Hook 的专业设计规则，与三个组件专家 Skill 的职责重叠。
3. `better-harness` 主 Skill 要求显式调用专家 Skill，但当前没有 Command 工作流承接专家装配、调用失败处理和结果汇总；“必须调用”的文字约束尚未形成可验证的执行机制。
4. 多份 Reference 具有高价值，但主文件路由和“必须读取/按需读取”的关系需要统一核对；静态提及不等于真实加载。
5. 平台知识整体有版本意识，质量较好，但仍需把平台事实、当前推荐、历史兼容经验和项目设计约定分层，防止未来版本变化后出现误导。

结论：建议采用**定向到结构级重构**，而不是推倒全部知识重写。保留专业判据和真实案例，重建知识 Owner 与编排接线。

## 2. 内容资产与职责分布

当前插件（含本报告之前的审计报告）共 50 个文件，其中 6 个 Skill 主文件、30 个 References、1 个 Agent、6 个 Scripts、3 个 Docs、1 个测试文件、1 个 manifest 和 1 个 README。当前没有独立 Command 文件和 Hook 配置。

| Skill | 核心知识 | References | 初步判断 |
| --- | --- | ---: | --- |
| better-harness | 插件产品边界、组件选择、编排、整体审计、打包和验证 | 4 | 主职责清晰；专家装配与 Command 实现脱节 |
| better-project-harness | 项目上下文、Rules、项目级组件组合和工程自动化 | 7 | 范围完整；与插件级 Harness 的边界总体清晰 |
| better-skill | Skill 必要性、触发、方法组织、资源分层、平台兼容性 | 6 | 专业知识较完整；写作规范 Owner 有冲突 |
| better-agent | Agent 角色、工具、上下文、预加载、协作与权限 | 2 | 专业知识密度高；平台字段需要持续版本核验 |
| better-hook | Hook 设计、实现、审查、优化、验证 | 5 | 五种工作模式完整；部分机制随平台快速演进 |
| better-writing | 跨组件表达、中文技术写作、报告和案例 | 6 | 知识有价值；与 better-skill 及组件专家存在交叉 |

## 3. 具体发现

### BH-C01：通用写作规范存在双重权威来源

**优先级：P1**

涉及：
- `skills/better-skill/references/writing-style.md`
- `skills/better-writing/references/style-guide.md`
- `skills/better-writing/SKILL.md`

证据：
- 两份文件都定义句子表达、情态等级、指令结构、证据、信息密度、术语、示例和格式等跨组件写作基准。
- better-skill 的 `authoring-workflow.md` 指向自己的 `writing-style.md`。
- better-writing 主文件的“规范路由”没有列出 `style-guide.md`，而是分别路由中文写作、组件写作和文档类型规范。

影响：
- 两份文件可能独立演进，产生重复维护和规则漂移。
- Skill 作者可能使用 better-skill 下的规则，写作审查者却使用另一套规则。
- 已有的唯一 Owner 原则被当前知识结构破坏。

建议：
- 将通用写作基准唯一归属 better-writing。
- better-skill 不再维护一份完整风格规则，只保留“写作表达问题由 better-writing 负责”的边界说明和必要入口。
- 合并两份文件时逐项比对，保留不重复且有决策价值的内容；不按文件名或行数直接删除。
- better-writing 主文件应明确路由通用基准，且组件专家仍拥有专业正确性。

### BH-C02：component-writing 混合表达规范与组件专业设计规范

**优先级：P1**

涉及：
- `skills/better-writing/references/component-writing.md`
- `skills/better-skill/SKILL.md` 及其 References
- `skills/better-agent/SKILL.md` 与 `agent-configuration.md`
- `skills/better-hook/SKILL.md` 与其五份 References

证据：
- component-writing 不仅说明组件文档如何表达，还规定 Skill 的 Description、正文、References 路由和验证；Agent 的角色契约、权限和工具边界；Hook 的事件、matcher、处理器和失败行为。
- 这些主题已由 better-skill、better-agent、better-hook 作为专业方法 Owner 维护。

影响：
- 写作审查可能越界成为第二套组件设计规范。
- 专业组件方法发生变化时，需要同步修改写作参考；容易出现一个已更新、另一个仍旧的情况。
- 写作风格问题和专业设计问题难以清晰分流。

建议：
- 将 component-writing 改造成纯表达层规范：如何清晰表达 Skill、Agent、Hook 的专业内容；提供写作示例、措辞反例和结构呈现建议。
- 组件字段、权限、调用、加载、事件语义、失败行为等专业判据只由对应组件 Skill 维护。
- 写作审查发现专业错误时标记领域复核，不复制领域判断流程。

### BH-C03：专家 Skill 的“显式调用”要求缺少可执行的工作流承载

**优先级：P1**

涉及：
- `skills/better-harness/SKILL.md`
- `skills/better-project-harness/SKILL.md`
- 当前缺失的 Command 实现

证据：
- better-harness 要求做详细组件判断前显式调用对应专家 Skill，并强调文字提及不代表加载。
- better-project-harness 也要求按需调用组件专家。
- 当前没有独立 Command 入口，也没有明确的专家调用失败、专家结果交接、重复调用避免和最终汇总契约。

影响：
- 关键审计质量依赖主模型记住并正确执行正文中的专家调用要求。
- “调用了专家”与“只是读到专家 Skill 的文字说明”容易混淆。
- 缺少统一工作流来决定哪些专家确实必要，可能出现过度调用或遗漏调用。

建议：
- 将专家装配和调度职责放入最少量的用户任务 Command 工作流。
- Command 根据审查范围和问题类型按需调用专家，不要求每个任务调用全部专家。
- 规定专家调用证据、输入范围、输出格式、调用失败时的降级策略和主流程验收责任。
- 需要在目标 Claude Code 版本验证 Skill 工具调用、用户可调用 Skill 与子 Agent 预加载的真实机制；不要把 Markdown 中的“调用”字样当作机制。

### BH-C04：Reference 的导航、加载条件与必读性需要统一治理

**优先级：P2**

证据：
- 六个 Skill 均使用 References 分层，方向正确。
- better-writing 主文件列出了六份规范路由，但没有列出 `style-guide.md`。
- better-harness、better-project-harness 的部分参考资料既用于设计又用于审计；需要明确任务条件和实际阅读顺序。
- 现有 References 数量较多，但数量本身不是缺陷。

影响：
- 使用者可能找不到权威资料，或为了完成一个简单任务加载过多内容。
- 有些资料可能仅被主文件提及，实际没有清晰的消费场景。
- 资源拆分后的主文件可能依赖调用方猜测何时读取。

建议：
- 为每份 Reference 建立“唯一 Owner、适用任务、读取条件、提供的判据、消费者”台账。
- 保留确有独立场景的长清单、判例、平台细节和报告模板。
- 合并只有主题差异、没有独立加载价值的碎片；主文件必须保留完成核心任务所需的方法。
- 对未被路由且无消费者的资料作迁移、合并或删除决策，不以文件存在作为保留理由。

### BH-C05：插件级与项目级 Harness 有少量术语和能力模型需要统一

**优先级：P2**

涉及：
- `skills/better-harness/SKILL.md`
- `skills/better-project-harness/SKILL.md`
- `docs/orchestration-architecture.md`
- 两套审计报告格式与运行时验证 References

证据：
- 两个 Skill 都使用能力地图、组件归属、关系图、阶段契约、分层验证和整改计划。
- 项目级模型额外包含 Rules、CLAUDE.md/AGENTS.md、构建/测试/lint/CI；插件级模型额外包含 Marketplace、manifest、插件分发和用户入口。
- 两套报告格式和运行时验证方法存在合理投影，但通用证据语义、状态词和关系边定义应有一个权威来源。

影响：
- 通用 Harness 事实可能在插件级和项目级文档分别演进。
- 报告状态、关系类型和证据等级可能逐渐出现细微差异。
- 过度抽象成一个通用 Skill 又会损失插件和项目的真实区别。

建议：
- 保留两个不同的审查 Skill 和各自领域专属维度。
- 将跨领域通用的证据等级、关系语义、阶段交接和问题字段定义成唯一共享协议（放在合适的公共知识位置），两侧只引用或投影。
- 不为复用而制造一个新的通用 Agent 或 Skill；优先考虑现有 better-harness 作为插件级方法 Owner，或在文档层形成清晰的共享契约。

### BH-C06：平台知识正确地标注版本敏感，但缺少持续更新与证据闭环

**优先级：P2**

涉及：
- `skills/better-skill/references/platform.md`
- `skills/better-agent/references/agent-configuration.md`
- `skills/better-hook/references/*`
- `skills/better-harness/references/runtime-verification.md`

证据：
- platform.md 明确区分 Agent Skills 开放标准、Claude Code 扩展和自定义元数据，并覆盖调用控制、参数、资源路径、加载生命周期。
- Agent 与 Hook 指南也多次提醒字段和行为会随版本变化，要求查官方文档并在目标宿主验证。
- 当前没有平台核验日期、已验证版本矩阵或更新检查机制作为可追溯记录。

影响：
- 对快速变化的字段和行为，正确的历史说明也可能过时。
- 静态审查可能误把字段列表当作当前完整 schema。
- 新增平台功能时，多个 References 可能重复解释同一机制。

建议：
- 建立平台事实台账：主题、官方来源、适用版本/核验日期、影响文件、静态或运行时证据。
- 将详细字段清单集中到一个适当的 Owner，其他组件资料保留职责相关的关键风险和链接。
- 将版本矩阵与运行时测试结果分开记录；未测试版本标记 UNKNOWN。
- 平台变化应触发受影响内容的定向复核，而非无差别重写所有文档。

### BH-C07：部分自动化工具的设计边界清晰，但测试与 CI 没有形成完整资产覆盖

**优先级：P2**

涉及：
- `scripts/inventory.py`
- `scripts/inspect_harness.py`
- `scripts/validate.py`
- `scripts/check_agent.py`
- `scripts/inspect_agent.py`
- `scripts/validate_hooks_config.py`
- `tests/test_scripts.py`
- `.github/workflows/better-harness.yml`

证据：
- inventory.py 与 inspect_harness.py 都提供资产盘点，但输入范围、输出 schema 和真实调用方没有统一契约。
- tests 中 InventoryTests 调用的是 inspect_harness.inventory，没有直接覆盖 inventory.py。
- validate_hooks_config.py 有独立测试，但 CI 没有直接执行该脚本；当前又没有 Hook 配置。
- inspect_agent.py 使用自定义简化 frontmatter 解析器，只支持有限 YAML 子集；check_agent.py 的只读检测是文本信号检查，不能证明间接写入路径不存在。
- validate.py 使用正则扫描 Markdown 资源和 frontmatter 形态，不是完整 Markdown/YAML 语义解析器。

影响：
- 测试通过不代表每个脚本均有覆盖。
- 静态检查容易被误解为完整的插件 schema 或安全验证。
- 重复的盘点入口和独立验证器增加维护成本。

建议：
- 以真实消费者为依据决定合并、保留或移除脚本。
- 为每个保留脚本建立明确的输入输出契约、退出码、调用者和测试映射。
- CI 应执行所有正式验证器，或明确说明某个工具仅供手动诊断。
- 对复杂 frontmatter 使用可靠 YAML 解析器；简化解析器必须明确声明支持子集。
- 只读检查器应报告风险信号，而不能给出安全保证。

### BH-C08：写作审查 Agent 的只读边界存在工具配置与说明之间的验证缺口

**优先级：P2**

涉及：`agents/writing-reviewer.md`

证据：
- Agent 只声明 Read、Grep、Glob，正文承诺不编辑文件、不运行 Shell。
- 静态工具列表没有显式授予 Bash；但“工具列表未包含 Bash”与“目标宿主绝对无法通过其他路径写入”不是同一主张。
- Agent 的 Skill 预加载和工具可用性尚未在 Claude Code 插件运行时验证。

影响：
- 当前静态配置看起来较克制，但只读保证尚无运行时证据。
- 不能把 Agent 正文的禁止性文字当作权限控制证明。

建议：
- 在目标宿主中验证插件 Agent 的有效工具集合、Skill 预加载和间接写入能力。
- 将静态结论表述为“配置未声明写入工具”，而非“已证明只读”。
- 如果宿主提供更强的权限边界，使用宿主机制并测试；否则保持低权限工具列表并说明保证边界。

## 4. 建议保留的高价值知识

以下内容不应因为重构而被压缩成空泛原则：

1. **组合契约：**执行者、方法 Owner、结果 Owner、验证者的角色区分；阶段输入输出、状态、门禁、失败恢复、幂等性和产物/状态分离。
2. **插件审计方法：**能力入口、阶段、依赖图、关系语义、重复审计、接线审计和运行时审计的完整维度。
3. **运行时六层验证模型：**存在、解析、注册与发现、加载、触发与执行、结果有效性。
4. **Agent 专项判据：**工具最小化、间接写入风险、Skill 预加载、上下文可见性、插件 Agent 字段限制、worktree 与后台执行验证。
5. **Hook 专项判据：**事件/matcher/handler 区分、输入输出协议、失败语义、幂等性、并发与恢复。
6. **项目规则治理：**规则准入、全局/项目作用域、唯一事实来源、约束强度和自动化优先。
7. **写作判例：**尤其是精简导致语义丢失、推荐实践冒充平台要求、审计结论超出证据、风格建议改变专业语义等案例。
8. **平台版本意识：**把平台字段和宿主行为视为需要核验的动态事实，而非永久规范。

## 5. 建议的知识 Owner 与目标组织

| 知识领域 | 唯一 Owner | 消费者/处理方式 |
| --- | --- | --- |
| 插件整体架构、Command 编排、插件审计 | better-harness | 由 Command 工作流组织；按需使用组件专家 |
| 项目上下文、Rules、工程 Harness | better-project-harness | 只服务项目级审计与设计 |
| Skill 专业设计与平台 Skill 机制 | better-skill | 写作风格仅引用 better-writing |
| Agent 专业配置、权限与委派 | better-agent | 不复制到 writing 指南 |
| Hook 生命周期、处理器和安全验证 | better-hook | 不复制到 writing 指南 |
| 跨组件写作基准与中文技术表达 | better-writing | 其他 Skill/Agent/Command 按需使用，不强制全局依赖 |
| 通用阶段交接、关系语义、证据等级 | 待架构阶段确定一个共享权威位置 | 插件级与项目级 Harness 使用相同定义，不复制维护 |

不建议立即创建新的 better-command Skill 或多个 Agent。Command 设计知识可先由 better-harness 作为整体架构的一部分维护；只有未来出现独立、可复用的 Command 专业设计需求时，再评估独立 Skill 是否有价值。Command 本身仍作为用户入口机制保留。

## 6. 内容级重构建议顺序

1. 先解决写作知识 Owner：合并 writing-style 与 style-guide，重构 component-writing 的职责边界。
2. 再明确通用 Harness 协议与插件级/项目级差异，避免两份报告格式和运行时验证文档维护重复事实。
3. 为六个 Skill 建立完整 Reference 路由表，确认每份资料有真实加载条件和消费者。
4. 核验平台事实与目标 Claude Code 版本，建立来源、版本、核验日期和运行时证据记录。
5. 统一 Scripts 的正式入口、输出 schema、CI 调用和测试覆盖。
6. 以最少 Command 实现一个真实端到端工作流，验证专家 Skill 的调用和必要 Agent 委派是否成立。
7. 依据真实工作流结果，再决定是否需要额外 Agent、Command 或 Hook。

## 7. 平台核验补充

截至本报告日期，已对照 Claude Code 官方 Skills 文档核验 `when_to_use`、`argument-hint`、`arguments`、调用控制、参数替换和 supporting files 等关键 frontmatter/调用机制；这些字段在当前官方文档中均有定义。该核验说明 platform.md 中对应字段并非凭空推断，但不代表已验证插件在某个本地 Claude Code 版本中的实际发现和执行行为。

官方资料：
- Skills 与 frontmatter：https://code.claude.com/docs/en/skills
- Hooks 事件与处理器：https://code.claude.com/docs/en/hooks
- 扩展机制总览：https://code.claude.com/docs/en/features-overview
- Agent SDK 的命令/Skill 关系：https://code.claude.com/docs/en/agent-sdk/skills

平台文档持续更新；本报告只记录本次核验的公开文档状态，不作为未来版本兼容承诺。

## 8. 审计边界与未完成事项

- 已检查六个 Skill 主文件、30 个 Reference 的职责和主要内容、唯一 Agent、README、架构/迁移/退役文档、主要 Scripts、测试结构和 CI 配置。
- 本轮未在本地 checkout 仓库，因此没有执行 Python 测试、CI 或脚本端到端验证。
- 未在 Claude Code 宿主中安装插件或验证 Command/Skill/Agent 的发现、加载、调用、预加载和权限行为。
- 当前 Reference 路由分析属于静态内容分析；实际模型何时读取 Reference 尚无运行遥测。
- 对没有直接运行证据的安全性、可达性和触发效果均不作 VERIFIED 结论。

## 9. 阶段一内容审计结论

Better Harness 当前的核心知识方向总体成立，值得保留并深化；主要问题集中在知识所有权和编排机制之间的断层，而不是基础知识缺失。

建议进入架构设计时采用以下策略：

- 允许对知识结构进行大幅重组，不以历史文件数量为约束。
- 对有独立价值的专业方法、判例和验证契约进行语义保留。
- 清除重复 Owner、过度交叉和不可达的 Reference。
- Command 作为复杂任务的正式用户入口；先做最小、真实、可验证的工作流。
- Agent 只在隔离、权限、并行或独立交付物确实需要时创建。
- Skill 保持独立可用，不要求所有 Skill 互相引用或强制依赖 better-writing。
- 用静态检查、宿主运行测试和真实任务验收分别证明不同层面的正确性。
