---
description: "按 NexusOps 架构标准与 Anthropic 官方 plugin-dev 能力，从需求发现到实现、验证和文档交付，创建 Claude Code 插件。"
argument-hint: "<插件目标、用户需求或能力描述>"
allowed-tools: Read, Grep, Glob, Skill, Agent, Edit, Write, TodoWrite, AskUserQuestion, Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git rev-parse:*), Bash(git show:*), Bash(claude plugin validate *)
---

# Better Plugin：创建插件

本 Command 是 NexusOps 新插件创建的唯一工作流入口。它吸收官方 `/plugin-dev:create-plugin` 的八阶段创建主线，并增加 Better 插件边界、依赖治理、Harness 编排、组件设计与质量标准和独立架构验收。

主会话是工作流 Owner、唯一集成者和最终验收者。官方 Skills 提供平台实现方法，Better Skills 提供设计与质量标准，Better Harness 负责复杂组件编排。不要把专业规范复制到本 Command。

## 开工门禁

1. 显式调用 `better-plugin:better-plugin`，读取其任务路由。
2. 显式调用官方 `plugin-dev:plugin-structure`。若该 Skill 不可用，停止并返回 `BLOCKED(官方平台能力不可用)`；不得继续依赖模型记忆。
3. 将 `$ARGUMENTS` 解析为需求描述、目标仓库/目录、目标用户、约束和授权。缺少关键目标或写入位置时，使用 AskUserQuestion 只问必要问题。
4. 用 TodoWrite 建立八阶段任务清单；阶段状态使用 PENDING、RUNNING、PASS、FAIL、BLOCKED、SKIP。
5. 确认当前仓库、分支、HEAD、工作区状态、现有插件资产和用户允许的修改范围。不得覆盖已有文件或切换分支。
6. 明确本次是否仅设计、允许创建文件、允许执行验证；安装到用户环境、推送、发布和不可逆动作不包含在默认授权内。

## 八阶段流程

| 阶段 | 目标 | 主要产物 | 完成判据 |
| --- | --- | --- | --- |
| 1. Discovery | 发现用户问题与插件目标 | 需求基线、成功结果、非目标 | 用户价值和范围明确 |
| 2. Product Architecture | 判断插件边界和 Owner | 插件定位、拆分/合并决策、能力边界 | 独立插件价值成立，Owner 唯一 |
| 3. Component Planning | 规划 Skill / Agent / Command / Hook / MCP / Settings | 组件清单、官方与 Better 能力映射 | 每个组件有必要性、Owner 和消费者 |
| 4. Detailed Design | 设计契约和协作方式 | 目录、Manifest、依赖图、输入输出、权限、门禁 | 平台约束与设计与质量标准无冲突 |
| 5. Structure Creation | 创建插件骨架 | 目录、Manifest、最小 README | 结构可解析，路径和名称一致 |
| 6. Component Implementation | 实现组件 | 组件文件、脚本、配置和资源 | 组件逐项符合官方与 Better 标准 |
| 7. Validation & Testing | 验证结构、依赖、加载和行为 | 官方 Validator、专项检查、宿主测试证据 | 适用门禁通过，未知项已披露 |
| 8. Documentation & Handoff | 完成文档和交付 | README、版本、迁移/发布说明、交付总结 | 文档与实际资产一致，交接完整 |

任何阶段 FAIL 或 BLOCKED 时，不得让下游阶段消费不完整产物。

## 阶段 1：Discovery

- 明确用户、使用场景、痛点、期望结果、约束和成功判据。
- 识别已有插件或项目资产是否已提供相同能力。
- 区分插件产品能力、Harness 编排需求和单一组件需求。
- 若需求仍有多个实质不同解释，先澄清再设计。

## 阶段 2：Product Architecture

- 判断是否值得成为独立 Plugin；比较扩展现有插件、项目内资产和单 Skill 方案。
- 明确核心能力、非目标、Owner、用户边界、权限和生命周期。
- 确定组件归属唯一；不得仅因目录或文件数量拆分插件。
- 涉及 Manifest、目录、自动发现和平台字段时使用官方 `plugin-dev:plugin-structure`。
- 需要产品架构独立复核时委派 `better-plugin:plugin-architecture-reviewer`。

## 阶段 3：Component Planning

对每个候选组件回答：解决什么用户任务、为什么不能由已有组件承担、谁维护、谁调用、输入输出是什么、权限和副作用是什么、如何验证。

按组件装配能力：

| 组件 | 官方必需 Skill | Better 专业 Skill |
| --- | --- | --- |
| Skill | `plugin-dev:skill-development` | `better-harness:better-skill` |
| Agent | `plugin-dev:agent-development` | `better-harness:better-agent` |
| Command | `plugin-dev:command-development` | `better-harness:better-harness`（编排设计） |
| Hook | `plugin-dev:hook-development` | `better-harness:better-hook` |
| MCP | `plugin-dev:mcp-integration` | Better Plugin 依赖与安全治理 |
| Settings | `plugin-dev:plugin-settings` | Better Plugin 生命周期治理 |

插件结构始终使用 `plugin-dev:plugin-structure`。组件专业标准与官方平台方法都必须加载，不得相互替代。

当出现多组件协作、复杂加载、并行、交接或整体验收时，调用 `better-harness:better-harness` 建立能力组合和执行顺序。简单插件不强制执行完整 Harness 设计。

## 阶段 4：Detailed Design

形成可实施设计，至少包含：

- 插件名称、描述、版本、用户价值、目标和非目标；
- 目录树、Manifest 字段和组件声明；
- 每个组件的 Owner、触发、输入、输出、权限、失败语义和消费者；
- 运行时依赖、能力协作、知识引用、可选集成和 Bundle 成员分类；
- 依赖方向、版本约束、缺失处理和跨 Marketplace 信任；
- 加载、编排、状态、阶段门禁、恢复和集成验收；
- 静态检查、官方 Validator、组件测试和宿主行为测试；
- README、兼容性、迁移和发布计划。

不确定的平台事实标记 UNKNOWN，先核验官方资料，不写成确定约束。

## 阶段 5：Structure Creation

- 创建最小必要目录和 `.claude-plugin/plugin.json`。
- Manifest 与 Marketplace 条目名称、版本和描述保持一致。
- 组件放在插件根目录下的正确组件目录；不要把组件误放入 `.claude-plugin/`。
- 只创建实际需要的组件；不创建空占位目录或对称资产。
- 保留仓库已有文件；写入前检查目标路径，发现冲突先停下确认。

## 阶段 6：Component Implementation

按依赖顺序实现，每次只处理明确范围：

1. 调用该组件对应的官方 Skill。
2. 调用对应 Better 专业 Skill。
3. Agent 创建/实质修改时按需调用 `plugin-dev:agent-creator`。
4. Skill 创建/实质修改后按需调用 `plugin-dev:skill-reviewer`。
5. 复杂多组件协作由 Better Harness 设计和整合。
6. 主会话检查改动与设计一致，确认权限、副作用和失败处理。

不要同时启动官方 `/plugin-dev:create-plugin`。它与本 Command 都是端到端创建编排入口，嵌套使用会产生重复发现、重复规划和冲突门禁。

## 阶段 7：Validation & Testing

按层次分别验证：

1. JSON、YAML、frontmatter 和目录结构静态检查。
2. 执行 `claude plugin validate <plugin-path>`。
3. 调用官方 `plugin-dev:plugin-validator`。
4. 验证 Marketplace 条目、依赖解析、版本约束和跨市场允许列表。
5. 在隔离环境安装或使用 `--plugin-dir` 验证组件发现与加载。
6. 对 Skill、Agent、Command、Hook、MCP 执行代表性行为测试。
7. 检查权限、失败路径、禁用、升级和卸载影响。

记录命令、退出码、目标 revision、Claude Code 版本、观察结果和限制。没有真实宿主证据时标记 UNKNOWN；静态通过不能写成运行时通过。

## 阶段 8：Documentation & Handoff

- README 说明安装、入口、配置、依赖、平台要求和使用示例。
- 核对 README、Manifest、Marketplace 和真实目录一致。
- 更新版本与必要的迁移/兼容说明；不擅自创建或推送发布标签。
- 汇总创建的文件、关键设计决策、实际调用的官方与 Better 能力、验证证据、遗留问题和下一步。
- 如需保存审查/实施报告，放入目标项目 `.claude/reports/`，使用新文件名，不覆盖已有报告。

## 停止条件

- 官方 plugin-dev 或 Better Plugin 的必需依赖不可用：BLOCKED。
- 目标仓库、分支、范围或写入授权不明确：暂停并询问。
- 设计与平台官方事实冲突：先修订设计，不带病实现。
- 依赖不可解析、验证失败或关键行为 UNKNOWN：不得报告完整通过。
- 目标文件已存在且覆盖会丢失内容：停止并请用户决定。
- 需要安装到用户环境、推送、发布或执行不可逆动作：单独取得明确授权。

## 最终交付格式

- **结论**：PASS / PARTIAL / BLOCKED / FAIL。
- **插件定位**：用户价值、边界和 Owner。
- **实现摘要**：组件清单与变更路径。
- **能力装配**：实际加载的官方 Skills、Better Skills 和 Agent。
- **依赖**：提供者、关系类型、版本和解析证据。
- **验证**：命令、退出码、宿主版本和行为证据。
- **未完成项**：UNKNOWN、风险、阻塞和恢复条件。
- **下一步**：明确需要用户决定或授权的动作。
