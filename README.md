# NexusOps Claude 插件市场

面向 Claude Code 的插件集合，提供 Harness 工程设计与开发工作流能力。

## 添加插件市场

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
```

## 安装 Better 系列插件

```text
/plugin install better-plugin@nexusops-plugins
/plugin install better-harness@nexusops-plugins
/plugin install better-project@nexusops-plugins
```

## 可用插件

| 插件 | 用途 |
| --- | --- |
| [better-plugin](plugins/better-plugin/README.md) | Claude Code 插件架构与工程治理：插件定位与边界、Manifest 与组件组织、跨插件依赖与 Bundle、Marketplace 与版本发布。 |
| [better-harness](plugins/better-harness/README.md) | 插件级 Harness 规范 Owner：设计、审查与改进插件架构、组件规范与组合编排，提供组件评审、写作与设计方法。 |
| [better-project](plugins/better-project/README.md) | 团队工程标准与项目级 Harness 落地：项目初始化、迁移、脚手架、项目上下文与 Harness 治理、项目组件治理、门禁装配与标准同步。 |

市场目录位于 `.claude-plugin/marketplace.json`。可独立安装的插件位于 `plugins/` 目录。
