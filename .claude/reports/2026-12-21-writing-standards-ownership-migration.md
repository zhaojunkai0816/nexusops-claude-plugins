# 写作规范 Owner 迁移与交叉审查报告

- 日期：2026-12-21
- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 基线提交：`d71530bea967afaf19d70a453b288c0ea7a5774297b232a058ebc3bb69179d11`
- 范围：better-writing、better-skill、better-agent、better-hook，以及官方插件市场对照样本
- 性质：文档迁移与静态交叉审查；不代表 Claude Code 宿主运行时验证

## 1. 执行摘要

本次将 `better-writing` 确立为 Harness 资产表达规范的唯一 Owner，并将旧 `better-skill/references/writing-style.md` 中仍有价值的 Skill 专项表达知识迁入 `better-writing/references/component-writing.md`。迁移完成后删除旧文件，避免双重维护。

`component-writing.md` 已收敛为表达规范，覆盖 Skill、Command、Agent、Hook 的文本组织与表达契约。Agent 的角色/输入/输出/停止/权限配置一致性知识归入 `better-agent`；Hook 的事件、matcher、处理器、执行契约与文档一致性知识归入 `better-hook`。专业 Skill 仍是专业正确性的唯一 Owner，`better-writing` 不替代专业审查。

本轮未新增 Command、Agent 或 Hook，也未改变 `writing-reviewer`。未执行 Claude Code 宿主测试；`writing-reviewer` 的实际只读权限仍按既定安排由用户完成 M0 验证。

## 2. Owner 与迁移映射

| 原知识 / 内容 | 新 Owner | 处理方式 |
| --- | --- | --- |
| 跨组件准确性、情态强度、信息结构、证据与密度 | `better-writing/references/writing-standard.md` | 保持为通用标准 |
| 简明表达校准 | `better-writing/references/style-guide.md` | 保留为快速校准参考 |
| Skill Description、正文、References、示例与自检的表达要求 | `better-writing/references/component-writing.md` 的 Skill 部分 | 从旧 Skill 写作规范迁移并融合现有专项规范 |
| Command 阶段、输入/产物/门禁、组件装配的表达要求 | `better-writing/references/component-writing.md` 的 Command 部分 | 新增表达专项；专业编排正确性仍归 better-harness |
| Agent 职责、输入、行动、输出、停止和配置一致性 | `better-agent/references/agent-configuration.md` | 将角色正文与配置一致性作为专业审查内容 |
| Hook 事件、matcher、handler、影响、输入输出和失败契约 | `better-hook/references/design.md`、`implementation.md` | 将设计交付与说明一致性归入 Hook 专业知识 |
| 旧 Skill 写作规范文件 | 无 | 完成迁移后删除，消除重复 Owner |

### 2.1 旧规范知识保留核对

旧文件的八类内容均已在新位置有明确归属：

1. 写给模型执行、句子承担动作/判断/边界职责：迁入 Skill 正文组织。
2. 直接动词、明确对象和执行主体：迁入 Skill 正文组织，并由通用标准约束。
3. 重要规则的场景、对象、动作、完成状态：迁入 Skill 正文组织。
4. 理由与后果：迁入 Skill 正文组织。
5. 缺料处理、默认值、用户决策、停止条件和可观察完成标准：迁入 Skill 正文组织。
6. 正反例、输出模板、缩写和示例真实性：迁入 References 与示例。
7. 步骤、判据、标题、列表、表格和资源路由组织：迁入结构与自检。
8. 写完自检问题：迁入结构与自检。

未迁移的是旧文件中已由通用标准或现有专业 Skill 完整覆盖的重复表达；没有将专业平台机制降格为写作偏好。

## 3. 组件专项表达与专业设计边界

| 组件 | better-writing 负责 | 专业 Owner 负责 |
| --- | --- | --- |
| Skill | Description、正文组织、资源路由、示例和自检如何表达 | better-skill：必要性、触发设计、方法完整性、资源装配和平台兼容 |
| Command | 阶段、输入、产物、门禁、委派与汇总如何表达 | better-harness：工作流架构、组件职责、编排和门禁正确性 |
| Agent | 角色说明、职责边界、输入输出、证据、停止和交接如何表达 | better-agent：工具、权限、预加载、上下文、隔离、并发和运行时行为 |
| Hook | 事件链、筛选、处理动作、影响和失败如何描述 | better-hook：事件语义、matcher、schema、执行、安全、性能和运行时验证 |

交叉引用采用单向职责路由：写作审查发现专业问题时转交专业 Owner，不复制其专业方法论；专业 Skill 不维护通用写作规则。

## 4. 官方与我方资产交叉审查

### 4.1 官方样本

使用此前官方市场审计中固定的样本范围：

- `anthropics/claude-plugins-official`：`plugins/plugin-dev/skills/skill-development/SKILL.md`
- `plugins/plugin-dev/agents/skill-reviewer.md`
- `plugins/code-review/commands/code-review.md`
- `plugins/code-review/README.md`
- `plugins/example-plugin/skills/example-skill/SKILL.md`

官方样本用于观察真实实现，不把单个样本或官方文档中的风格建议升级为平台契约。官方 Code Review Command 展示了阶段门禁、提前停止、并行审查、独立复核、误报过滤和副作用授权；Skill Development 展示了以真实请求描述触发范围和按需组织 references 的做法。

### 4.2 我方样本

- `better-writing/SKILL.md` 与 `references/writing-standard.md`
- `better-skill/SKILL.md`
- `better-agent/SKILL.md`、`references/agent-configuration.md`
- `better-hook/SKILL.md`、`references/design.md`、`references/implementation.md`
- `agents/writing-reviewer.md`

### 4.3 交叉审查发现

| 编号 | 样本 | 发现 | 标准是否能识别 | 处理 |
| --- | --- | --- | --- | --- |
| X-01 | 官方 Skill Development 与我方 better-skill | 官方 Description 样本把触发任务写得具体；我方已要求任务和场景，但此前缺少触发正反例校准指引 | 能：writing-standard 的 Skill Description 标准与 component-writing 的触发校准条款 | 已将正向、改写、隐含、近邻负向请求纳入表达规范 |
| X-02 | 官方 Code Review Command 与我方编排架构 | 官方工作流明确阶段顺序、早停、并行交付、复核和副作用门槛；我方架构定义了 Command 职责，但本分支当前没有真实 Command 文件 | 能：新增 Command 专项表达，检查阶段输入、产物、门禁、委派、恢复和验收 | 标准已建立；我方 Command 专项仍待真实资产验证 |
| X-03 | 官方 Skill Reviewer 与我方 writing-reviewer | 官方审查结构包含正向发现和分维度问题；我方已有证据、影响、建议和严重程度，但需防止只有负向问题清单 | 能：writing-standard 与 review-examples 要求证据、影响、建议和正向发现 | 保留现有 Agent，不新增审查角色 |
| X-04 | 官方示例 Skill 与官方 Skill Development 建议 | 官方仓库内部写法并非完全一致；单一写法不能作为绝对标准 | 能：writing-standard 区分 E1-E5 和规范效力，明确官方实现观察不等于平台契约 | 继续按证据等级审查 |
| X-05 | 我方 better-agent | 角色说明、工具配置、上下文、只读承诺和实际权限需要一致；只读声明不能由文案单独保证 | 能：专业配置检查与写作表达检查分层 | 专业一致性规则归入 better-agent |
| X-06 | 我方 better-hook | 事件、matcher、handler、输出通道和失败语义若混称，会让维护者误解生命周期行为 | 能：写作规范要求概念区分；专业机制核验归 better-hook | 设计交付与说明一致性归入 better-hook |
| X-07 | 我方 better-writing | 规范路由必须能找到通用标准、专项规范和校准样本 | 能：路由表检查可直接识别缺少资源入口 | 已明确 style-guide 和 Command/Agent/Hook/Skill 专项路由 |

### 4.4 当前验证边界

- 官方 Command 案例验证了 Command 专项规则的来源与适用性，但我方当前没有真实 Command 资产，不能声称完成了我方 Command 端到端验证。
- 我方当前目录没有实际 Hook 配置/处理器资产；Hook 专业知识的 Owner 路由已核对，不能声称完成真实 Hook 运行验证。
- 对 Agent 与 Hook 的专业规则只做文档归属和静态一致性审查，没有验证宿主权限或事件运行行为。
- writing-reviewer 的只读工具边界没有在 Claude Code 宿主中验证。

## 5. 引用与路由检查

- `better-writing/SKILL.md` 已将总体标准、快速风格基准、中文技术规范和组件专项表达规范列入路由。
- `better-skill/SKILL.md` 不再指向已删除的 `references/writing-style.md`，改为将跨组件表达审查路由至 better-writing。
- Agent 与 Hook 的专业知识分别归入 better-agent、better-hook。
- 旧文件删除前完成知识迁移；仓库内应不存在对旧路径的有效引用。

## 6. 结论与后续

本次完成规范 Owner 收敛和文本迁移。通用标准、组件专项表达与专业设计方法已按职责分离。交叉审查证明标准能够识别 Description 触发不具体、Command 缺少阶段门禁、审查报告缺少正向发现、平台建议与实现观察混淆、Agent 只读承诺与配置不一致、Hook 事件链概念混淆等问题。

下一步应在真实 Command 与 Hook 资产出现后补做我方专项实测；写作标准本身无需为了填补样本空白而新增组件或强制模板。

## 7. 官方样本链接

- https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/skills/skill-development/SKILL.md
- https://github.com/anthropics/claude-plugins-official/blob/main/plugins/plugin-dev/agents/skill-reviewer.md
- https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/commands/code-review.md
- https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/README.md
- https://github.com/anthropics/claude-plugins-official/blob/main/plugins/example-plugin/skills/example-skill/SKILL.md
