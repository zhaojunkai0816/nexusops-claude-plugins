# Better Plugin

Claude Code 插件端到端工程入口：整合 Anthropic 官方平台开发能力与 NexusOps 团队架构、编排和专业标准，覆盖插件从设计、实现、审查、重构到发布的完整生命周期。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-plugin@nexusops-plugins
```

Better Plugin 声明了两个必需插件依赖：

- `better-harness@nexusops-plugins`：提供 Harness 架构、组件编排及 Better Skill / Agent / Hook / Writing 专业方法。
- `plugin-dev@claude-plugins-official`：Anthropic 官方平台开发工具包，提供 Claude Code 插件结构、组件实现、官方 Agent 与验证能力。

Claude Code 会按插件依赖解析规则安装依赖。官方 Marketplace 标识为 `claude-plugins-official`；NexusOps Marketplace 已声明允许该跨 Marketplace 依赖。若宿主未能解析或安装任一必需依赖，插件开发工作流必须阻断，不得静默降级。官方 Marketplace 未出现在当前宿主时，先添加：

```text
/plugin marketplace add anthropics/claude-plugins-official
```

## Quick Start

- 新建插件：`/better-plugin:create-plugin 做一个用于 ... 的插件`
- 判断边界：直接说「这个功能该做成插件吗」
- 发布前检查：直接说「检查这个插件的发布准备度」

## 用户入口

### 统一 Skill

`/better-plugin:better-plugin`

用于插件设计、实现、审查、重构和发布治理。主 Skill 识别任务模式并按需装配官方与 Better 专业能力。

### 插件创建 Command

`/better-plugin:create-plugin <需求描述>`

这是 NexusOps 的端到端创建工作流，吸收并重写官方 `/plugin-dev:create-plugin` 的八阶段流程，额外加入团队插件边界、Harness 编排、依赖治理、质量评审和交付门禁。它是创建新插件的主入口；不要再并行启动官方创建 Command，以免出现两个流程 Owner。

## 五种工作模式

| 模式 | 用途 | 默认副作用 |
| --- | --- | --- |
| Design | 插件定位、边界、组件、依赖与架构方案 | 只读分析与方案 |
| Implement | 按批准的设计创建或修改插件 | 修改目标仓库 |
| Audit | 插件架构、平台规范、依赖和发布准备度审查 | 只读 |
| Refactor | 插件拆分、合并、迁移与依赖调整 | 按授权修改 |
| Release | 版本、依赖、安装、加载、兼容和发布验收 | 默认不发布 |

## 资产结构

| 资产 | 职责 |
| --- | --- |
| `skills/better-plugin/SKILL.md` | 统一入口、模式路由、Owner 装配和最终验收 |
| [`plugin-ecosystem-architecture.md`](skills/better-plugin/references/plugin-ecosystem-architecture.md) | 插件产品边界、组件归属、Manifest 与平台结构 |
| [`plugin-development-workflow.md`](skills/better-plugin/references/plugin-development-workflow.md) | 端到端工作流、官方能力映射、阶段门禁与输出契约 |
| [`plugin-dependency-and-lifecycle.md`](skills/better-plugin/references/plugin-dependency-and-lifecycle.md) | 依赖、Bundle、Marketplace、版本、升级与发布 |
| `commands/create-plugin.md` | 用户主动启动的新插件创建工作流 |
| `agents/plugin-architecture-reviewer.md` | 独立只读插件架构复核 |

## 能力 Owner

- Better Plugin：插件产品架构、端到端工作流和生命周期治理。
- Better Harness：Harness 组件模型、加载、协作、编排和整体验收。
- Anthropic 官方 plugin-dev：Claude Code 平台知识、组件实现方法、官方创建辅助 Agent 和 Validator。
- Better Harness 内的 `better-skill`、`better-agent`、`better-hook`、`better-writing`：对应组件设计与质量标准。

官方平台能力与 Better 设计质量标准是互补关系，不得相互替代。每个任务只加载涉及的官方 Skill 和 Better 专业 Skill；插件结构判断始终以官方平台事实为准。

## 官方上游

- Marketplace：`claude-plugins-official`
- Plugin：`plugin-dev`
- 当前核验版本：`0.1.2`
- 上游仓库：[anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev)

官方插件当前没有可用的 `plugin-dev--v<version>` 发布标签，因此本插件使用不带版本约束的官方依赖声明，接受该 Marketplace 当前提供的版本。升级时必须执行上游变化审查和端到端回归，不得把未经验证的新版本自动视为兼容。

## 平台验证

静态 Manifest 校验、依赖解析、安装、组件发现、Skill 加载、Agent 调用和真实行为验证分别记录。未在目标 Claude Code 宿主实测的行为必须标记 UNKNOWN；文档或依赖声明本身不构成运行时通过证据。
