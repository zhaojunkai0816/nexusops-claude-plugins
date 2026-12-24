# Better Plugin

Claude Code 插件端到端工程入口：整合 Anthropic 官方平台开发能力与 NexusOps 团队架构、编排和专业标准，覆盖插件从设计、实现、审查、重构到发布的完整生命周期。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-plugin@nexusops-plugins
```

本插件声明必需插件依赖，由宿主按插件依赖解析规则安装；任一依赖未能解析或安装时，插件开发工作流阻断，不静默降级。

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

这是 NexusOps 的端到端创建工作流，覆盖八阶段流程，并额外加入团队插件边界、Harness 编排、依赖治理、质量评审和交付门禁。它是创建新插件的主入口。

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

## 平台验证

静态 Manifest 校验、依赖解析、安装、组件发现、Skill 加载、Agent 调用和真实行为验证分别记录。未在目标 Claude Code 宿主实测的行为必须标记 UNKNOWN；文档或依赖声明本身不构成运行时通过证据。
