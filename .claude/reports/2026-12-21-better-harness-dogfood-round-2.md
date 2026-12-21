# Better Harness Dogfooding 第二轮：专业能力层审计

## 执行结论

本轮审查六个专业 Skill 的职责边界、触发描述、Reference 路由、知识 Owner 与 Agent 方法装配。整体判断：**六个 Skill 的核心划分成立，不需要合并、拆分或新增 Agent；需要修复一条已退役 Reference 路由，并收紧写作 Skill 的主任务边界。**

已完成两项修订：
1. 将 `better-skill` 编写流程中失效的 `writing-style.md` 引用改为现行 `better-writing` 规范路由。
2. 明确 `better-writing` 是表达质量专家，不与 Skill、Agent、Hook 及整体 Harness 专家争夺专业任务的主入口。

本轮为静态文档和仓库关系审计。未执行 Skill 触发实验、Claude Code 宿主加载测试、Agent 委派测试或测试套件。

## 范围与快照

- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 基线提交：`b820c8a2051f03d629c8c5fc19f3f8b72c5da2d8f7f7260d9bcb4e4533e40249`
- 插件：`plugins/better-harness`
- 覆盖：六个 Skill 主文件、对应 References 路由、两个 Agent、两个 Command、插件 README 和目录清单。
- 证据类型：GitHub 文件快照静态读取、路径与内容交叉检查、官方公开插件实践对照。
- 未覆盖：Claude Code 实际触发轨迹、Skill 内容加载日志、Agent 运行权限和宿主版本行为。

## 六个 Skill 的职责与 Owner 判断

| Skill | 核心 Owner 职责 | 判断 |
| --- | --- | --- |
| better-harness | 插件产品边界、整体组件架构、编排、组合、审计、打包和运行时效果 | 保留。整体架构 Owner，不替代组件专家 |
| better-project-harness | 软件仓库本地上下文、Rules、项目组件组合、工程自动化和项目级治理 | 保留。与插件级对象边界清楚 |
| better-skill | Skill 必要性、触发、方法组织、References、加载和平台兼容性 | 保留。Skill 工程唯一专业 Owner |
| better-agent | Agent 角色契约、工具权限、上下文、Skill 预加载、隔离和协作 | 保留。Agent 专业唯一 Owner |
| better-hook | 生命周期事件、matcher、处理器契约、安全、性能和运行时验证 | 保留。Hook 专业唯一 Owner |
| better-writing | 跨资产表达质量、中文技术写作、术语、结构、可读性和证据表达 | 保留，但明确为表达质量专家，不负责组件专业设计 |

### 合理的父级—专家组合

`better-harness` 与 `better-project-harness` 是整体审查入口；在对应问题域需要更深的专业判据时，再组合 `better-skill`、`better-agent`、`better-hook` 或 `better-writing`。这是职责分层，不应被误判为重复 Owner。

`plugin-architecture-reviewer` 预加载 `better-harness`，`writing-reviewer` 预加载 `better-writing`。两者分别承担整体架构只读复核和表达质量只读复核，预加载与角色目的匹配。本轮没有证据支持增加其他 Agent 或扩大预加载集合。

## 发现

### DOGFOOD-02-01：Skill 编写流程引用已退役的写作规范

- 优先级：P2
- 位置：`plugins/better-harness/skills/better-skill/references/authoring-workflow.md`，第 4 节正文写作标准。
- 证据：原文要求“完整的语言与排版规则见 `writing-style.md`”；当前 `better-skill/references/` 目录不存在该文件。现行 `better-writing/references/writing-standard.md` 已明确说明旧的 `better-skill/references/writing-style.md` 已迁移并退役，且将写作规范归入 `better-writing`。
- 根因：知识迁移后更新了 Owner 说明，却遗漏了旧 Reference 的消费者。
- 影响：执行 Skill 大幅编写时会被引导读取不存在的资料；同时暗示已退役的 Skill 内部写作规范仍是权威来源。
- 修复：删除旧路径，改为指向 `better-writing` 的资产专项规范路由；明确 Skill 专业设计仍由 `better-skill` 负责。

### DOGFOOD-02-02：better-writing 描述与组件专家 Skill 的主任务边界不够明确

- 优先级：P2
- 位置：`plugins/better-harness/skills/better-writing/SKILL.md` Frontmatter description 及职责说明。
- 证据：描述同时覆盖 SKILL.md、Agent 提示词、Hooks 等资产的“审查、润色、改写”；而 `better-skill`、`better-agent`、`better-hook` 分别负责这些组件的创建、重构和专业审查。正文虽然声明写作不裁决专业正确性，但触发描述没有清楚表达谁应成为主 Skill。
- 根因：将“可审查的资产类型”与“用户请求的主要任务类型”写进同一个宽泛触发描述。
- 影响：静态描述存在相邻 Skill 触发竞争风险；没有调用观测数据，不能声称实际误触发已经发生。
- 修复：将描述收敛到表达质量目标，并新增主任务与专家协作规则：组件专业任务由组件 Skill 主导，表达质量作为按需组合能力；纯 README、报告和跨组件表达审查仍可直接使用 better-writing。

## Reference 路由与知识归属盘点

已对照目录树检查六个 Skill 主文件声明的 Reference 路由：

- `better-agent`：`agent-configuration.md`、`review-cases.md` 均存在。
- `better-harness`：`composition-contracts.md`、`plugin-audit-method.md`、`report-format.md`、`runtime-verification.md` 均存在；其架构文档路径也存在。
- `better-hook`：`design.md`、`implementation.md`、`optimization.md`、`review.md`、`verification.md` 均存在。
- `better-project-harness`：上下文放置、上下文优化、规则治理、反模式、项目审查、项目报告和运行时验证资料均存在。
- `better-skill`：编写流程、设计判据、加载模式和平台资料存在；发现一处失效的旧写作规范路径，已修复。
- `better-writing`：通用写作标准、风格指南、中文技术写作、组件写作、README/报告、项目上下文和案例资料均存在。

该检查证明路径在当前目录树中存在，不证明 Claude Code 宿主实际加载成功。

## 组件关系与装配判断

| 关系 | 类型 | 结论 |
| --- | --- | --- |
| harness-audit → better-harness / better-project-harness | 按目标类型加载 | 设计合理 |
| harness-audit → better-skill / better-agent / better-hook / better-writing | 按问题域按需加载 | 设计合理；不得全量预加载 |
| harness-optimize → 整体 Harness Skill + 按问题域专家 Skill | 按需装配 | 设计合理 |
| plugin-architecture-reviewer → better-harness | Agent skills 预加载 | 与只读整体架构复核角色匹配 |
| writing-reviewer → better-writing | Agent skills 预加载 | 与只读写作复核角色匹配 |
| 各 Skill → 自身 References | 按需读取 | 结构合理；本轮发现的旧路径已修复 |

注意：文件中提及 Skill、引用 Markdown 路径和 Agent 的 skills frontmatter 是不同关系。只有 frontmatter 的 `skills` 才是此处可静态确认的 Agent 预加载声明；文本提及不能替代真实调用证据。

## 官方实践对照

Anthropic 官方 Plugin Developer Toolkit 当前公开说明包含七个专业 Skills、一个多阶段 `create-plugin` 工作流和多个专项 Agents；其描述同样按任务场景组织专业 Skill，并通过主工作流提供跨组件流程。这支持“整体工作流与组件专项知识分层”的设计方向，而不是要求所有方法放进一个 Skill。

官方公开实践：
- Plugin Developer Toolkit：<https://claude.com/marketplace/plugins/plugin-dev>
- Claude Code Plugins 结构说明：<https://github.com/anthropics/claude-code/blob/main/plugins/README.md>
- Claude Code 指令机制选择实践：<https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more>

这些资料用于支持实践比较，不将某个官方样本的组件数量、命名或实现细节视为平台强制契约。

## 本轮实施变更

1. 修改 `plugins/better-harness/skills/better-skill/references/authoring-workflow.md`：移除退役的 `writing-style.md` 路径，改为路由至 `better-writing` 的专项规范。
2. 修改 `plugins/better-harness/skills/better-writing/SKILL.md`：收敛 description，增加主任务与专家协作规则。

未新增、删除或拆分 Skill、Agent、Command、Hook、Script 或 Reference。未修改其他组件的专业知识内容。

## 验收与限制

- 静态目录树：已读取并核对。
- Skill 主文件与关键 Reference：已读取并交叉审查。
- 失效路径：已在源文件中修正。
- 写作 Skill 触发边界：已通过描述和正文路由明确。
- Skill 真实触发、自动路由竞争、宿主加载：UNKNOWN，未运行 Claude Code。
- Agent 预加载是否在目标宿主生效：UNKNOWN，未运行宿主验证。
- 单元测试、CI、脚本验证：本轮未执行。

## 下一轮建议

下一轮转向执行与确定性保障层：Command 的 Skill 装配是否可执行、Script 是否存在真实调用方、脚本输出和退出语义是否与 Command 门禁一致、CI 是否覆盖实际资产，以及 Agent 复核是否真正进入工作流。重点审查静态资产关系与可执行链路之间的落差，不预设新增组件。
