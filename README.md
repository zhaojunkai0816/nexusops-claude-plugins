# NexusOps Claude 插件市场

面向 Claude Code 的插件集合，提供 Harness 工程设计与开发工作流能力。

## 添加插件市场

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
```

## 安装 Better Harness

```text
/plugin install better-harness@nexusops
```

## 设计研究与架构审查

- [官方插件市场设计模式研究](.claude/reports/2026-12-21-official-marketplace-plugin-pattern-study.md)
- [Better Harness 端到端语义审查与第一批重构](.claude/reports/2026-12-21-better-harness-end-to-end-semantic-audit-and-refactor-round-6.md)
- [Better Harness 知识 Owner 清理与验证/报告契约统一](.claude/reports/2026-12-21-better-harness-knowledge-owner-cleanup-round-7.md)
- [Better Harness M0 宿主验证 Fixture 准备](.claude/reports/2026-12-21-better-harness-m0-fixture-preparation-round-8.md)
- [Better Harness 知识 Owner 清理与验证/报告契约统一](.claude/reports/2026-12-21-better-harness-knowledge-owner-cleanup-round-7.md)

## 可用插件

| 插件 | 用途 |
| --- | --- |
| [better-harness](plugins/better-harness/README.md) | 设计、审查和改进 Claude Code 插件级与项目级 Harness。 |

市场目录位于 `.claude-plugin/marketplace.json`。可独立安装的插件位于 `plugins/` 目录。
