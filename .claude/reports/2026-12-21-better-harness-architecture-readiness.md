# 编排式 Harness 架构设计：最终准备与平台核验

> 状态：架构设计输入基线（待进入正式架构定稿）
> 核验仓库：`zhaojunkai0816/nexusops-claude-plugins`
> 分支：`dev`
> 核验提交：`9af7dabc44fd725ca64bf3261fea2559731349a0fbc53f86d044546d80ff78db`
> 核验日期：2026-12-21
> 目标宿主：Claude Code；平台行为以实际运行版本为准

## 1. 本轮结论

本轮完成了架构定稿前的仓库快照复核、核心资产职责复核、官方实现样本对照和平台能力核验。结论如下：

1. **保留独立 Command 入口。**Command 是本插件面向用户的显式任务入口和编排契约；Skill 负责专业知识与方法。二者可以共存，不因官方推荐 Skills 作为新项目首选格式而取消 Command。
2. **Command 必须有真实编排能力。**至少承担任务识别、阶段推进、专家能力装配、必要委派、确定性检查、门禁与结果汇总；不能只是把用户文本转发给某个 Skill。
3. **首期优先验证一个端到端工作流。**候选为完整 Harness 审查。暂不预设设计、创建、优化等多个入口，也不为每个 Skill 配 Agent。
4. **Skill 的显式调用有平台依据，但必须在目标版本实测。**官方插件样例的 Command 正文使用 Skill 工具加载专家 Skill；官方 Skills 文档也说明 Skill 可由用户调用、模型自动加载，或在 subagent 中装配。
5. **当前仓库尚无真实 Command 编排链。**现有架构文档已经定义了 Command 职责，但没有 `commands/` 文件，也没有 Command 到 Skill、Agent、Script 的运行记录。现有文字提及不能算调用证据。
6. **Agent 首期继续保持克制。**保留 writing-reviewer 作为独立上下文的写作审查候选；其工具声明未包含写入工具，但这不足以证明宿主运行时的绝对只读性。
7. **Hook 暂不创建。**当前没有已证明必须绑定生命周期事件的需求，也没有 Hook 配置。不得为组件完整性而添加 Hook。
8. **Scripts 应成为可追溯的确定性执行层。**先统一现有盘点/检查脚本的职责、调用方、输出契约和测试映射，再决定是否新增脚本。

## 2. 当前仓库快照与资产职责

本轮从 `dev` 分支重新读取仓库树。Better Harness 当前共 51 个文件，包含 manifest、README、1 个 Agent、6 个 Skills、30 个 References、6 个 Python Scripts、测试文件和 5 份 docs（其中包括两份审计报告及现有架构/迁移/退役文档）。该数量仅表示文件结构，不代表运行时能力数量。

| 资产 | 当前数量 / 状态 | 唯一职责建议 | 架构处置 |
| --- | --- | --- | --- |
| better-harness | 1 Skill | 插件级产品边界、组件架构、编排与插件审计 | 保留，作为整体架构知识 Owner |
| better-project-harness | 1 Skill | 软件项目本地 Harness、规则和工程治理 | 保留，与插件级审计分界 |
| better-skill | 1 Skill | Skill 必要性、设计、加载和兼容性 | 保留，作为 Skill 专家 Owner |
| better-agent | 1 Skill | Agent 角色、工具权限、上下文和委派 | 保留，作为 Agent 专家 Owner |
| better-hook | 1 Skill | Hook 生命周期、处理器、安全与验证 | 保留，作为 Hook 专家 Owner |
| better-writing | 1 Skill | 跨组件写作表达规范与风格审查 | 保留，统一写作知识 Owner |
| writing-reviewer | 1 Agent | 大范围、独立上下文的只读表达审查 | 保留候选；补充宿主权限验证 |
| Commands | 0 | 用户主动发起复杂任务并组织工作流 | 首期创建最小入口，候选完整 Harness 审查 |
| Hook 配置 | 0 | 生命周期事件自动化 | 暂不创建 |
| Scripts | 6 | 确定性盘点、静态检查和可重复验证 | 统一职责与测试映射，不按数量扩张 |
| References | 30 | 由所属 Skill 按需加载的权威细则 | 建立 Owner / 加载条件 / 消费者映射 |

### 2.1 组件知识 Owner

- 插件整体架构、Command 编排、插件级审计：`better-harness`。
- 项目本地上下文、Rules、项目级组件组合与工程门禁：`better-project-harness`。
- Skill、Agent、Hook 的专业设计方法：分别由 `better-skill`、`better-agent`、`better-hook` 唯一维护。
- 跨组件语言、结构和表达质量：`better-writing` 唯一维护。
- 阶段交接、组合契约、运行时证据等级：正式架构阶段应指定单一权威位置；不在多个 Skill 中复制整套协议。
- `writing-reviewer` 只负责隔离执行与审查交付，不拥有写作方法论。

### 2.2 已发现的知识治理事项仍需进入实施设计

- `better-skill/references/writing-style.md` 与 `better-writing/references/style-guide.md` 存在写作规范重叠，目标应由 better-writing 唯一维护。
- `better-writing/references/component-writing.md` 同时涉及表达规范与 Skill / Agent / Hook 专业设计细节；应收敛为表达层规则，专业语义回归各领域 Owner。
- 每份 Reference 应记录唯一 Owner、触发/加载条件、适用任务、核心消费者和处置理由。被引用不等于运行时已加载。
- Scripts 当前存在盘点范围与测试映射不统一的问题；`inventory.py` 与 `inspect_harness.py` 不应在没有清楚契约的情况下并存为相似入口。

## 3. 关系模型：已证实与尚未建立的连接

关系必须区分文档引用、配置装配和真实运行时调用。下表是当前仓库可由静态文件支持的事实，不将文字提及推断为实际调用。

| 起点 | 关系 | 目标 | 当前证据 | 结论 |
| --- | --- | --- | --- | --- |
| writing-reviewer Agent | preloads（配置声明） | better-writing Skill | Agent frontmatter 的 `skills` 字段 | 配置已声明；宿主实际装配仍待运行验证 |
| better-harness Skill | documents / recommends | better-skill、better-agent、better-hook、better-writing、better-project-harness | 主文件中专家路由说明 | 仅为路由指引；没有 Skill 工具调用证据 |
| better-project-harness Skill | documents / recommends | better-skill、better-agent、better-hook、better-writing、better-harness | 主文件中专家路由说明 | 仅为路由指引；没有 Skill 工具调用证据 |
| Skills | loads（文档资源） | 各自 references | 主文件中的相对路径与加载说明 | 有资源导航；实际读取取决于任务执行 |
| Scripts | executes | 无可证实的 Command 调用方 | 当前没有 Command；CI 有部分脚本调用 | 部分脚本有 CI 消费者，插件内工作流调用链未建立 |
| CI | executes | 部分 Scripts / Tests | 仓库工作流配置（需实施阶段再做逐项映射） | 只证明 CI 配置调用，不代表 Command 调用 |
| Hook | triggers | 无 | 没有 hooks 配置 | 不存在 |
| Command | invokes / delegates | Skills / Agent / Scripts | 当前没有 Command 文件 | 不存在可验证的编排链 |

**架构设计必须补齐的不是更多箭头，而是每条边的执行机制、输入、输出和证据。**正式设计中的关系图要把 `documents` 与 `invokes`、`preloads`、`loads`、`delegates`、`executes`、`triggers` 分开表达。

## 4. Claude Code 平台机制核验

核验依据包括 Claude Code 官方文档，以及 Anthropic 官方 `claude-plugins-official` 仓库的 `plugin-dev` 实现样本。官方样本是机制参考，不意味着必须照搬其所有组件或流程。

| 能力 | 官方机制事实 | 对本插件的架构含义 | 验证状态 |
| --- | --- | --- | --- |
| 用户入口 | Skills 可通过 `/<name>` 显式调用；旧式自定义 Command 文件仍兼容 | Command 可保留为显式工作流入口；Skills 继续提供独立入口 | 文档/源码已核验；目标版本运行待验证 |
| Command 文件 | 官方 plugin-dev 仍提供 `commands/create-plugin.md` 端到端工作流 | 插件 Command 目录有真实官方用例；可作为本插件编排实现参考 | 官方源码已核验 |
| Command 加载专家 Skill | `create-plugin.md` 的正文明确使用 Skill 工具加载 `plugin-structure` 及各领域专家 Skill | Command 可以在工作流中显式装配专业 Skill，而非复制方法正文 | 官方源码已核验；本插件运行链待验证 |
| Agent 委派 | 官方 Command 样例的 allowed-tools 包含 Task，并在工作流中使用专项 Agent | 有独立上下文或并行收益时可由 Command 委派；本插件不因此批量新增 Agent | 官方源码已核验；本插件运行链待验证 |
| Agent 预加载 Skill | Subagent 配置支持 `skills` 字段 | writing-reviewer 可声明预加载 better-writing | 官方机制与静态配置已核验；实际加载待验证 |
| Skill 自身工作流 | Skill 可作为知识资源或用户可调用工作流；也可配置 fork context | 不应把所有流程都做成 Command；单一专业任务仍可由 Skill 独立承接 | 官方文档已核验 |
| Hook | Hook 在宿主生命周期事件触发 | 仅用于必须自动发生的事件，不承担本插件通用编排 | 官方文档已核验；本插件无配置 |
| Script | Command / Skill / Agent 可在授权工具范围内执行脚本或工具 | Script 作为确定性执行层，需明确命令入口、参数、退出码和输出 | 平台机制可用；本插件调用契约待设计 |

### 4.1 Command 与 Skill 的关系：本项目的明确决策

官方当前推荐新项目优先使用 Skill 目录格式，并将旧式 Command 视为兼容格式；与此同时，官方 plugin-dev 仍保留真实的 `commands/create-plugin.md`，并用它组织端到端工作流、按需调用 Skill、使用 Agent 和工具。

本项目采用以下产品决策：

- 保留独立 `commands/` 目录，表达用户主动发起的编排任务。
- 保留 `skills/` 目录，表达可独立触发或按需装配的专业知识与任务方法。
- Command 可以显式调用 Skill 工具；Command 的内容只定义工作流和交接契约，不复制专家 Skill 的方法。
- 不把“官方偏向 Skill 入口”误解为“Command 已不可用”；也不把官方样例的存在误解为所有插件都必须使用 Command。
- 正式实现前，在目标 Claude Code 版本验证插件 Command 的发现、命名空间、参数传递、Skill 工具调用、Task 委派和脚本路径。

### 4.2 平台事实与运行时事实分开

当前可以确认的是文档定义和官方源码中的实现模式。尚不能据此确认：

- 当前 NexusOps 插件安装后 Command 是否被宿主发现；
- Command 调用 Skill 工具时，是否能准确加载命名空间内的目标 Skill；
- Agent 的 `skills` 预加载在当前目标版本是否如预期生效；
- Agent 工具限制是否构成可靠的只读边界；
- 插件路径变量、工作目录、Bash 权限和脚本退出语义在真实会话中的表现；
- 整条工作流能否在失败、阻塞、部分完成时正确停止和恢复。

以上项目在没有真实宿主运行记录前统一标记为 UNKNOWN，不可用静态检查替代。

## 5. 首个编排工作流：候选方案

### 候选入口：完整 Harness 审查

该任务适合作为首个编排验证对象，因为它天然需要整体架构判断、按需专家方法、确定性盘点、证据核验和统一交付。它也能同时覆盖插件级与项目级 Harness 的边界判断。

建议工作流阶段：

| 阶段 | 主责 | 专业能力 / 工具 | 产物与门禁 |
| --- | --- | --- | --- |
| 1. 任务基线 | Command 所在主会话 | 仓库信息、用户范围与授权 | 目标、范围、分支/提交、验收条件；授权不清则阻塞 |
| 2. 资产盘点 | 主会话 | 现有 inventory / inspect 脚本 | 资产清单、覆盖范围、脚本退出结果；不得将清单当作审计结论 |
| 3. 架构分析 | 主会话 | better-harness 或 better-project-harness | 能力地图、Owner、关系图、风险与证据 |
| 4. 专家复核 | 主会话按需装配 | better-skill / better-agent / better-hook / better-writing | 只调用命中问题域的专家；记录实际加载与结论 |
| 5. 隔离审查（可选） | writing-reviewer | better-writing 预加载 | 仅在审查范围大、上下文隔离确有价值时委派；产物为独立审查报告 |
| 6. 静态验证 | 主会话 | 统一后的 Scripts / Tests | 机器可判定的检查结果、失败明细 |
| 7. 综合与交付 | 主会话 | 整体审计方法与报告规范 | 问题分级、根因、建议、未知项、验证证据和报告位置 |

**流程控制原则：**

- 不是每次审查都调用全部专家。根据资产类型、发现的问题和风险按需加载。
- 不将所有阶段拆成 Agent；默认由主会话负责计划、推进、综合和验收。
- writing-reviewer 是可选审查角色，不是强制步骤。
- 脚本失败时保留错误证据并停止依赖该结果的门禁，不得忽略失败继续宣称通过。
- 简单范围或只读问答可以直接调用 Skill，不强制进入完整 Command。
- 未经用户授权不执行写入、删除、提交、发布等高影响动作。
- 每个阶段只传递下游需要的最小上下文与产物，不建立无意义的状态文件。

## 6. 架构设计阶段需要正式作出的决策

以下事项作为下一份《编排式 Harness 架构设计方案》的必答项：

1. **入口契约：**Command 命名、参数、触发方式、适用/不适用条件、权限边界和用户可见输出。
2. **编排契约：**阶段选择、专家 Skill 装配条件、Agent 委派准入、脚本调用顺序、门禁与停止条件。
3. **组件关系协议：**关系类型、证据要求、Owner、消费者、输入输出和失败语义。
4. **上下文策略：**主会话保留哪些内容；哪些大范围审查可以交给 Agent；如何避免重复加载和无效上下文膨胀。
5. **脚本体系：**统一 inventory / inspect / validate 的边界、JSON 输出 schema、退出码、错误输出、测试映射和 CI 入口。
6. **Reference 治理：**唯一 Owner、加载路由、必读条件、孤儿资源检测和重复知识迁移。
7. **写作知识归并：**better-writing 作为表达规范 Owner，专业组件 Skill 保持设计语义所有权。
8. **平台兼容策略：**Claude Code 版本基线、官方来源、核验日期、兼容字段、运行时测试和升级回归。
9. **运行时验收：**Command 发现、Skill 调用、Agent 预加载/委派、脚本执行、失败恢复和最终结果质量的端到端测试。
10. **迁移策略：**现有组件保留、修改、合并、迁移或删除的依据与顺序；知识保留和回归要求。

## 7. 最低验收标准

架构方案不以“组件文件齐全”为完成条件。至少要证明：

- 一个用户可发现、可主动发起的 Command 真实组织了一个完整任务。
- Command 按需调用专业 Skill，并能证明专家方法确实进入执行上下文。
- Agent 只在必要时委派；输入、输出、权限和失败行为可检查。
- 确定性 Script 有稳定接口、测试和明确退出语义。
- 每个阶段都有可识别产物和门禁；失败不会被静默吞掉。
- 结果由主会话依据原始目标验收，而非依赖执行者自报完成。
- 简单任务不会被迫走重型流程。
- 平台未验证的行为、覆盖不足和未知风险被明确记录。

验证分层仍采用：结构存在、格式解析、注册发现、加载装配、调用执行、结果有效性。静态通过不能升级为运行时 VERIFIED。

## 8. 本轮范围与限制

本轮完成了 GitHub 仓库远程只读核验、核心 Skill / Agent / Script / Manifest / README 阅读，以及官方文档和官方插件源码对照。没有修改现有专业组件，没有运行本地 Python 测试、GitHub Actions，也没有在 Claude Code 真实宿主安装和执行插件。

因此，本文件是正式架构设计的输入基线，不是运行时验收报告。正式设计和实现阶段必须补齐真实宿主测试；无法运行时应明确标记 UNKNOWN。
