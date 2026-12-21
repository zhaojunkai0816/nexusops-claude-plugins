# Better Harness 现状审计报告

> 审计阶段：阶段一（现状盘点与问题识别）
> 审计分支：`dev`
> 审计基线：`e3d4399b80150915763ad3a9421d4566e9e20a5fde6acae2a2ac02ff6c9a09f1`
> 审计日期：2026-12-21
> 状态：初始基线；平台运行时行为尚未验证

## 1. 审计目标与原则

本次审计判断当前 Better Harness 的真实资产、职责归属、编排实现程度、静态验证能力和主要架构风险，为后续架构重构提供依据。

历史 31 个文件导出包仅作为知识来源之一，不是目标结构、文件数量或内容写法的约束。后续可以重写、合并、拆分、迁移或移除任何内容；决策依据是用户价值、专业正确性、知识独特性、可维护性和可验证性。保留有价值的知识，不保留不合理的结构。

本阶段只审计，不修改既有组件实现。本文是审计记录，不代表当前架构已经通过运行时验证。

## 2. 仓库与资产基线

### 2.1 仓库状态

- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- HEAD：`e3d4399b80150915763ad3a9421d4566e9e20a5fde6acae2a2ac02ff6c9a09f1`
- HEAD 提交：`docs(better-harness): establish orchestration architecture`
- 父提交：`205553b16e109079257916ae5e259c8b2152b51512a27a1c1594a51bd416a168`
- 当前仓库树使用 64 位 Git 对象 SHA；CI 工作流采用 codeload 下载快照，避免本地 checkout 的对象格式假设。

### 2.2 Better Harness 资产数量

当前插件目录共有 49 个文件：

| 类型 | 数量 | 说明 |
| --- | ---: | --- |
| Skill 主文件 | 6 | better-harness、better-project-harness、better-skill、better-agent、better-hook、better-writing |
| References | 30 | 分布在六个 Skill 下 |
| Agent | 1 | writing-reviewer |
| Command | 0 | 当前没有独立 `commands/` 目录或 Command 文件 |
| Hook 配置 | 0 | 当前没有 `hooks/hooks.json` |
| Script | 6 | 资产盘点、检查、验证等 Python 脚本 |
| Docs | 3 | 架构方案、迁移映射、退役 Command 经验 |
| Tests | 1 | Python 脚本测试文件 |
| Manifest | 1 | 插件 manifest |
| README | 1 | 插件说明与安装方式 |

仓库 Marketplace 当前登记一个插件 better-harness。插件 CI 在 push（dev/main）和 pull request 时运行 Python 编译、结构验证、资产检查、Agent 静态检查和单元测试。

### 2.3 组件现状

- 六个 Skills 已覆盖插件架构、项目级 Harness、Skill、Agent、Hook 和写作方法。
- writing-reviewer 是唯一 Agent，预加载 better-writing，声明 Read/Grep/Glob 工具。
- 当前没有独立 Command 实现。README 和架构文档将 Command 定义为正式架构组件，但尚未落地真实用户任务入口。
- 当前没有 Hook 配置；better-hook 是设计和审查方法，不是已启用的生命周期自动化。
- Scripts 主要提供静态资产盘点和格式/引用检查，不能证明 Claude Code 运行时发现、加载或调用。

## 3. 已确认的问题

### BH-A01：编排架构定义了 Command，但没有可用的独立 Command 实现

**优先级：P1**

证据：
- `docs/orchestration-architecture.md` 将 Command 定义为用户任务入口与工作流编排层，并在第 7.2 节提出“完整 Harness 审查”作为首个候选工作流。
- README 的能力体系将 Command 列为正式组件。
- 当前插件目录没有 `commands/` 目录或独立 Command 文件。

影响：
- 架构中的核心用户入口仍停留在设计层。
- 用户需要依赖直接触发 Skill 或自然语言指令启动工作，无法从插件资产中找到已定义、可复用、带阶段控制和验收契约的正式工作流。
- 不能验证 Command 是否真正能调度 Skill、Agent、Script 并控制阶段门禁。

判断边界：
- 某些 Skill 可能可被用户直接调用；这不等于已经实现了独立的 Command 工作流，也不能据此声称 Command 编排链路存在。

整改方向：
- 先依据真实用户任务确定最小的首个 Command，优先评估完整 Harness 审查。
- 明确 Command 文件格式、用户输入、阶段、专业能力装配、委派条件、脚本调用、验收、失败和交付契约。
- 不按 Skill 数量或流程阶段批量创建 Command。

### BH-A02：资产盘点与验证脚本没有把 Command 纳入检查对象

**优先级：P1**

证据：
- `scripts/inspect_harness.py` 盘点 Skills、Agents、Hooks、Scripts 和 References，没有 Command 资产。
- `scripts/inventory.py` 盘点项目 Skills、Agents、Hooks、Scripts、Rules 和上下文文件，也没有 Command。
- `scripts/validate.py` 只遍历 Skills 与 Agents 的 Markdown 文件，不检查 Command 的 frontmatter、资源引用或结构。
- 当前 CI 没有 Command 发现、格式验证或工作流测试步骤。

影响：
- 即使后续添加 Command，现有自动化也可能完全看不到它。
- 核心编排入口缺少结构性回归保护，容易出现失效路径、断裂引用或文档与实现漂移。

整改方向：
- 先定义 Command 的实际平台格式和最小契约，再扩展统一资产模型、静态验证和测试。
- 不在平台格式尚未核实前编写自定义 Command 解析器。

### BH-A03：架构文档的编排原则较完整，但平台执行映射仍未具体化

**优先级：P1**

证据：
- 架构文档已定义职责、组件准入、生命周期、交接、状态、失败恢复、关系语义和验收层级。
- 第 11 节明确指出 Command 文件格式、参数展开、Skill 调用方式、Agent 权限和宿主发现行为仍需按目标 Claude Code 版本验证。
- 当前没有 Command 实现或运行记录可用于验证这些机制。

影响：
- 当前文档更接近架构原则和治理基线，尚不足以单独指导开发者实现一个可运行的端到端工作流。
- “加载 Skill”“委派 Agent”“调用 Script”等设计描述尚未全部映射到宿主真实支持的机制和可观测证据。

整改方向：
- 下一阶段对照目标 Claude Code 版本的官方插件源码、文档和实际可运行机制，建立平台能力矩阵。
- 为每条编排关系标明实现机制、静态证据、运行证据和限制。
- 以最小真实工作流验证，不用抽象流程图代替运行链路。

### BH-A04：脚本职责与调用关系需要重新梳理

**优先级：P2**

证据：
- `inventory.py` 与 `inspect_harness.py` 都提供资产盘点，但面向范围不同，当前没有明确说明二者的唯一职责边界和使用场景。
- `inventory.py` 未出现在当前 CI 步骤中；现有测试中的 InventoryTests 实际调用的是 `inspect_harness.inventory`，没有直接测试 `inventory.py`。
- `validate_hooks_config.py` 存在，但当前仓库没有 Hook 配置，也没有在 CI 中调用该验证器。

影响：
- 存在脚本能力重叠、未使用脚本和未接入验证器；维护者难以判断哪些是正式接口、哪些只是实验或备用实现。
- 后续扩展 Command 验证时可能继续增加分散脚本，而不是形成统一验证入口。

整改方向：
- 建立每个脚本的目的、调用者、输入输出、退出码、覆盖范围和测试映射。
- 判断合并、保留或退役；仅保留有明确消费者和独立价值的脚本。
- 将适用的验证器接入统一 CI，并为保留脚本补齐测试。

### BH-A05：通用结构验证覆盖范围不完整

**优先级：P2**

证据：
- `validate.py` 检查 Marketplace 条目、插件 manifest 基本字段、Skills/Agents 的 frontmatter 和部分本地资源引用。
- 它不遍历 References、Docs、Scripts 自身的文档链接，也不验证 Command；Hook 配置由独立脚本处理，但该脚本当前没有进入 CI。
- 当前 frontmatter 检查采用正则和有限字段提取，不是完整 YAML 解析。

影响：
- 组件主文件中的部分断链可被发现，但 References 内部断链、部分格式错误和未纳入扫描范围的资产可能漏检。
- 静态检查覆盖范围容易被误解为“插件整体验证通过”。

整改方向：
- 按资产类型定义检查边界，使用适当的解析器或 schema，不用正则假装完整解析 YAML。
- 在报告中明确检查覆盖范围；不要把未扫描或未验证项目默认为通过。

### BH-A06：退役 Command 知识与当前 Command 架构需要更清晰地区分

**优先级：P2**

证据：
- `docs/retired-command-lessons.md` 和迁移映射说明旧版 better-command 专项材料退役。
- 新架构同时明确 Command 是当前体系中的正式用户入口与编排组件。

影响：
- 如果只看到“Command 已退役”的历史表述，维护者可能误以为当前架构不应使用 Command；这与用户确定的编排方向相冲突。

整改方向：
- 保留仍有效的历史经验，但明确区分“旧版 better-command Skill/专属知识包退役”与“Command 作为 Claude Code 用户入口机制继续存在”。
- 当前平台的 Command 语法和机制只由经过版本核验的文档负责。

## 4. 当前值得保留、但仍需验证的设计

1. Command 负责工作流，Skill 负责专业知识，Agent 只在隔离/权限/并行有实际收益时使用，Script 负责确定性操作，Hook 绑定生命周期。这一职责划分方向正确。
2. 不为每个 Skill 配 Agent、不为每个阶段建 Command 的最小化准入原则应保留。
3. 插件级 better-harness 与项目级 better-project-harness 的审查对象边界清晰，应继续保持。
4. writing-reviewer 与 better-writing 分离知识 Owner 和执行角色的设计合理，但其只读权限仍应通过目标宿主验证。
5. 六层运行时证据模型、组件关系语义、交接与失败恢复规则有价值，可作为后续架构完善的输入；需要去重、合并权威定义并与真实平台机制对齐。

## 5. 后续审计重点

阶段一的下一步应完成内容级和平台级核验：

1. 逐一审查六个 Skill 主文件与 30 个 References 的实际知识价值、职责重叠、路由可达性、过期平台主张和表达质量。
2. 建立全部组件、References、Scripts、Tests、CI 之间的真实引用/调用关系图，区分文档关系和执行关系。
3. 核验当前 Claude Code 的 Command、Skill、Agent 和插件发现机制，尤其是 Command 与 Skill 作为用户入口的关系。
4. 审查 Agent frontmatter、工具权限和 Skill 预加载是否符合目标宿主版本。
5. 运行可执行的静态检查与单元测试；记录真实命令和输出。Claude Code 交互式运行时验证需在可用宿主环境中另行执行。
6. 对照官方插件源码，识别可复用的编排模式与不应照搬的实现细节。

## 6. 本阶段结论

当前 Better Harness 已经有较好的组件知识基础和一份覆盖面较广的编排架构草案，但**尚未形成真正可运行的 Command 驱动编排系统**。最重要的缺口不是 Agent 数量，而是缺少真实用户工作流入口、平台机制映射、可追溯的组件接线，以及覆盖这些入口的自动化验证。

后续重构应以真实任务和宿主能力为依据，允许大幅调整现有结构。保留知识资产的价值，不保留不合理的历史形态。

### 审计证据边界

本报告已核对 dev 分支树、49 个文件清单、架构文档、README、迁移映射、退役 Command 经验、六个 Skill 主文件的关键部分、writing-reviewer、主要脚本、测试与 CI，以及部分核心 References。其余 References 的完整内容审阅、全量平台文档核验和运行时测试尚未完成；因此不对未检查内容作质量结论，也不宣称端到端行为已验证。
