# NexusOps Claude 插件市场

面向 Claude Code 的插件集合，提供 Harness 工程设计与开发工作流能力。

## 添加插件市场

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
```

## 安装 Better Harness 与 Better Project

```text
/plugin install better-harness@nexusops-plugins
/plugin install better-project@nexusops-plugins
```

## 可用插件

| 插件 | 用途 |
| --- | --- |
| [better-harness](plugins/better-harness/README.md) | Harness 规范 Owner：设计、审查与改进插件级与项目级 Harness，提供组件评审、写作与设计方法。 |
| [better-project](plugins/better-project/README.md) | 团队工程标准落地：项目初始化、迁移、脚手架、上下文与门禁装配、标准同步。 |

市场目录位于 `.claude-plugin/marketplace.json`。可独立安装的插件位于 `plugins/` 目录。
