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
/plugin install superteam@nexusops-plugins
```

## 可用插件

| 插件 | 用途 |
| --- | --- |
| [better-plugin](plugins/better-plugin/README.md) | Claude Code 插件端到端工程入口：整合官方 plugin-dev 与 Better 团队标准，覆盖设计、实现、审查、重构和发布。 |
| [better-harness](plugins/better-harness/README.md) | 插件级 Harness 规范 Owner：设计、审查与改进插件架构、组件规范与组合编排，提供组件评审、写作与设计方法。 |
| [superteam](plugins/superteam/README.md) | 团队实践体系：团队协作契约与协作 SOP、敏捷交付编排、项目初始化与团队工程标准、技术栈脚手架、知识库、版本与 worktree、自改进。 |
| [better-project](plugins/better-project/README.md) | 项目级 AI 工程体系（Harness）建设、治理与审计 + AINMM 成熟度评估：project-harness、ainmm-guide。 |

市场目录位于 `.claude-plugin/marketplace.json`。可独立安装的插件位于 `plugins/` 目录。
