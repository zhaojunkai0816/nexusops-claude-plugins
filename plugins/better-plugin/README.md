# Better Plugin

Claude Code 插件的产品架构与工程治理入口：负责插件从定位、边界、Manifest 与组件组织、跨插件依赖和 Bundle，到 Marketplace 分发与版本发布的生命周期。

它不维护 Harness 内部组件协作和组件内部设计规范；相关内容由 `better-harness` 及其专业组件 Owner 负责。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-plugin@nexusops-plugins
```

## 入口

通过 `better-plugin:better-plugin` Skill 使用，支持四种工作模式：

| 模式 | 用途 |
| --- | --- |
| Design | 新插件规划、边界设计与 Manifest 方案 |
| Audit | 现有插件架构、依赖和发布准备度审查 |
| Refactor | 插件拆分、合并、依赖调整与迁移规划 |
| Release | Manifest、依赖、安装、加载、升级与发布验证 |

不提供独立 Agent 或 Command；需要隔离复核或端到端验证时按对应专业 Owner 的方法执行。

## 知识体系

| Reference | 唯一知识域 | 加载时机 |
| --- | --- | --- |
| [plugin-architecture.md](skills/better-plugin/references/plugin-architecture.md) | 插件定位、适用性、能力边界、拆分合并与内部架构 | 规划新插件或判断插件边界 |
| [manifest-and-components.md](skills/better-plugin/references/manifest-and-components.md) | Manifest、目录模型、组件注册、路径与结构验证 | 设计或审查插件结构 |
| [dependency-and-integration.md](skills/better-plugin/references/dependency-and-integration.md) | 运行时依赖、能力协作、知识引用、可选集成与 Bundle | 设计跨插件关系 |
| [marketplace-and-release.md](skills/better-plugin/references/marketplace-and-release.md) | Marketplace、版本、发布、安装升级、兼容与故障处理 | 发布插件或验证分发 |

Reference 不要求全量加载；按当前任务读取对应知识域。

## 边界

- 插件产品架构、Manifest、依赖、Bundle、Marketplace 和发布：本插件负责。
- Harness 组件协作、编排、加载与整体评审：`better-harness`。
- Skill、Agent、Hook 内部设计：`better-skill`、`better-agent`、`better-hook`。
- Harness 资产表达质量：`better-writing`。
- 项目初始化、工程骨架与项目级 Harness 落地：`better-project`。

本插件不声明对其他插件的强制依赖；上述名称是知识 Owner 与协作边界，不构成安装依赖。

## 平台事实

Claude Code 插件机制随版本变化。所有平台字段、加载、安装、依赖解析和发布行为以目标 Claude Code 版本的官方文档与 `claude plugin validate` 为准；相关 Reference 在「平台核验」中记录依据、可能变化项和未确认能力。
